"""The feed, one member's posts and mention candidates over HTTP (spec 12 R17–R19, R42, R44;
HM-COMM-107, 110, 111, 122; AC-COMM-04, AC-COMM-30; DEC-065 items 5, 10, 11 and 16)."""

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest
from fakeredis import FakeAsyncRedis, FakeServer

from .community import publish_terms, writer
from .content import add_post
from .people import T0, world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        await publish_terms(env)
        yield env


@pytest.fixture
async def cached(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    redis = FakeAsyncRedis(server=FakeServer())
    async for env in world(fresh_database, redis=redis):
        await publish_terms(env)
        env.redis = redis
        yield env


async def feed(w: SimpleNamespace, viewer: UUID, **params: Any) -> Any:
    answer = await w.client.get("/feed", params=params, headers=await w.bearer(viewer))
    assert answer.status_code == 200, answer.json()
    return answer.json()


def ids(page: Any) -> list[str]:
    return [post["id"] for post in page["data"]]


@pytest.mark.anyio
async def test_ac_comm_04_posts_published_meanwhile_never_slip_into_later_pages(
    w: SimpleNamespace,
) -> None:
    author, reader = await writer(w), await writer(w)
    older = [str(await add_post(w, author, T0 - timedelta(minutes=n))) for n in range(25)]
    first = await feed(w, reader)
    assert ids(first) == older[:20] and first["has_more"]
    for n in range(5):
        await add_post(w, author, T0 + timedelta(minutes=n + 1))
    second = await feed(w, reader, cursor=first["next_cursor"])
    assert ids(second) == older[20:] and not second["has_more"]


@pytest.mark.anyio
async def test_ac_comm_30_following_shows_followed_members_and_oneself(w: SimpleNamespace) -> None:
    reader, followed, stranger = await writer(w), await writer(w), await writer(w)
    await w.follow(reader, followed)
    mine = await add_post(w, reader, T0 - timedelta(minutes=1))
    theirs = await add_post(w, followed, T0 - timedelta(minutes=2))
    await add_post(w, stranger, T0 - timedelta(minutes=3))
    assert ids(await feed(w, reader, filter="following")) == [str(mine), str(theirs)]
    assert len(ids(await feed(w, reader))) == 3


@pytest.mark.anyio
async def test_the_feed_holds_only_posts_shown_to_the_viewer(w: SimpleNamespace) -> None:
    author, reader, blocker, older = [await writer(w, b) for b in ("18_plus",) * 3 + ("16_17",)]
    shown = await add_post(w, author, T0 - timedelta(minutes=1))
    labelled = await add_post(w, author, T0 - timedelta(minutes=2))
    await w.sql("UPDATE posts SET audience_restriction = 'adults_only' WHERE id = :i", i=labelled)
    for status in ("pending_moderation", "deleted", "hidden"):
        await add_post(w, author, T0, status)
    theirs = await add_post(w, blocker, T0)
    await add_post(w, reader, T0, "pending_moderation")  # R18: not even one's own
    await w.block(blocker, reader)
    assert ids(await feed(w, reader)) == [str(shown), str(labelled)]
    assert ids(await feed(w, older)) == [str(theirs), str(shown)]  # no adults-only post (R42)


@pytest.mark.anyio
async def test_r19_the_first_page_of_latest_starts_from_the_cached_keys(
    cached: SimpleNamespace,
) -> None:
    w = cached
    await w.sql("UPDATE config_entries SET value = '3' WHERE key = 'api.page.max_size'")
    assert await w.app.state.config.refresh()
    author, reader, blocker = await writer(w), await writer(w), await writer(w)
    posts = [str(await add_post(w, author, T0 - timedelta(minutes=n))) for n in range(2, 7)]
    hidden = [str(await add_post(w, blocker, T0 - timedelta(seconds=n))) for n in (1, 2)]
    await w.block(blocker, reader)
    first = await feed(w, reader, limit=3)  # the 4 cached keys hold 2 hidden posts
    assert ids(first) == posts[:3] and first["has_more"]
    keys = json.loads(await w.redis.get("feed:latest:ids"))
    assert [key[0] for key in keys] == hidden + posts[:2]
    await w.sql("UPDATE posts SET status = 'deleted' WHERE id = :i", i=posts[0])
    again = await feed(w, reader, limit=3)  # still the cached keys, read again with today's rows
    assert ids(again) == posts[1:4]
    assert ids(await feed(w, reader, limit=3, cursor=again["next_cursor"])) == posts[4:]


@pytest.mark.anyio
async def test_a_cache_built_for_smaller_pages_still_fills_a_bigger_one(
    cached: SimpleNamespace,
) -> None:
    w = cached
    size = "UPDATE config_entries SET value = :v WHERE key = 'api.page.max_size'"
    await w.sql(size, v="3")
    assert await w.app.state.config.refresh()
    author, reader = await writer(w), await writer(w)
    posts = [str(await add_post(w, author, T0 - timedelta(minutes=n))) for n in range(6)]
    assert ids(await feed(w, reader, limit=3)) == posts[:3]  # caches 4 keys
    await w.sql(size, v="10")
    assert await w.app.state.config.refresh()
    bigger = await feed(w, reader, limit=10)  # within the cache's lifetime
    assert ids(bigger) == posts and not bigger["has_more"]
