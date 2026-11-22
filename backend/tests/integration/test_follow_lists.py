"""GET /users/{id}/followers and /following (spec 11 HM-PROF-203, PROF-04; 18 §18.3.3; 22.5;
DEC-064 items 3 and 9)."""

import asyncio
import base64
import json
import sys
from collections.abc import AsyncIterator, Sequence
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.core.ratelimit import Bucket, LimitClass
from app.modules.profile.visibility import Level

from .people import world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


async def followed_by(w: SimpleNamespace, owner: UUID, fans: Sequence[UUID]) -> None:
    for fan in fans:  # one second apart, oldest first
        w.clock.advance(timedelta(seconds=1))
        await w.follow(fan, owner)


async def listing(
    w: SimpleNamespace, viewer: UUID, owner: UUID, kind: str = "followers", **params: Any
) -> Any:
    auth = await w.bearer(viewer)
    return await w.client.get(f"/users/{owner}/{kind}", params=params, headers=auth)


@pytest.mark.anyio
async def test_hm_prof_203_newest_first_by_cursor_with_the_viewers_follow_state(
    w: SimpleNamespace,
) -> None:
    owner, viewer = await w.member(), await w.member()
    fans = [await w.member() for _ in range(5)]
    await followed_by(w, owner, fans)
    await w.follow(viewer, fans[3])
    first = (await listing(w, viewer, owner, limit=2)).json()
    assert [row["id"] for row in first["data"]] == [str(fans[4]), str(fans[3])]
    assert [row["following"] for row in first["data"]] == [False, True]
    assert first["has_more"] is True
    rest = (await listing(w, viewer, owner, limit=10, cursor=first["next_cursor"])).json()
    assert [row["id"] for row in rest["data"]] == [str(fan) for fan in reversed(fans[:3])]
    assert (rest["has_more"], rest["next_cursor"]) == (False, None)
    following = (await listing(w, viewer, viewer, "following")).json()
    assert [row["id"] for row in following["data"]] == [str(fans[3])]
    other_list = await listing(w, viewer, owner, "following", cursor=first["next_cursor"])
    someone_else = await listing(w, fans[0], owner, cursor=first["next_cursor"])
    for answer in (other_list, someone_else):  # a cursor belongs to one list and one viewer
        assert (answer.status_code, answer.json()["error"]["code"]) == (400, "CURSOR_INVALID")


@pytest.mark.anyio
async def test_the_follow_lists_level_decides_who_reads_the_lists(w: SimpleNamespace) -> None:
    owner = await w.member(levels={"follow_lists": Level.FOLLOWERS})
    fan, stranger = await w.member(), await w.member()
    await w.follow(fan, owner)
    assert (await listing(w, stranger, owner)).status_code == 404
    assert (await listing(w, fan, owner)).status_code == 200
    private = await w.member(levels={"follow_lists": Level.PRIVATE})
    assert (await listing(w, fan, private, "following")).status_code == 404
    assert (await listing(w, private, private, "following")).status_code == 200


@pytest.mark.anyio
async def test_lists_of_a_hidden_owner_look_missing_whatever_their_level(
    w: SimpleNamespace,
) -> None:
    viewer = await w.member()
    leaving, blocker, child = await w.member(), await w.member(), await w.member("13_15")
    await w.sql("UPDATE users SET deletion_scheduled_for = now() WHERE id = :i", i=leaving)
    await w.block(blocker, viewer)
    for owner in (leaving, blocker, child):  # all keep public lists
        for kind in ("followers", "following"):
            answer = await listing(w, viewer, owner, kind)
            assert (answer.status_code, answer.json()["error"]["code"]) == (404, "NOT_FOUND")


@pytest.mark.anyio
async def test_rows_hidden_from_the_viewer_never_appear_nor_reach_the_cursor(
    w: SimpleNamespace,
) -> None:
    viewer, teen = await w.member(), await w.member("16_17")
    visible_old, child, blocked, suspended, visible_new = (
        await w.member(),
        await w.member("13_15"),
        await w.member(),
        await w.member(),
        await w.member(),
    )
    await w.block(viewer, blocked)
    await followed_by(w, teen, [visible_old, child, blocked, suspended, visible_new])
    await w.sql("UPDATE users SET status = 'suspended' WHERE id = :i", i=suspended)
    first = (await listing(w, viewer, teen, limit=1)).json()
    assert [row["id"] for row in first["data"]] == [str(visible_new)] and first["has_more"]
    body = first["next_cursor"].split(".")[0]
    payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    assert str(visible_new) in payload["k"]  # only the last row returned
    rest = (await listing(w, viewer, teen, cursor=first["next_cursor"])).json()
    assert [row["id"] for row in rest["data"]] == [str(visible_old)]
    full = (await listing(w, viewer, teen, limit=2)).json()  # hidden rows never shorten a page
    assert [row["id"] for row in full["data"]] == [str(visible_new), str(visible_old)]
    assert (full["has_more"], full["next_cursor"]) == (False, None)
    young = (await listing(w, child, teen)).json()  # a member under 18 sees the child
    assert str(child) in [row["id"] for row in young["data"]]


@pytest.mark.anyio
async def test_an_adult_still_sees_children_who_follow_them_in_their_own_list(
    w: SimpleNamespace,
) -> None:
    adult, child, stranger = await w.member(), await w.member("13_15"), await w.member()
    await w.follow(child, adult)
    own = (await listing(w, adult, adult)).json()
    assert [row["id"] for row in own["data"]] == [str(child)]  # to block or report them
    assert (await w.client.get(f"/users/{child}", headers=await w.bearer(adult))).status_code == 404
    assert (await listing(w, stranger, adult)).json()["data"] == []


class RecordingLimiter:
    def __init__(self) -> None:
        self.classes: list[LimitClass] = []

    async def check(self, limit_class: LimitClass, buckets: Sequence[Bucket], **_: Any) -> None:
        self.classes.append(limit_class)


@pytest.mark.anyio
async def test_each_page_counts_as_a_profile_view(w: SimpleNamespace) -> None:
    limiter = RecordingLimiter()
    w.app.state.rate_limiter = limiter
    viewer, owner = await w.member(), await w.member()
    await listing(w, viewer, owner)
    await listing(w, viewer, owner, "following")
    assert limiter.classes == [LimitClass.PROFILE_VIEW] * 2
