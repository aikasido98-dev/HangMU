"""Posts: create, read, edit, delete (spec 12 R1, R5, R6, R10–R14, R16, R18, R40, R41; HM-COMM-001,
103, 108, 115, 120; DEC-065 items 2–8 and 12).

Creating goes through the gates, the daily limit and the pre-moderation hook: ``allow`` and ``mask``
publish, ``hold`` keeps the post ``pending_moderation``, ``reject`` stores nothing and answers 422
``COMM_CONTENT_BLOCKED``. An author aged 13–15 always waits for a moderator (R40). Editing is the
author's, within ``comm.edit.window_minutes`` of creation, under If-Match; the old text goes to
``content_revisions`` and the hook runs again. An edit never publishes: a held edit sends a
published post back to ``pending_moderation`` (R12), a reject keeps the old text, and the audience
label only rises (R41). Deleting is the author's at any state and is repeatable; a deleted post
answers 404 to everyone. Someone else's post answers 404 to an edit or delete (AC-COMM-12). Every
change of text or state raises ``version``, which is the ETag.

A ``mask`` verdict keeps the original in ``body`` and shows ``body_masked`` (18 §18.3.4 row 7).
Others get no ``version`` nor ``created_at``, and post ids are random: a post that waited for a
moderator, as every post of a member aged 13–15 does, must not show it (DEC-065 item 16).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.concurrency import check_version
from app.core.config import ConfigService
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error
from app.core.outbox import NewEvent, OutboxWriter
from app.modules.moderation.premod import Decision, PremodPolicy, Submission, Verdict

from .gates import Gates, Write, Writer
from .limits import Limits
from .mentions import Mentions, Place
from .text import has_link, normalize
from .visibility import VIEWER_ADULT, post_open

EDIT_WINDOW_CLOSED = register_error("COMM_EDIT_WINDOW_CLOSED", HTTPStatus.CONFLICT)
CONTENT_BLOCKED = register_error("COMM_CONTENT_BLOCKED", HTTPStatus.UNPROCESSABLE_ENTITY)

# Columns of a post card, with ``p`` the post, ``pr`` its author's profile (12 §12.6 post_card).
CARD = (
    "p.id, p.author_id, pr.nickname, pr.avatar_preset, COALESCE(p.body_masked, p.body) AS body,"
    " p.status, p.audience_restriction,"
    " p.comments_locked, p.comment_count, p.reaction_count, p.version, p.created_at,"
    " p.published_at, p.edited_at,"
    " EXISTS (SELECT 1 FROM post_reactions r WHERE r.post_id = p.id AND r.user_id = :viewer)"
    "   AS liked"
)
_ONE = text(
    f"SELECT {CARD} FROM posts p JOIN users a ON a.id = p.author_id"  # noqa: S608
    f" JOIN user_profiles pr ON pr.user_id = p.author_id WHERE p.id = :id AND {post_open()}"
)
_INSERT = text(
    "INSERT INTO posts (id, author_id, body, body_masked, status, has_link, audience_restriction,"
    " version, created_at, published_at, status_changed_at) VALUES (:id, :author, :body, :masked,"
    " :status, :has_link, :audience, 1, :now, :published_at, :now)"
)
_MINE = text(
    "SELECT id, status, version, created_at, edited_at, body, audience_restriction FROM posts"
    " WHERE id = :id AND author_id = :author FOR UPDATE"
)
_REVISION = text(
    "INSERT INTO content_revisions (content_type, content_id, version, body, edited_at)"
    " VALUES ('post', :id, :version, :body, :written)"
)
_EDIT = text(
    "UPDATE posts SET body = :body, body_masked = :masked, has_link = :has_link,"
    " audience_restriction = :audience,"
    " status = :status, version = version + 1, edited_at = :now,"
    " status_changed_at = CASE WHEN status <> :status THEN :now ELSE status_changed_at END"
    " WHERE id = :id"
)
_POSTS_COUNT = text(
    "INSERT INTO profile_counters (user_id, posts_count) VALUES (:u, GREATEST(:d, 0))"
    " ON CONFLICT (user_id) DO UPDATE"
    " SET posts_count = GREATEST(profile_counters.posts_count + :d, 0)"
)
_DELETE = text(
    "UPDATE posts SET status = 'deleted', deleted_at = :now, status_changed_at = :now,"
    " version = version + 1 WHERE id = :id"
)
EDITABLE = frozenset({"pending_moderation", "published"})
KEPT = frozenset({"removed", "rejected"})  # 12.4: no author delete; kept for evidence and appeal


@dataclass(frozen=True, slots=True)
class Draft:
    body: str
    media_ids: Sequence[UUID] = ()
    mention_ids: Sequence[UUID] = field(default_factory=tuple)


def card_json(row: Any, viewer: UUID) -> dict[str, Any]:
    """A post as 12 §12.6 returns it (``post`` and ``post_card``); ``version`` and ``created_at``
    only to its author, and to others ``edited_at`` only for an edit after publication, so a post
    edited while it waited for a moderator shows no trace of the wait (DEC-065 item 16)."""
    mine = row.author_id == viewer
    published, edited = row.published_at, row.edited_at
    shown_edit = edited if mine or (edited and published and edited > published) else None
    card = {
        "id": row.id,
        "author": {
            "id": row.author_id,
            "nickname": row.nickname,
            "avatar_preset": row.avatar_preset,
        },
        "body": row.body,
        "status": row.status,
        "audience_restriction": row.audience_restriction,
        "comments_locked": row.comments_locked,
        "comment_count": row.comment_count,
        "reaction_count": row.reaction_count,
        "liked": row.liked,
        "published_at": row.published_at,
        "edited_at": shown_edit,
    }
    if mine:
        card |= {"version": row.version, "created_at": row.created_at}
    return card


def held(verdict: Verdict, writer: Writer, current: str = "published") -> str:
    """The state after the hook: an edit keeps ``current`` unless held (R10, R12, R40)."""
    if verdict.decision is Decision.HOLD or writer.age_band == "13_15":
        return "pending_moderation"
    return current


def blocked(verdict: Verdict) -> AppError:
    return AppError(
        CONTENT_BLOCKED, "the text is not allowed", details={"reason_code": verdict.reason_code}
    )


def risen(before: str, verdict: Verdict) -> str:
    """The audience label after an edit: it only rises (R41)."""
    return "adults_only" if "adults_only" in (before, verdict.audience_restriction) else "all"


async def count_published(
    session: AsyncSession, author: UUID, before: str | None, after: str
) -> None:
    """Keep ``profile_counters.posts_count`` at the author's published posts: +1 when a post comes
    into ``published``, -1 when it leaves (11 §11.6, DEC-066 item 12). Every change of a post's
    state goes through here, moderators' too (slice 05); the nightly check fixes any drift."""
    shift = (after == "published") - (before == "published")
    if shift:
        await session.execute(_POSTS_COUNT, {"u": author, "d": shift})


class Posts:
    def __init__(
        self,
        db: Database,
        config: ConfigService,
        clock: Clock,
        gates: Gates,
        premod: PremodPolicy,
    ) -> None:
        self._db, self._config, self._clock = db, config, clock
        self._gates, self._premod = gates, premod
        self._limits, self._mentions = Limits(config, clock), Mentions(config, clock)
        self._outbox = OutboxWriter(clock)

    def _body(self, raw: str) -> str:
        body = normalize(raw)
        problem = (
            "REQUIRED"
            if not body
            else "TOO_LONG"
            if len(body) > int(self._config.value("comm.post.max_chars"))
            else None
        )
        if problem:
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "post text refused",
                details={"fields": [{"field": "body", "code": problem}]},
            )
        return body

    async def read(self, viewer: UUID, post_id: UUID) -> dict[str, Any]:
        async with self._db.transaction() as session:
            return await self.read_in(session, viewer, post_id)

    async def read_in(self, session: AsyncSession, viewer: UUID, post_id: UUID) -> dict[str, Any]:
        adult = (await session.execute(text(VIEWER_ADULT), {"viewer": viewer})).scalar_one()
        params = {"id": post_id, "viewer": viewer, "viewer_adult": adult}
        row = (await session.execute(_ONE, params)).first()
        if row is None:
            raise AppError(CoreError.NOT_FOUND, "post not found")
        return card_json(row, viewer)

    async def create(self, session: AsyncSession, author: UUID, draft: Draft) -> dict[str, Any]:
        """Runs in the transaction that holds the Idempotency-Key (DEC-065 item 13)."""
        writer = await self._gates.writer(session, author, Write.TEXT, images=bool(draft.media_ids))
        body = self._body(draft.body)
        self._mentions.check_count(writer, draft.mention_ids)
        await self._limits.post(session, writer)
        link = has_link(body)
        verdict = await self._premod.evaluate(session, Submission("post", author, body, link))
        if verdict.decision is Decision.REJECT:
            raise blocked(verdict)
        status, now, post_id = held(verdict, writer), self._clock.now(), uuid4()
        await session.execute(
            _INSERT,
            {
                "id": post_id,
                "author": author,
                "body": body,
                "masked": verdict.masked,
                "status": status,
                "has_link": link,
                "audience": verdict.audience_restriction,
                "now": now,
                "published_at": now if status == "published" else None,
            },
        )
        place = Place(author, verdict.audience_restriction == "adults_only")
        await self._mentions.record(session, writer, place, ("post", post_id), draft.mention_ids)
        await count_published(session, author, None, status)
        await self._changed(session, post_id, None, status, 1)
        return await self.read_in(session, author, post_id)

    async def edit(
        self, author: UUID, post_id: UUID, expected: int | None, draft: Draft
    ) -> dict[str, Any]:
        async with self._db.transaction() as session:
            # The writer's users row is locked before the post (DEC-065 item 7).
            writer = await self._gates.writer(session, author, Write.TEXT)
            row = (await session.execute(_MINE, {"id": post_id, "author": author})).first()
            if row is None or row.status == "deleted":
                raise AppError(CoreError.NOT_FOUND, "post not found")
            check_version(expected, row.version)
            now = self._clock.now()
            window = timedelta(minutes=int(self._config.value("comm.edit.window_minutes")))
            if now > row.created_at + window:
                raise AppError(EDIT_WINDOW_CLOSED, "the edit window is over")
            if row.status not in EDITABLE:
                raise AppError(CoreError.STATE_TRANSITION_INVALID, "this post cannot be edited")
            body = self._body(draft.body)
            self._mentions.check_count(writer, draft.mention_ids)
            link = has_link(body)
            verdict = await self._premod.evaluate(session, Submission("post", author, body, link))
            if verdict.decision is Decision.REJECT:
                raise blocked(verdict)
            status = held(verdict, writer, row.status)
            written = row.edited_at or row.created_at  # when the old text was written
            revision = {"id": post_id, "version": row.version, "body": row.body}
            await session.execute(_REVISION, revision | {"written": written})
            params = {"id": post_id, "body": body, "masked": verdict.masked, "now": now}
            audience = risen(row.audience_restriction, verdict)
            params |= {"has_link": link, "status": status, "audience": audience}
            await session.execute(_EDIT, params)
            place = Place(author, audience == "adults_only")
            added = await self._mentions.record(
                session, writer, place, ("post", post_id), draft.mention_ids
            )
            version = row.version + 1
            payload = {"post_id": post_id, "version": version, "added_mention_ids": added}
            key = f"post.updated:{post_id}:{version}"
            await self._outbox.add(session, NewEvent("post.updated", "post", post_id, payload, key))
            if status != row.status:
                await count_published(session, author, row.status, status)
                await self._changed(session, post_id, row.status, status, version)
            return await self.read_in(session, author, post_id)

    async def delete(self, author: UUID, post_id: UUID) -> None:
        async with self._db.transaction() as session:
            await self._gates.writer(session, author, Write.DELETE)
            row = (await session.execute(_MINE, {"id": post_id, "author": author})).first()
            if row is None:
                raise AppError(CoreError.NOT_FOUND, "post not found")
            if row.status == "deleted":
                return  # repeating a delete changes nothing
            if row.status in KEPT:
                raise AppError(CoreError.STATE_TRANSITION_INVALID, "this post cannot be deleted")
            await session.execute(_DELETE, {"id": post_id, "now": self._clock.now()})
            await count_published(session, author, row.status, "deleted")
            await self._changed(session, post_id, row.status, "deleted", row.version + 1)

    async def _changed(
        self, session: AsyncSession, post_id: UUID, before: str | None, after: str, version: int
    ) -> None:
        """``post.published`` and ``content.status_changed`` of 12.8 (DEC-065 item 12)."""
        if after == "published" and before != "published":
            payload = {"post_id": post_id, "version": version}
            key = f"post.published:{post_id}:{version}"
            await self._outbox.add(
                session, NewEvent("post.published", "post", post_id, payload, key)
            )
        if before is not None or after != "published":  # a held new post changes state too
            payload = {
                "content_type": "post",
                "content_id": post_id,
                "from": before,
                "to": after,
                "version": version,
            }
            key = f"content.status_changed:post:{post_id}:{after}:{version}"
            await self._outbox.add(
                session, NewEvent("content.status_changed", "post", post_id, payload, key)
            )
