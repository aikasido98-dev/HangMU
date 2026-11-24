"""Likes and who liked over HTTP (spec 12 R8, R9, R46; HM-COMM-113, HM-COMM-121; AC-COMM-25, 32, 39;
DEC-065 items 9 and 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.modules.moderation.premod import Decision

from .community import events, fresh_key, publish_terms, send_post, writer
from .hooks import Hook, use_hook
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


async def like(w: SimpleNamespace, user: UUID, post: str, kind: str = "post") -> Any:
    url = f"/targets/{kind}/{post}/reaction"
    return await w.client.put(url, json={"reaction_type": "like"}, headers=await w.bearer(user))


async def unlike(w: SimpleNamespace, user: UUID, post: str, kind: str = "post") -> Any:
    return await w.client.delete(f"/targets/{kind}/{post}/reaction", headers=await w.bearer(user))


async def likers(w: SimpleNamespace, viewer: UUID, post: str) -> list[str]:
    answer = await w.client.get(f"/targets/post/{post}/reactions", headers=await w.bearer(viewer))
    assert answer.status_code == 200, answer.json()
    return [row["id"] for row in answer.json()["data"]]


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


@pytest.mark.anyio
async def test_ac_comm_32_39_children_like_and_locked_accounts_only_take_back(
    w: SimpleNamespace,
) -> None:
    poster, child, reviewed = await writer(w), await writer(w, "under_13"), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    assert (await like(w, child, post)).status_code == 200  # R39: likes are fine under 13
    assert (await like(w, reviewed, post)).status_code == 200
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    assert error(await like(w, reviewed, post)) == (403, "MINR_AGE_RESTRICTED")
    taken_back = await unlike(w, reviewed, post)
    assert taken_back.json() == {"liked": False, "reaction_count": 1}


@pytest.mark.anyio
async def test_a_member_takes_a_like_back_after_the_author_blocks_them(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    await like(w, fan, post)
    await w.block(poster, fan)
    assert (await unlike(w, fan, post)).json() == {"liked": False, "reaction_count": 0}
    assert error(await unlike(w, fan, post)) == (404, "NOT_FOUND")  # nothing left to take back


@pytest.mark.anyio
async def test_hc_comm_121_who_liked_skips_hidden_members_and_keeps_the_count(
    w: SimpleNamespace,
) -> None:
    poster, adult, teen, older, blocked, leaving = [
        await writer(w, band)
        for band in ("18_plus", "18_plus", "13_15", "16_17", "18_plus", "18_plus")
    ]
    post = (await send_post(w, poster)).json()["id"]
    for member in (adult, teen, older, blocked, leaving):
        w.clock.advance(timedelta(seconds=1))
        await like(w, member, post)
    await w.block(poster, blocked)
    await w.sql(
        "UPDATE users SET deletion_scheduled_for = :t WHERE id = :i",
        i=leaving,
        t=T0 + timedelta(days=30),
    )
    newest_first = [str(older), str(adult)]  # under 16, blocked and leaving members drop out
    assert await likers(w, poster, post) == newest_first
    # A block hides only between the two members; a minor viewer sees members aged 13–15.
    assert await likers(w, older, post) == [str(blocked), str(older), str(teen), str(adult)]
    seen = await w.client.get(f"/posts/{post}", headers=await w.bearer(poster))
    assert seen.json()["reaction_count"] == 5  # R9: the count is global


@pytest.mark.anyio
async def test_an_adult_author_is_not_told_about_a_like_from_under_16(w: SimpleNamespace) -> None:
    poster, teen, adult = await writer(w), await writer(w, "13_15"), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    for member in (teen, adult, poster):
        await like(w, member, post)
    told = [payload["notify_author"] for payload, _ in await events(w, "reaction.created")]
    assert told == [False, True, False]  # nobody is told of their own like


@pytest.mark.anyio
async def test_comments_take_likes_too(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    url = f"/posts/{post}/comments"
    said = await w.client.post(
        url, json={"body": "Hay"}, headers=await w.bearer(poster) | fresh_key()
    )
    comment = said.json()["id"]
    assert (await like(w, fan, comment, "comment")).json() == {"liked": True, "reaction_count": 1}
    shown = await w.client.get(url, headers=await w.bearer(fan))
    assert (shown.json()["data"][0]["liked"], shown.json()["data"][0]["reaction_count"]) == (
        True,
        1,
    )


@pytest.mark.anyio
async def test_ones_own_published_comment_hidden_from_oneself_answers_404(
    w: SimpleNamespace,
) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    url = f"/posts/{post}/comments"
    said = await w.client.post(url, json={"body": "Hay"}, headers=await w.bearer(fan) | fresh_key())
    await w.block(poster, fan)  # the post no longer shows to the comment's author
    assert error(await like(w, fan, said.json()["id"], "comment")) == (404, "NOT_FOUND")


@pytest.mark.anyio
async def test_a_viewer_under_age_review_counts_as_an_adult_in_who_liked(
    w: SimpleNamespace,
) -> None:
    poster, teen, reviewed = await writer(w), await writer(w, "13_15"), await writer(w, "16_17")
    post = (await send_post(w, poster)).json()["id"]
    await like(w, teen, post)
    assert await likers(w, reviewed, post) == [str(teen)]
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    assert await likers(w, reviewed, post) == []  # DEC-065 items 5 and 9
