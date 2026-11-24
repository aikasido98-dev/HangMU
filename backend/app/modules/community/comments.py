"""Writing comments and replies (spec 12 R2, R3, R5, R6, R9, R40, R41; HM-COMM-103, 106, 108, 114,
115; AC-COMM-23, AC-COMM-24, AC-COMM-37; DEC-065 items 3, 7, 8, 12 and 13).

Two levels: a reply to a reply hangs under the top-level comment and mentions the author answered,
when that mention holds (R3). Writes take the lock order of DEC-065 item 7 (the writer's ``users``
row, the post, the top-level comment, the reply) and keep the counters in the same transaction: the
post's ``comment_count`` counts its published comments of both levels, a top-level comment's
``reply_count`` its published replies. Otherwise comments follow posts: the gates, the hook (a
member aged 13–15 always waits), the edit window under If-Match, revisions, an edit never
publishes, the audience label only rises, and the author may always delete their own comment.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import check_version
from app.core.errors import AppError, CoreError, register_error
from app.core.outbox import NewEvent, OutboxWriter
from app.modules.moderation.premod import Decision, Submission
from app.modules.profile.access import VISIBLE

from .deps import Deps
from .gates import Write, Writer
from .limits import Limits
from .mentions import Mentions, Place
from .posts import EDIT_WINDOW_CLOSED, EDITABLE, KEPT, blocked, held, risen
from .text import has_link, normalize
from .threads import OPEN_POST, as_seen, missing, seen_by
from .visibility import comment_shown

COMMENTS_CLOSED = register_error("COMM_COMMENTS_CLOSED", HTTPStatus.CONFLICT)
_log = logging.getLogger("hangmu.community")

_SHOWN = text(
    "SELECT c.author_id FROM comments c JOIN users a ON a.id = c.author_id"  # noqa: S608
    f" WHERE c.id = :id AND c.post_id = :post AND {comment_shown()}"
)
_LOCK_POST = text("SELECT comment_count FROM posts WHERE id = :id FOR UPDATE")
_LOCK = text(
    "SELECT id, post_id, parent_comment_id, status, version, created_at, edited_at, body,"
    " audience_restriction, reply_count FROM comments WHERE id = :id FOR UPDATE"
)
_REF = text("SELECT post_id, parent_comment_id FROM comments WHERE id = :id")
_MINE = text("SELECT post_id, parent_comment_id FROM comments WHERE id = :id AND author_id = :me")
_INSERT = text(
    "INSERT INTO comments (id, post_id, author_id, parent_comment_id, body, body_masked, status,"
    " audience_restriction, version, created_at) VALUES (:id, :post, :author, :parent, :body,"
    " :masked, :status, :audience, 1, :now)"
)
_EDIT = text(
    "UPDATE comments SET body = :body, body_masked = :masked, audience_restriction = :audience,"
    " status = :status, version = version + 1, edited_at = :now WHERE id = :id"
)
_DELETE = text(
    "UPDATE comments SET status = 'deleted', deleted_at = :now, version = version + 1"
    " WHERE id = :id"
)
_REVISION = text(
    "INSERT INTO content_revisions (content_type, content_id, version, body, edited_at)"
    " VALUES ('comment', :id, :version, :body, :written)"
)
_SHIFT = {
    "post": text("UPDATE posts SET comment_count = GREATEST(comment_count + :d, 0) WHERE id = :id"),
    "reply": text("UPDATE comments SET reply_count = GREATEST(reply_count + :d, 0) WHERE id = :id"),
}
_VISIBLE_TO_WRITER = text(
    f"SELECT u.id FROM users u WHERE u.id = ANY(CAST(:ids AS uuid[])) AND {VISIBLE}"  # noqa: S608
)


@dataclass(frozen=True, slots=True)
class CommentDraft:
    body: str
    parent_id: UUID | None = None
    mention_ids: Sequence[UUID] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class Answer:
    """What a reply answers: the top-level comment it hangs under, that comment's reply count and
    author (told of the reply, 17 row 2), and the mention R3 adds when the comment answered is
    itself a reply: its author hears of the answer through that mention."""

    top_id: UUID | None = None
    top_count: int = 0
    top_author: UUID | None = None
    mention: UUID | None = None


@dataclass(frozen=True, slots=True)
class Locked:
    """A comment locked in the order of DEC-065 item 7, with the counters it may shift."""

    row: Any
    post_count: int
    top_count: int | None  # the top-level comment's reply_count when ``row`` is a reply


async def _shift(session: AsyncSession, which: str, row_id: UUID, delta: int, before: int) -> None:
    if delta < 0 and before <= 0:  # GREATEST keeps the CHECK; the drift is logged (DEC-065 item 7)
        _log.warning("counter already zero", extra={"counter": which, "row_id": str(row_id)})
    await session.execute(_SHIFT[which], {"id": row_id, "d": delta})


class Comments:
    def __init__(self, deps: Deps) -> None:
        self._db, self._config, self._clock = deps.db, deps.config, deps.clock
        self._gates, self._premod = deps.gates, deps.premod
        self._limits = Limits(deps.config, deps.clock)
        self._mentions = Mentions(deps.config, deps.clock)
        self._outbox = OutboxWriter(deps.clock)

    def _body(self, raw: str) -> str:
        body = normalize(raw)
        longest = int(self._config.value("comm.comment.max_chars"))
        problem = "REQUIRED" if not body else "TOO_LONG" if len(body) > longest else None
        if problem:
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "comment text refused",
                details={"fields": [{"field": "body", "code": problem}]},
            )
        return body

    async def create(
        self, session: AsyncSession, author: UUID, post_id: UUID, draft: CommentDraft
    ) -> dict[str, Any]:
        """Runs in the transaction that holds the Idempotency-Key (DEC-065 items 3 and 13)."""
        writer = await self._gates.writer(session, author, Write.TEXT)
        post_count = (await session.execute(_LOCK_POST, {"id": post_id})).scalar_one_or_none()
        seen = await seen_by(session, author)
        post = (await session.execute(OPEN_POST, seen | {"id": post_id})).first()
        if post_count is None or post is None:
            raise AppError(CoreError.NOT_FOUND, "post not found")
        if post.status != "published" or post.comments_locked:
            raise AppError(COMMENTS_CLOSED, "comments are closed on this post")
        answer = Answer()
        if draft.parent_id is not None:
            answer = await self._parent(session, seen, post_id, draft.parent_id)
        body = self._body(draft.body)
        self._mentions.check_count(writer, draft.mention_ids)
        await self._limits.comment(session, writer)
        link = has_link(body)
        verdict = await self._premod.evaluate(session, Submission("comment", author, body, link))
        if verdict.decision is Decision.REJECT:
            raise blocked(verdict)
        status, now, comment_id = held(verdict, writer), self._clock.now(), uuid7()
        await session.execute(
            _INSERT,
            {
                "id": comment_id,
                "post": post_id,
                "author": author,
                "parent": answer.top_id,
                "body": body,
                "masked": verdict.masked,
                "status": status,
                "audience": verdict.audience_restriction,
                "now": now,
            },
        )
        if status == "published":
            await _shift(session, "post", post_id, 1, post_count)
            if answer.top_id is not None:
                await _shift(session, "reply", answer.top_id, 1, answer.top_count)
        adults_only = "adults_only" in (post.audience_restriction, verdict.audience_restriction)
        mentioned = [*draft.mention_ids, *([answer.mention] if answer.mention else [])]
        place = Place(post.author_id, adults_only)
        await self._mentions.record(session, writer, place, ("comment", comment_id), mentioned)
        if status == "published":
            await self._created(session, writer, comment_id, post, answer)
        else:
            await self._changed(session, comment_id, None, status, 1)
        return await as_seen(session, author, comment_id)

    async def _parent(
        self, session: AsyncSession, seen: dict[str, Any], post_id: UUID, parent_id: UUID
    ) -> Answer:
        """The comment answered and its top-level comment, both shown in full to the writer, or
        404 as for a comment that does not exist; the top-level one is locked after the post."""
        ref = (await session.execute(_REF, {"id": parent_id})).first()
        if ref is None or ref.post_id != post_id:
            raise missing()
        top_id = ref.parent_comment_id or parent_id
        top = (await session.execute(_LOCK, {"id": top_id})).one()
        params = seen | {"post": post_id}
        answered = (await session.execute(_SHOWN, params | {"id": parent_id})).scalar_one_or_none()
        top_author = answered
        if top_id != parent_id:
            top_author = (
                await session.execute(_SHOWN, params | {"id": top_id})
            ).scalar_one_or_none()
        if answered is None or top_author is None:
            raise missing()
        mention = answered if ref.parent_comment_id is not None else None  # R3: a reply's author
        return Answer(top_id, top.reply_count, top_author, mention)

    async def _created(
        self, session: AsyncSession, writer: Writer, comment_id: UUID, post: Any, answer: Answer
    ) -> None:
        """``comment.created`` with who may be told (DEC-065 item 12): the post's author and, for
        a reply, the top-level comment's author named by ``parent_id``; never the writer, nobody
        hidden from the writer, so an adult's reply never reaches a member under 16 (AC-COMM-37)."""
        post_author, top_author = post.author_id, answer.top_author
        others = [user for user in {post_author, top_author} if user and user != writer.id]
        told: set[UUID] = set()
        if others:
            params = {"ids": others, "viewer": writer.id, "sees_under_16": writer.minor}
            told = set((await session.execute(_VISIBLE_TO_WRITER, params)).scalars())
        payload = {
            "comment_id": comment_id,
            "post_id": post.id,
            "parent_id": answer.top_id,
            "notify_post_author": post_author in told,
            "notify_parent_author": top_author is not None and top_author in told,
        }
        key = f"comment.created:{comment_id}"
        await self._outbox.add(
            session, NewEvent("comment.created", "comment", comment_id, payload, key)
        )

    async def _lock_own(self, session: AsyncSession, author: UUID, comment_id: UUID) -> Locked:
        ref = (await session.execute(_MINE, {"id": comment_id, "me": author})).first()
        if ref is None:
            raise missing()
        post_count = (await session.execute(_LOCK_POST, {"id": ref.post_id})).scalar_one()
        top_count = None
        if ref.parent_comment_id is not None:
            top_count = (
                (await session.execute(_LOCK, {"id": ref.parent_comment_id})).one().reply_count
            )
        return Locked(
            (await session.execute(_LOCK, {"id": comment_id})).one(), post_count, top_count
        )

    async def _unpublish(self, session: AsyncSession, locked: Locked) -> None:
        row = locked.row
        await _shift(session, "post", row.post_id, -1, locked.post_count)
        if row.parent_comment_id is not None and locked.top_count is not None:
            await _shift(session, "reply", row.parent_comment_id, -1, locked.top_count)

    async def edit(
        self, author: UUID, comment_id: UUID, expected: int | None, draft: CommentDraft
    ) -> dict[str, Any]:
        async with self._db.transaction() as session:
            writer = await self._gates.writer(session, author, Write.TEXT)
            locked = await self._lock_own(session, author, comment_id)
            row = locked.row
            seen = await seen_by(session, author)
            post = (await session.execute(OPEN_POST, seen | {"id": row.post_id})).first()
            if row.status == "deleted" or post is None:
                raise missing()
            check_version(expected, row.version)
            now = self._clock.now()
            window = timedelta(minutes=int(self._config.value("comm.edit.window_minutes")))
            if now > row.created_at + window:
                raise AppError(EDIT_WINDOW_CLOSED, "the edit window is over")
            if row.status not in EDITABLE:
                raise AppError(CoreError.STATE_TRANSITION_INVALID, "this comment cannot be edited")
            body = self._body(draft.body)
            self._mentions.check_count(writer, draft.mention_ids)
            submission = Submission("comment", author, body, has_link(body))
            verdict = await self._premod.evaluate(session, submission)
            if verdict.decision is Decision.REJECT:
                raise blocked(verdict)
            status, audience = (
                held(verdict, writer, row.status),
                risen(row.audience_restriction, verdict),
            )
            written = row.edited_at or row.created_at  # when the old text was written
            revision = {"id": comment_id, "version": row.version, "body": row.body}
            await session.execute(_REVISION, revision | {"written": written})
            params = {"id": comment_id, "body": body, "masked": verdict.masked, "now": now}
            await session.execute(_EDIT, params | {"status": status, "audience": audience})
            if row.status == "published" and status != "published":
                await self._unpublish(session, locked)
            place = Place(post.author_id, "adults_only" in (post.audience_restriction, audience))
            added = await self._mentions.record(
                session, writer, place, ("comment", comment_id), draft.mention_ids
            )
            version = row.version + 1
            payload = {
                "comment_id": comment_id,
                "post_id": row.post_id,
                "version": version,
                "added_mention_ids": added,
            }
            key = f"comment.updated:{comment_id}:{version}"
            await self._outbox.add(
                session, NewEvent("comment.updated", "comment", comment_id, payload, key)
            )
            if status != row.status:
                await self._changed(session, comment_id, row.status, status, version)
            return await as_seen(session, author, comment_id)

    async def delete(self, author: UUID, comment_id: UUID) -> None:
        """The author's from every state the table of 12.4 allows, whether or not the post still
        shows (DEC-065 item 8); a comment removed by a moderator or rejected stays, for evidence
        and appeal: 409."""
        async with self._db.transaction() as session:
            await self._gates.writer(session, author, Write.DELETE)
            locked = await self._lock_own(session, author, comment_id)
            row = locked.row
            if row.status == "deleted":
                return  # repeating a delete changes nothing
            if row.status in KEPT:
                raise AppError(CoreError.STATE_TRANSITION_INVALID, "this comment cannot be deleted")
            await session.execute(_DELETE, {"id": comment_id, "now": self._clock.now()})
            if row.status == "published":
                await self._unpublish(session, locked)
            await self._changed(session, comment_id, row.status, "deleted", row.version + 1)

    async def _changed(
        self, session: AsyncSession, comment_id: UUID, before: str | None, after: str, version: int
    ) -> None:
        payload = {
            "content_type": "comment",
            "content_id": comment_id,
            "from": before,
            "to": after,
            "version": version,
        }
        key = f"content.status_changed:comment:{comment_id}:{after}:{version}"
        await self._outbox.add(
            session, NewEvent("content.status_changed", "comment", comment_id, payload, key)
        )
