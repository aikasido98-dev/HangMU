"""The feed and one member's posts (spec 12 R17–R19, HM-COMM-110, 111, 122; AC-COMM-04, AC-COMM-30;
DEC-065 items 5, 10 and 16).

``GET /feed`` runs newest first by (``published_at``, ``id``) over posts shown to the viewer;
"following" keeps the viewer's own posts and those of the members they follow. The cursor is signed,
bound to the viewer and the filter, and holds only the keys of the last post returned, so posts
published meanwhile never slip into later pages and posts hidden meanwhile are skipped.

The first page of "latest" starts from ``feed:latest:ids`` (R19): the keys of the newest
``api.page.max_size + 1`` published posts, kept ``cache.feed.latest_ttl_seconds``. Those posts are
read again with the viewer's predicate and today's keys, and when fewer than the page remain the
keyset goes on after the last cached key; without Redis, or when it fails, the database answers.

``GET /users/{id}/posts``: the owner sees every state but deleted, by (``created_at``, ``id``) as
12.6 says; anyone else needs the profile visible (DEC-064 item 2, else 404) and sees the posts shown
to them by (``published_at``, ``id``), since an order by creation would tell which posts waited for
a moderator (DEC-065 item 16).
"""

from __future__ import annotations

import json
import logging
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.core.pagination import Page, page_limit
from app.modules.profile.access import MINORS, VIEWER_BAND, VISIBLE

from .deps import Deps
from .posts import CARD, card_json
from .visibility import VIEWER_ADULT, post_shown

_log = logging.getLogger("hangmu.community")
FILTERS = ("latest", "following")
CACHE_KEY = "feed:latest:ids"

_FROM = (
    " FROM posts p JOIN users a ON a.id = p.author_id"
    " JOIN user_profiles pr ON pr.user_id = p.author_id"
)
_FOLLOWED = (
    " AND (NOT :following OR p.author_id = :viewer OR p.author_id IN"
    " (SELECT f.followee_id FROM follows f WHERE f.follower_id = :viewer))"
)
_BEFORE = (
    " AND (CAST(:after_at AS timestamptz) IS NULL OR (p.{at}, p.id)"
    " < (CAST(:after_at AS timestamptz), CAST(:after_id AS uuid)))"
)
_FEED = text(
    f"SELECT {CARD}{_FROM} WHERE {post_shown()}{_FOLLOWED}"
    f"{_BEFORE.format(at='published_at')} ORDER BY p.published_at DESC, p.id DESC LIMIT :n"
)
_CACHED = text(f"SELECT {CARD}{_FROM} WHERE p.id = ANY(CAST(:ids AS uuid[])) AND {post_shown()}")
_NEWEST = text(
    "SELECT id, published_at FROM posts WHERE status = 'published'"
    " ORDER BY published_at DESC, id DESC LIMIT :n"
)
_OWNER = text(f"SELECT ({VISIBLE}) FROM users u WHERE u.id = :owner")  # noqa: S608
_MINE = text(
    f"SELECT {CARD}{_FROM} WHERE p.author_id = :viewer AND p.status <> 'deleted'"
    f"{_BEFORE.format(at='created_at')} ORDER BY p.created_at DESC, p.id DESC LIMIT :n"
)
_THEIRS = text(
    f"SELECT {CARD}{_FROM} WHERE p.author_id = :owner AND {post_shown()}"
    f"{_BEFORE.format(at='published_at')} ORDER BY p.published_at DESC, p.id DESC LIMIT :n"
)


class Cache(Protocol):
    async def get(self, name: str) -> Any: ...
    async def set(self, name: str, value: str, ex: int | None = None) -> Any: ...


def _key(row: Any, at: str) -> list[str]:
    return [getattr(row, at).isoformat(timespec="microseconds"), str(row.id)]


class Feed:
    def __init__(self, deps: Deps, redis: Cache | None) -> None:
        self._db, self._config, self._cursors, self._redis = (
            deps.db,
            deps.config,
            deps.cursors,
            redis,
        )

    def _size(self, limit: int | None) -> int:
        default = int(self._config.value("api.page.default_limit"))
        return page_limit(limit, default, int(self._config.value("api.page.max_size")))

    def _after(self, cursor: str | None, filters: dict[str, str], viewer: UUID) -> list[Any]:
        if cursor is None:
            return [None, None]
        at, post = self._cursors.decode(cursor, filters=filters, subject=str(viewer))
        return [datetime.fromisoformat(at), UUID(post)]

    def _page(
        self, rows: Sequence[Any], size: int, at: str, filters: dict[str, str], viewer: UUID
    ) -> Page:
        shown, next_cursor = list(rows[:size]), None
        if len(rows) > size:
            keys = _key(shown[-1], at)
            next_cursor = self._cursors.encode(keys, filters=filters, subject=str(viewer))
        return Page([card_json(row, viewer) for row in shown], next_cursor)

    async def _seen(self, session: AsyncSession, viewer: UUID) -> dict[str, Any]:
        adult = (await session.execute(text(VIEWER_ADULT), {"viewer": viewer})).scalar_one()
        return {"viewer": viewer, "viewer_adult": adult}

    async def page(self, viewer: UUID, kind: str, cursor: str | None, limit: int | None) -> Page:
        filters, size = {"filter": kind}, self._size(limit)
        after_at, after_id = self._after(cursor, filters, viewer)
        async with self._db.transaction() as session:
            params = await self._seen(session, viewer) | {"following": kind == "following"}
            if kind == "latest" and cursor is None and self._redis is not None:
                rows = await self._first_latest(session, params, size)
            else:
                params |= {"after_at": after_at, "after_id": after_id, "n": size + 1}
                rows = list((await session.execute(_FEED, params)).all())
        return self._page(rows, size, "published_at", filters, viewer)

    async def _first_latest(
        self, session: AsyncSession, params: dict[str, Any], size: int
    ) -> list[Any]:
        """The first page of "latest" from the cached keys (R19, DEC-065 item 10)."""
        cached = await self._cached_keys(session)
        rows = list(
            (await session.execute(_CACHED, params | {"ids": [k[0] for k in cached]})).all()
        )
        rows.sort(key=lambda row: (row.published_at, row.id), reverse=True)
        if len(rows) <= size and cached:  # the cache ran out before the page did
            last_at, last_id = datetime.fromisoformat(cached[-1][1]), UUID(cached[-1][0])
            more = params | {"after_at": last_at, "after_id": last_id, "n": size + 1 - len(rows)}
            rows += list((await session.execute(_FEED, more)).all())
        return rows[: size + 1]

    async def _cached_keys(self, session: AsyncSession) -> list[list[str]]:
        assert self._redis is not None
        try:
            raw = await self._redis.get(CACHE_KEY)
            if raw is not None:
                return list(json.loads(raw))
        except Exception as exc:  # Redis down: the database answers (DEC-065 item 10)
            _log.warning("feed cache unavailable: %s", type(exc).__name__)
            return await self._newest(session)
        keys = await self._newest(session)
        ttl = timedelta(seconds=int(self._config.value("cache.feed.latest_ttl_seconds")))
        try:
            await self._redis.set(CACHE_KEY, json.dumps(keys), ex=int(ttl.total_seconds()))
        except Exception as exc:  # the page is still right; the next request tries again
            _log.warning("feed cache not written: %s", type(exc).__name__)
        return keys

    async def _newest(self, session: AsyncSession) -> list[list[str]]:
        depth = int(self._config.value("api.page.max_size")) + 1
        rows = (await session.execute(_NEWEST, {"n": depth})).all()
        return [[str(row.id), row.published_at.isoformat(timespec="microseconds")] for row in rows]

    async def of_member(
        self, viewer: UUID, owner: UUID, cursor: str | None, limit: int | None
    ) -> Page:
        mine = viewer == owner
        filters, size = {"posts_of": str(owner)}, self._size(limit)
        after_at, after_id = self._after(cursor, filters, viewer)
        at = "created_at" if mine else "published_at"
        async with self._db.transaction() as session:
            params = await self._seen(session, viewer) | {"owner": owner}
            if not mine:
                band = (await session.execute(text(VIEWER_BAND), params)).scalar_one()
                visible = await session.execute(_OWNER, params | {"sees_under_16": band in MINORS})
                if not visible.scalar_one_or_none():
                    raise AppError(CoreError.NOT_FOUND, "user not found")
            params |= {"after_at": after_at, "after_id": after_id, "n": size + 1}
            rows = (await session.execute(_MINE if mine else _THEIRS, params)).all()
        return self._page(rows, size, at, filters, viewer)
