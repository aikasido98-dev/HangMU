"""The count of published posts in the header of PROF-01 (spec 11 §11.5, §11.6; DEC-066 item 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.modules.moderation.premod import Decision

from .community import publish_terms, send_post, writer
from .hooks import Hook, use_hook
from .people import world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        await publish_terms(env)
        yield env


async def shown(w: SimpleNamespace, member: UUID) -> int:
    me = await w.client.get("/me", headers=await w.bearer(member))
    return int(me.json()["counts"]["posts"])


@pytest.mark.anyio
async def test_the_count_follows_the_posts_that_are_published(w: SimpleNamespace) -> None:
    author = await writer(w)
    first = (await send_post(w, author)).json()["id"]
    second = (await send_post(w, author, "Bài thứ hai")).json()["id"]
    assert await shown(w, author) == 2
    use_hook(w, Hook(Decision.HOLD, "threat"))
    await send_post(w, author, "Bài phải chờ")
    assert await shown(w, author) == 2  # a post that waits is not counted
    headers = await w.bearer(author) | {"If-Match": '"v1"'}
    edited = await w.client.patch(f"/posts/{first}", json={"body": "Sửa"}, headers=headers)
    assert edited.json()["status"] == "pending_moderation"
    assert await shown(w, author) == 1  # back to the moderators: out of the count
    for _ in range(2):  # a repeated delete changes nothing
        await w.client.delete(f"/posts/{second}", headers=await w.bearer(author))
    assert await shown(w, author) == 0


@pytest.mark.anyio
async def test_a_member_aged_13_to_15_counts_only_what_a_moderator_published(
    w: SimpleNamespace,
) -> None:
    teen = await writer(w, "13_15")
    await send_post(w, teen)
    assert await shown(w, teen) == 0  # every post waits (R40), so the count tells nothing
