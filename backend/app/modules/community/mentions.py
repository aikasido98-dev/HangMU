"""Mentions in posts and comments (spec 12 R7, R43, R44, HM-COMM-107, HM-COMM-126; DEC-065 item 11).

A mention holds when the member:
- is ``active`` or ``restricted`` (others see a restricted member as usual, 18 §18.3.3), is neither
  waiting for deletion nor for a guardian, and is not under age review;
- stands in no block with the writer nor with the post's author;
- may be found by the writer under 22.5 (R43): never a member under 13 or of unknown age, and a
  member aged 13–15 only for a writer under 18 (a writer of unknown age counts as an adult here);
- may see the content as stored after the hook: ``adults_only`` content only for adults.
Anything else stays plain text: no ``content_mentions`` row, no notification and no error, so
nothing tells a block or an age. The cap ``comm.mention.max_per_item.*`` counts the distinct ids the
client sent, before any is checked, so a 422 never tells who is valid; the mention added to a reply
of a reply (R3) is not counted.

Candidates for "@" match the start of the normalised nickname (DEC-061) under the rules that do
not depend on the post: the member's account, a block with the writer, and R43 for the writer. The
rules that do depend on it (a block with the post's author, an adults-only text) apply only when a
mention is stored, silently: a list that changed with the post would tell who is 16–17 or who is in
a block with its author (R38, DEC-065 item 11). The trigram search of slice 15 replaces the prefix.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.errors import AppError, CoreError
from app.modules.moderation.premod import is_new_account
from app.modules.profile.nickname import display_form, normal_form

from .deps import Deps
from .gates import Write, Writer
from .visibility import VIEWER_ADULT, post_open


def _no_block(left: str, right: str) -> str:
    return (
        "NOT EXISTS (SELECT 1 FROM user_blocks b WHERE b.removed_at IS NULL"  # noqa: S608
        f" AND ((b.blocker_id = {left} AND b.blocked_id = {right})"
        f" OR (b.blocker_id = {right} AND b.blocked_id = {left})))"
    )


# :writer, :post_author (uuid), :writer_minor, :adults_only (bool)
_MENTIONABLE = (
    "u.status IN ('active', 'restricted') AND u.deletion_scheduled_for IS NULL"
    " AND NOT u.guardian_pending_lock AND NOT u.age_review_lock"
    " AND u.age_band IN ('13_15', '16_17', '18_plus')"
    " AND (u.age_band <> '13_15' OR :writer_minor)"
    " AND (NOT :adults_only OR u.age_band = '18_plus')"
    f" AND {_no_block('u.id', ':writer')} AND {_no_block('u.id', ':post_author')}"
)
_VALID = text(
    f"SELECT u.id FROM users u WHERE u.id = ANY(CAST(:ids AS uuid[])) AND {_MENTIONABLE}"  # noqa: S608
)
_CANDIDATES = text(
    "SELECT u.id, p.nickname, p.avatar_preset FROM users u"  # noqa: S608
    f" JOIN user_profiles p ON p.user_id = u.id WHERE {_MENTIONABLE}"
    " AND u.id <> :writer AND p.nickname_normalized LIKE :prefix"
    " ORDER BY p.nickname_normalized, u.id LIMIT :n"
)
_ADD = text(
    "INSERT INTO content_mentions (content_type, content_id, mentioned_user_id, created_at)"
    " SELECT :type, :content, unnest(CAST(:ids AS uuid[])), :now ON CONFLICT DO NOTHING"
    " RETURNING mentioned_user_id"
)
_POST = text(
    "SELECT p.author_id, p.audience_restriction FROM posts p"  # noqa: S608
    f" JOIN users a ON a.id = p.author_id WHERE p.id = :id AND {post_open()}"
)


@dataclass(frozen=True, slots=True)
class Place:
    """Where a mention lives: the post's author, and whether the post or the text is adults-only."""

    post_author: UUID
    adults_only: bool = False


class Mentions:
    def __init__(self, config: ConfigService, clock: Clock) -> None:
        self._config, self._clock = config, clock

    def _limit(self, writer: Writer) -> int:
        young = is_new_account(self._config, self._clock.now(), writer.age_band, writer.created_at)
        key = "new_account" if young else "default"
        return int(self._config.value(f"comm.mention.max_per_item.{key}"))

    def check_count(self, writer: Writer, ids: Sequence[UUID]) -> None:
        if len(set(ids)) > self._limit(writer):
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "too many mentions",
                details={"fields": [{"field": "mention_user_ids", "code": "TOO_MANY"}]},
            )

    def _params(self, writer: Writer, place: Place) -> dict[str, object]:
        return {
            "writer": writer.id,
            "post_author": place.post_author,
            "writer_minor": writer.minor,
            "adults_only": place.adults_only,
        }

    async def record(
        self,
        session: AsyncSession,
        writer: Writer,
        place: Place,
        content: tuple[str, UUID],
        ids: Sequence[UUID],
    ) -> list[UUID]:
        """Store the valid mentions of a new or edited text; the others stay plain text.

        Returns the members mentioned for the first time in this content: only they are told (R7).
        """
        wanted = sorted({i for i in ids if i != writer.id})
        if not wanted:
            return []
        params = self._params(writer, place) | {"ids": wanted}
        valid = list((await session.execute(_VALID, params)).scalars())
        if not valid:
            return []
        kind, content_id = content
        row = {"type": kind, "content": content_id, "ids": valid, "now": self._clock.now()}
        return sorted((await session.execute(_ADD, row)).scalars())

    async def place(self, session: AsyncSession, writer: UUID, post_id: UUID) -> Place:
        """The post a writer is answering or editing, if the writer may see it; else 422, as for
        an id that does not exist (DEC-065 item 11)."""
        adult = (await session.execute(text(VIEWER_ADULT), {"viewer": writer})).scalar_one()
        params = {"id": post_id, "viewer": writer, "viewer_adult": adult}
        row = (await session.execute(_POST, params)).first()
        if row is None:
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "unknown post",
                details={"fields": [{"field": "post_id", "code": "INVALID"}]},
            )
        return Place(row.author_id, row.audience_restriction == "adults_only")

    async def candidates(
        self, session: AsyncSession, writer: Writer, query: str
    ) -> list[tuple[UUID, str, str]]:
        prefix = normal_form(display_form(query.lstrip("@")))
        if not prefix:
            return []
        escaped = prefix.replace("_", chr(92) + "_")  # "_" is a LIKE wildcard; nothing else occurs
        params = self._params(writer, Place(writer.id)) | {  # nothing of a post (R38)
            "prefix": escaped + "%",
            "n": int(self._config.value("api.page.default_limit")),
        }
        rows = (await session.execute(_CANDIDATES, params)).all()
        return [(row.id, row.nickname, row.avatar_preset) for row in rows]


class Candidates:
    """``GET /users/mention-candidates`` (12.6): the same checks as a write, so a member under 13,
    an account under age review or one without the current terms gets 403 (R39, R46)."""

    def __init__(self, deps: Deps) -> None:
        self._db, self._gates = deps.db, deps.gates
        self._mentions = Mentions(deps.config, deps.clock)

    async def find(self, viewer: UUID, query: str, post_id: UUID | None) -> list[dict[str, object]]:
        async with self._db.transaction() as session:
            writer = await self._gates.writer(session, viewer, Write.TEXT)
            if post_id is not None:  # the post must show to the caller, else 422
                await self._mentions.place(session, viewer, post_id)
            rows = await self._mentions.candidates(session, writer, query)
        return [{"id": i, "nickname": name, "avatar_preset": avatar} for i, name, avatar in rows]
