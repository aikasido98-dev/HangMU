"""PUT and DELETE /users/{id}/follow (spec 11 HM-PROF-201, 202, 204, §11.3 rule 5, AC-PROF-12,
AC-PROF-16, TC-PROF-007; 22.5; DEC-064 item 4)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest

from app.core.errors import AppError

from .people import world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


async def counts(w: SimpleNamespace, user: UUID) -> tuple[int, int]:
    row = await w.sql(
        "SELECT followers_count, following_count FROM profile_counters WHERE user_id = :i", i=user
    )
    followers, following = row.one()
    return followers, following


async def put(w: SimpleNamespace, follower: UUID, followee: UUID) -> Any:
    return await w.client.put(f"/users/{followee}/follow", headers=await w.bearer(follower))


async def events(w: SimpleNamespace, kind: str) -> list[Any]:
    rows = await w.sql(
        "SELECT payload, dedupe_key FROM outbox_events WHERE event_type = :k ORDER BY id", k=kind
    )
    return rows.all()


@pytest.mark.anyio
async def test_ac_prof_16_three_puts_make_one_follow_and_count_once(w: SimpleNamespace) -> None:
    fan, star = await w.member(), await w.member()
    for _ in range(3):
        assert (await put(w, fan, star)).status_code == 204
    rows = await w.sql("SELECT count(*) FROM follows WHERE follower_id = :a", a=fan)
    assert rows.scalar_one() == 1
    assert await counts(w, star) == (1, 0) and await counts(w, fan) == (0, 1)
    created = await events(w, "follow.created")
    assert len(created) == 1
    payload, key = created[0]
    assert payload == {"followee_id": str(star), "actor_id": str(fan), "notify_followee": True}
    assert key == f"follow.created:{star}:{fan}:20261121"  # Vietnam's date, not UTC's 20/11


@pytest.mark.anyio
async def test_hm_prof_201_unfollow_is_idempotent_and_never_tells_who_exists(
    w: SimpleNamespace,
) -> None:
    fan, star = await w.member(), await w.member()
    await put(w, fan, star)
    auth = await w.bearer(fan)
    for target in (star, star, uuid7(), fan):
        assert (await w.client.delete(f"/users/{target}/follow", headers=auth)).status_code == 204
    assert await counts(w, star) == (0, 0) and await counts(w, fan) == (0, 0)
    deleted = await events(w, "follow.deleted")
    assert len(deleted) == 1 and deleted[0][0] == {"followee_id": str(star), "actor_id": str(fan)}
    self_follow = await put(w, fan, fan)
    assert (self_follow.status_code, self_follow.json()["error"]["code"]) == (
        422,
        "VALIDATION_FAILED",
    )


@pytest.mark.anyio
async def test_ac_prof_12_hm_prof_202_no_follow_across_a_block_or_to_a_hidden_profile(
    w: SimpleNamespace,
) -> None:
    blocker, blocked = await w.member(), await w.member()
    await w.block(blocker, blocked)
    for follower, followee in ((blocked, blocker), (blocker, blocked)):
        answer = await put(w, follower, followee)
        assert (answer.status_code, answer.json()["error"]["code"]) == (404, "NOT_FOUND")
    fan = await w.member()
    for hidden in (await w.member(status="suspended"), uuid7()):
        assert (await put(w, fan, hidden)).status_code == 404


@pytest.mark.anyio
async def test_22_5_who_may_follow_whom(w: SimpleNamespace) -> None:
    adult, teen = await w.member(), await w.member("16_17")
    child, young = await w.member("13_15"), await w.member("under_13")
    for follower, followee, status in (
        (adult, child, 404),  # members under 16 are followed only by members under 18
        (adult, young, 404),
        (young, adult, 404),  # a member under 13 follows only members under 18
        (young, teen, 204),
        (teen, child, 204),
        (child, adult, 204),
        (adult, teen, 204),
    ):
        assert (await put(w, follower, followee)).status_code == status, (follower, followee)
    notices = {
        row[0]["actor_id"]: row[0]["notify_followee"] for row in await events(w, "follow.created")
    }
    assert notices[str(child)] is False  # the adult would see a child they cannot open
    assert notices[str(adult)] is True


@pytest.mark.anyio
async def test_tc_prof_007_the_limit_counts_the_locked_counter(w: SimpleNamespace) -> None:
    fan, old, new = await w.member(), await w.member(), await w.member()
    await put(w, fan, old)
    await w.sql("UPDATE profile_counters SET following_count = 5000 WHERE user_id = :i", i=fan)
    refused = await put(w, fan, new)
    assert (refused.status_code, refused.json()["error"]["code"]) == (409, "PROF_FOLLOW_LIMIT")
    assert refused.json()["error"]["details"] == {"max": 5000}
    assert (await put(w, fan, old)).status_code == 204  # repeating a follow stays idempotent


@pytest.mark.anyio
async def test_concurrent_writers_neither_deadlock_nor_pass_the_limit(w: SimpleNamespace) -> None:
    follows = w.app.state.follows
    a, b = await w.member(), await w.member()
    await asyncio.gather(follows.follow(a, b), follows.follow(b, a), follows.unfollow(a, b))
    rows = await w.sql("SELECT follower_id, followee_id FROM follows")
    edges = {(row.follower_id, row.followee_id) for row in rows}
    assert (b, a) in edges
    assert await counts(w, a) == (1, int((a, b) in edges))
    c, d, e = await w.member(), await w.member(), await w.member()
    await w.sql("UPDATE profile_counters SET following_count = 4999 WHERE user_id = :i", i=c)
    results = await asyncio.gather(
        follows.follow(c, d), follows.follow(c, e), return_exceptions=True
    )
    refused = [r for r in results if isinstance(r, AppError)]
    assert len(refused) == 1 and refused[0].code == "PROF_FOLLOW_LIMIT"
    assert (await counts(w, c))[1] == 5000


@pytest.mark.anyio
async def test_an_unfollow_logs_counters_that_drifted(
    w: SimpleNamespace, caplog: pytest.LogCaptureFixture
) -> None:
    fan, star = await w.member(), await w.member()
    await put(w, fan, star)
    await w.sql("UPDATE profile_counters SET followers_count = 0 WHERE user_id = :i", i=star)
    with caplog.at_level("WARNING", logger="hangmu.profile"):
        answer = await w.client.delete(f"/users/{star}/follow", headers=await w.bearer(fan))
    assert answer.status_code == 204 and await counts(w, star) == (0, 0)
    assert "drifted" in caplog.text
