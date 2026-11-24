"""Likes and who liked over HTTP (spec 12 R8, R9, R46; HM-COMM-113, HM-COMM-121; AC-COMM-25, 32, 39;
DEC-065 items 9 and 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.modules.moderation.premod import Decision

from .community import events, publish_terms, send_post, writer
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


async def like(w: SimpleNamespace, user: UUID, post: str, kind: str = "post") -> Any:
    url = f"/targets/{kind}/{post}/reaction"
    return await w.client.put(url, json={"reaction_type": "like"}, headers=await w.bearer(user))


async def unlike(w: SimpleNamespace, user: UUID, post: str, kind: str = "post") -> Any:
    return await w.client.delete(f"/targets/{kind}/{post}/reaction", headers=await w.bearer(user))


def error(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


@pytest.mark.anyio
async def test_ac_comm_25_three_likes_then_two_unlikes_leave_the_count_as_it_was(
    w: SimpleNamespace,
) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    for _ in range(3):
        assert (await like(w, fan, post)).json() == {"liked": True, "reaction_count": 1}
    for _ in range(2):
        assert (await unlike(w, fan, post)).json() == {"liked": False, "reaction_count": 0}
    ((payload, key),) = await events(w, "reaction.created")
    assert payload == {
        "target_type": "post",
        "target_id": post,
        "actor_id": str(fan),
        "notify_author": True,
    }
    assert key == f"reaction.created:{post}:{fan}:20261121"  # the date in Vietnam


@pytest.mark.anyio
async def test_only_content_shown_in_full_takes_a_like(w: SimpleNamespace) -> None:
    poster, fan, blocker = await writer(w), await writer(w), await writer(w)
    use_hook(w, Hook(Decision.HOLD, "threat"))
    waiting = (await send_post(w, poster)).json()["id"]
    use_hook(w, Hook())
    theirs = (await send_post(w, blocker)).json()["id"]
    await w.block(blocker, fan)
    gone = (await send_post(w, poster)).json()["id"]
    await w.client.delete(f"/posts/{gone}", headers=await w.bearer(poster))
    for target in (waiting, theirs, gone):
        assert error(await like(w, fan, target)) == (404, "NOT_FOUND")
    own = await like(w, poster, waiting)
    assert error(own) == (409, "STATE_TRANSITION_INVALID")
    bad = await w.client.put(
        f"/targets/group/{gone}/reaction", json={}, headers=await w.bearer(fan)
    )
    assert bad.status_code == 422
