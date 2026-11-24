"""Likes on posts and comments, and who liked (spec 12 R8, R9, R16, R46; HM-COMM-113, HM-COMM-121;
AC-COMM-25; DEC-065 items 7, 9 and 12).

``PUT`` and ``DELETE`` are naturally idempotent and answer ``{liked, reaction_count}``. A like needs
the target shown in full to the caller: anything else is 404, but one's own content that is not
published yet is 409. Taking one's own like back works whenever the like exists and the target is
not deleted, even if the target no longer shows to the caller, so a member can always withdraw. The
count is global (R9) and moves in the same transaction as the row, under the lock order of DEC-065
item 7. Who liked is filtered row by row with the hidden-profile predicate of DEC-064 item 2.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.core.outbox import NewEvent, OutboxWriter
from app.core.pagination import Page, page_limit
from app.modules.auth.onboarding import VIETNAM
from app.modules.profile.access import VISIBLE

from .deps import Deps
from .gates import Write
from .visibility import VIEWER_ADULT, comment_open, comment_shown, post_open, post_shown

TARGETS = ("post", "comment")
_log = logging.getLogger("hangmu.community")
# Whether a member sees members under 16 in lists that protect them (DEC-065 items 5 and 9): a
# member under 18, unless under age review, which counts as an adult on this side.
_SEES_UNDER_16 = text(
    "SELECT age_band IN ('under_13', '13_15', '16_17') AND NOT age_review_lock"
    " FROM users WHERE id = :viewer"
)
_POST_LOCK = text("SELECT author_id, status, reaction_count FROM posts WHERE id = :id FOR UPDATE")
_POST_SHARE = text("SELECT status FROM posts WHERE id = :id FOR SHARE")
_COMMENT_REF = text("SELECT post_id FROM comments WHERE id = :id")
_COMMENT_LOCK = text(
    "SELECT author_id, status, reaction_count FROM comments WHERE id = :id FOR UPDATE"
)
_SHOWN = {
    "post": text(
        "SELECT 1 FROM posts p JOIN users a ON a.id = p.author_id"  # noqa: S608
        f" WHERE p.id = :id AND {post_shown()}"
    ),
    "comment": text(
        "SELECT 1 FROM comments c JOIN users a ON a.id = c.author_id"  # noqa: S608
        f" JOIN posts p ON p.id = c.post_id JOIN users pa ON pa.id = p.author_id"
        f" WHERE c.id = :id AND {comment_shown()} AND {post_open('p', 'pa')}"
    ),
}
_OPEN = {
    "post": text(
        "SELECT 1 FROM posts p JOIN users a ON a.id = p.author_id"  # noqa: S608
        f" WHERE p.id = :id AND {post_open()}"
    ),
    "comment": text(
        "SELECT 1 FROM comments c JOIN users a ON a.id = c.author_id"  # noqa: S608
        f" JOIN posts p ON p.id = c.post_id JOIN users pa ON pa.id = p.author_id"
        f" WHERE c.id = :id AND {comment_open()} AND {post_open('p', 'pa')}"
    ),
}
_TABLES = {
    "post": ("post_reactions", "post_id", "posts"),
    "comment": ("comment_reactions", "comment_id", "comments"),
}
_ADD = {
    kind: text(
        f"INSERT INTO {table} ({column}, user_id, created_at) VALUES (:id, :user, :now)"  # noqa: S608
        " ON CONFLICT DO NOTHING RETURNING user_id"
    )
    for kind, (table, column, _) in _TABLES.items()
}
_REMOVE = {
    kind: text(
        f"DELETE FROM {table} WHERE {column} = :id AND user_id = :user RETURNING user_id"  # noqa: S608
    )
    for kind, (table, column, _) in _TABLES.items()
}
_COUNT = {
    kind: text(
        f"UPDATE {owner} SET reaction_count = GREATEST(reaction_count + :d, 0)"  # noqa: S608
        " WHERE id = :id RETURNING reaction_count"
    )
    for kind, (_, _, owner) in _TABLES.items()
}
_LIKERS = {
    kind: text(
        "SELECT r.user_id AS id, r.created_at, p.nickname, p.avatar_preset,"  # noqa: S608
        " EXISTS (SELECT 1 FROM follows f WHERE f.follower_id = :viewer"
        "   AND f.followee_id = r.user_id) AS following"
        f" FROM {table} r JOIN users u ON u.id = r.user_id"
        " JOIN user_profiles p ON p.user_id = u.id"
        f" WHERE r.{column} = :id AND {VISIBLE}"
        " AND (CAST(:after_at AS timestamptz) IS NULL OR (r.created_at, r.user_id)"
        "   < (CAST(:after_at AS timestamptz), CAST(:after_id AS uuid)))"
        " ORDER BY r.created_at DESC, r.user_id DESC LIMIT :n"
    )
    for kind, (table, column, _) in _TABLES.items()
}
_TELLS = text(f"SELECT ({VISIBLE}) FROM users u WHERE u.id = :liker")  # noqa: S608


def missing() -> AppError:
    return AppError(CoreError.NOT_FOUND, "nothing to like here")


class Reactions:
    def __init__(self, deps: Deps) -> None:
        self._db, self._config, self._clock = deps.db, deps.config, deps.clock
        self._gates, self._cursors = deps.gates, deps.cursors
        self._outbox = OutboxWriter(deps.clock)

    async def _lock(self, session: AsyncSession, kind: str, target: UUID) -> Any:
        """The target locked after its post (DEC-065 item 7): author, status, count, and whether
        it or its post is deleted; None when it does not exist."""
        if kind == "post":
            row = (await session.execute(_POST_LOCK, {"id": target})).first()
            return (
                None
                if row is None
                else (row.author_id, row.status, row.reaction_count, row.status == "deleted")
            )
        post_id = (await session.execute(_COMMENT_REF, {"id": target})).scalar_one_or_none()
        if post_id is None:
            return None
        post_status = (await session.execute(_POST_SHARE, {"id": post_id})).scalar_one()
        row = (await session.execute(_COMMENT_LOCK, {"id": target})).one()
        gone = row.status == "deleted" or post_status == "deleted"
        return row.author_id, row.status, row.reaction_count, gone

    async def _shown(self, session: AsyncSession, kind: str, target: UUID, viewer: UUID) -> bool:
        adult = (await session.execute(text(VIEWER_ADULT), {"viewer": viewer})).scalar_one()
        params = {"id": target, "viewer": viewer, "viewer_adult": adult}
        return (await session.execute(_SHOWN[kind], params)).first() is not None

    def _refuse(self, author: UUID, status: str, viewer: UUID) -> AppError:
        """409 only for one's own content that is not published yet (12.6); any other target that
        does not show in full is 404, so the answer tells nothing more (DEC-065 item 9)."""
        if author == viewer and status != "published":
            return AppError(CoreError.STATE_TRANSITION_INVALID, "only published content is liked")
        return missing()

    async def like(self, viewer: UUID, kind: str, target: UUID) -> dict[str, Any]:
        async with self._db.transaction() as session:
            await self._gates.writer(session, viewer, Write.LIKE)
            locked = await self._lock(session, kind, target)
            if locked is None or locked[3]:
                raise missing()
            author, status, count, _ = locked
            if not await self._shown(session, kind, target, viewer):
                raise self._refuse(author, status, viewer)
            params = {"id": target, "user": viewer, "now": self._clock.now()}
            if (await session.execute(_ADD[kind], params)).first() is not None:
                count = (await session.execute(_COUNT[kind], {"id": target, "d": 1})).scalar_one()
                await self._created(session, kind, target, viewer, author)
        return {"liked": True, "reaction_count": count}

    async def unlike(self, viewer: UUID, kind: str, target: UUID) -> dict[str, Any]:
        """Taking one's own like back is withdrawing one's own data (R46, DEC-065 item 9)."""
        async with self._db.transaction() as session:
            await self._gates.writer(session, viewer, Write.DELETE)
            locked = await self._lock(session, kind, target)
            if locked is None or locked[3]:
                raise missing()
            author, status, count, _ = locked
            params = {"id": target, "user": viewer}
            if (await session.execute(_REMOVE[kind], params)).first() is not None:
                if count <= 0:  # GREATEST keeps the CHECK; the drift is logged (DEC-065 item 7)
                    _log.warning(
                        "counter already zero", extra={"counter": kind, "row_id": str(target)}
                    )
                count = (await session.execute(_COUNT[kind], {"id": target, "d": -1})).scalar_one()
            elif not await self._shown(session, kind, target, viewer):
                raise self._refuse(author, status, viewer)
        return {"liked": False, "reaction_count": count}

    async def _created(
        self, session: AsyncSession, kind: str, target: UUID, actor: UUID, author: UUID
    ) -> None:
        """``reaction.created``, once per actor, target and day in Vietnam (12.8); the author is
        told only when they could see the actor in the likers list (DEC-065 item 12)."""
        tell = False
        if author != actor:
            sees = (await session.execute(_SEES_UNDER_16, {"viewer": author})).scalar_one()
            params = {"viewer": author, "sees_under_16": sees, "liker": actor}
            tell = bool((await session.execute(_TELLS, params)).scalar_one())
        day = self._clock.now().astimezone(VIETNAM).strftime("%Y%m%d")
        payload = {
            "target_type": kind,
            "target_id": target,
            "actor_id": actor,
            "notify_author": tell,
        }
        key = f"reaction.created:{target}:{actor}:{day}"
        await self._outbox.add(session, NewEvent("reaction.created", kind, target, payload, key))

    async def likers(
        self, viewer: UUID, kind: str, target: UUID, cursor: str | None, limit: int | None
    ) -> Page:
        filters = {"target": f"{kind}:{target}"}
        after_at, after_id = None, None
        if cursor is not None:
            at, member = self._cursors.decode(cursor, filters=filters, subject=str(viewer))
            after_at, after_id = datetime.fromisoformat(at), UUID(member)
        default = int(self._config.value("api.page.default_limit"))
        size = page_limit(limit, default, int(self._config.value("api.page.max_size")))
        async with self._db.transaction() as session:
            seen = await session.execute(text(VIEWER_ADULT), {"viewer": viewer})
            params = {"id": target, "viewer": viewer, "viewer_adult": seen.scalar_one()}
            if (await session.execute(_OPEN[kind], params)).first() is None:
                raise missing()
            sees = (await session.execute(_SEES_UNDER_16, {"viewer": viewer})).scalar_one()
            params |= {"sees_under_16": sees, "after_at": after_at, "after_id": after_id}
            rows = (await session.execute(_LIKERS[kind], params | {"n": size + 1})).all()
        shown, next_cursor = rows[:size], None
        if len(rows) > size:
            last = shown[-1]
            keys = [last.created_at.isoformat(timespec="microseconds"), str(last.id)]
            next_cursor = self._cursors.encode(keys, filters=filters, subject=str(viewer))
        data = [
            {
                "id": r.id,
                "nickname": r.nickname,
                "avatar_preset": r.avatar_preset,
                "following": r.following,
            }
            for r in shown
        ]
        return Page(data, next_cursor)
