"""Reading comment threads (spec 12 R16, R42; HM-COMM-105, 106, 112, 125; AC-COMM-03, AC-COMM-35;
DEC-065 items 5, 6 and 12).

Top-level comments and replies run oldest first by (``created_at``, ``id``). Each row appears as the
comment, as the "Nội dung đã ẩn" placeholder of an adults-only comment for a viewer who is not an
adult, as a tombstone with neither author nor text while a top-level comment no longer shows but
one of its replies does, or not at all (DEC-065 item 6). Every filter sits in the keyset query
before ``LIMIT n + 1``, so pages stay full and a cursor never names a hidden comment. A post that
does not show to the viewer has no thread: 404.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.core.pagination import Page, page_limit

from .deps import Deps
from .visibility import VIEWER_ADULT, comment_kind, post_open, tombstone

COLUMNS = (
    "c.id, c.post_id, c.parent_comment_id, c.author_id, pr.nickname, pr.avatar_preset,"
    " COALESCE(c.body_masked, c.body) AS body, c.status, c.audience_restriction, c.reply_count,"
    " c.reaction_count, c.version, c.created_at, c.edited_at,"
    " EXISTS (SELECT 1 FROM comment_reactions r WHERE r.comment_id = c.id"
    "   AND r.user_id = :viewer) AS liked"
)
_FROM = (
    " FROM comments c JOIN users a ON a.id = c.author_id"
    " JOIN user_profiles pr ON pr.user_id = c.author_id"
)
_AFTER = (
    " AND (CAST(:after_at AS timestamptz) IS NULL OR (c.created_at, c.id)"
    " > (CAST(:after_at AS timestamptz), CAST(:after_id AS uuid)))"
)
_TOP = text(
    f"SELECT * FROM (SELECT {COLUMNS}, {comment_kind(top=True)} AS kind,"  # noqa: S608
    f" {tombstone()} AS tombstone{_FROM}"
    f" WHERE c.post_id = :post AND c.parent_comment_id IS NULL{_AFTER}) x"
    " WHERE x.kind IS NOT NULL ORDER BY x.created_at, x.id LIMIT :n"
)
_REPLIES = text(
    f"SELECT * FROM (SELECT {COLUMNS}, {comment_kind(top=False)} AS kind,"  # noqa: S608
    f" NULL AS tombstone{_FROM} WHERE c.parent_comment_id = :parent{_AFTER}) x"
    " WHERE x.kind IS NOT NULL ORDER BY x.created_at, x.id LIMIT :n"
)
_ONE = text(
    f"SELECT {COLUMNS}, {comment_kind(top=True)} AS kind, {tombstone()} AS tombstone"
    f"{_FROM} WHERE c.id = :id"
)
OPEN_POST = text(
    "SELECT p.id, p.author_id, p.status, p.comments_locked, p.audience_restriction"  # noqa: S608
    " FROM posts p"
    f" JOIN users a ON a.id = p.author_id WHERE p.id = :id AND {post_open()}"
)


def comment_json(row: Any, viewer: UUID) -> dict[str, Any]:
    """A comment of 12 §12.6 as this viewer sees it: the comment, a placeholder or a tombstone.
    ``version`` goes to the author only (DEC-065 item 12)."""
    shape = {
        "id": row.id,
        "post_id": row.post_id,
        "parent_comment_id": row.parent_comment_id,
        "kind": row.kind,
        "reply_count": row.reply_count,
        "created_at": row.created_at,
    }
    if row.kind == "tombstone":
        return shape | {"tombstone": row.tombstone}
    if row.kind != "comment":
        return shape  # hidden_for_minor: no author, no text (R42)
    shape |= {
        "author": {
            "id": row.author_id,
            "nickname": row.nickname,
            "avatar_preset": row.avatar_preset,
        },
        "body": row.body,
        "status": row.status,
        "audience_restriction": row.audience_restriction,
        "reaction_count": row.reaction_count,
        "liked": row.liked,
        "edited_at": row.edited_at,
    }
    if row.author_id == viewer:
        shape["version"] = row.version
    return shape


def missing() -> AppError:
    return AppError(CoreError.NOT_FOUND, "comment not found")


async def seen_by(session: AsyncSession, viewer: UUID) -> dict[str, Any]:
    """The parameters of the visibility predicate for ``viewer``, read from ``users``."""
    adult = (await session.execute(text(VIEWER_ADULT), {"viewer": viewer})).scalar_one()
    return {"viewer": viewer, "viewer_adult": adult}


async def as_seen(session: AsyncSession, viewer: UUID, comment_id: UUID) -> dict[str, Any]:
    """One comment as ``viewer`` sees it; its author always sees it whole."""
    seen = await seen_by(session, viewer)
    return comment_json((await session.execute(_ONE, seen | {"id": comment_id})).one(), viewer)


class Threads:
    def __init__(self, deps: Deps) -> None:
        self._db, self._config, self._cursors = deps.db, deps.config, deps.cursors

    def _keys(self, cursor: str | None, filters: dict[str, str], viewer: UUID) -> list[Any]:
        if cursor is None:
            return [None, None]
        at, comment = self._cursors.decode(cursor, filters=filters, subject=str(viewer))
        return [datetime.fromisoformat(at), UUID(comment)]

    def _page(self, rows: Sequence[Any], size: int, filters: dict[str, str], viewer: UUID) -> Page:
        shown, next_cursor = rows[:size], None
        if len(rows) > size:
            last = shown[-1]
            keys = [last.created_at.isoformat(timespec="microseconds"), str(last.id)]
            next_cursor = self._cursors.encode(keys, filters=filters, subject=str(viewer))
        return Page([comment_json(row, viewer) for row in shown], next_cursor)

    def _size(self, limit: int | None) -> int:
        default = int(self._config.value("api.page.default_limit"))
        return page_limit(limit, default, int(self._config.value("api.page.max_size")))

    async def top_level(
        self, viewer: UUID, post_id: UUID, cursor: str | None, limit: int | None
    ) -> Page:
        filters, size = {"post": str(post_id)}, self._size(limit)
        after_at, after_id = self._keys(cursor, filters, viewer)
        async with self._db.transaction() as session:
            seen = await seen_by(session, viewer)
            if (await session.execute(OPEN_POST, seen | {"id": post_id})).first() is None:
                raise AppError(CoreError.NOT_FOUND, "post not found")
            params = seen | {"post": post_id, "after_at": after_at, "after_id": after_id}
            rows = (await session.execute(_TOP, params | {"n": size + 1})).all()
        return self._page(rows, size, filters, viewer)

    async def replies(
        self, viewer: UUID, comment_id: UUID, cursor: str | None, limit: int | None
    ) -> dict[str, Any]:
        """The replies of a top-level comment that appears to the viewer, with that comment in
        the form it appears in (DEC-065 item 6)."""
        filters, size = {"parent": str(comment_id)}, self._size(limit)
        after_at, after_id = self._keys(cursor, filters, viewer)
        async with self._db.transaction() as session:
            seen = await seen_by(session, viewer)
            head = (await session.execute(_ONE, seen | {"id": comment_id})).first()
            if head is None or head.parent_comment_id is not None or head.kind is None:
                raise missing()
            if (await session.execute(OPEN_POST, seen | {"id": head.post_id})).first() is None:
                raise missing()
            params = seen | {"parent": comment_id, "after_at": after_at, "after_id": after_id}
            rows = (await session.execute(_REPLIES, params | {"n": size + 1})).all()
        page = self._page(rows, size, filters, viewer).as_json()
        return page | {"parent": comment_json(head, viewer)}
