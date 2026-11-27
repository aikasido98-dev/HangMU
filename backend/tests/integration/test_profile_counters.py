"""Nightly check of the profile counters (spec 11 §11.3 rule 5, §11.6; DEC-064 item 11,
DEC-066 item 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

import pytest

from app.core.clock import FrozenClock
from app.modules.profile.counters import CounterReconciliation

from .people import world

BEFORE_TWO = datetime(2026, 11, 20, 18, 30, tzinfo=UTC)  # 01:30 on 21/11 in Vietnam
AFTER_TWO = datetime(2026, 11, 20, 19, 10, tzinfo=UTC)  # 02:10 on 21/11 in Vietnam


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


async def counters(w: SimpleNamespace) -> set[tuple[Any, int, int]]:
    rows = await w.sql("SELECT user_id, followers_count, following_count FROM profile_counters")
    return {tuple(row) for row in rows}


@pytest.mark.anyio
async def test_counters_that_drifted_are_fixed_once_a_night_from_two(w: SimpleNamespace) -> None:
    a, b, c = await w.member(), await w.member(), await w.member()
    await w.follow(a, b)
    await w.follow(c, b)
    healthy = await counters(w)
    await w.sql("UPDATE profile_counters SET followers_count = 7 WHERE user_id = :i", i=b)
    await w.sql("DELETE FROM profile_counters WHERE user_id = :i", i=c)
    clock = FrozenClock(BEFORE_TWO)
    job = CounterReconciliation(w.db, clock)
    assert await job.run() == 0  # not yet 02:00 in Vietnam
    clock.set(AFTER_TWO)
    assert await job.run() == 2
    assert await counters(w) == healthy
    await w.sql("UPDATE profile_counters SET following_count = 9 WHERE user_id = :i", i=a)
    clock.advance(timedelta(hours=1))
    assert await job.run() == 0  # today's run is done; the drift waits for tomorrow
    clock.set(datetime(2026, 11, 21, 1, 10, tzinfo=UTC))  # 08:10, still 21/11 in Vietnam
    assert await job.run() == 0  # a new UTC date is not a new day
    clock.advance(timedelta(days=1))
    assert await job.run() == 1
    assert await counters(w) == healthy


@pytest.mark.anyio
async def test_a_post_count_that_drifted_is_fixed_too(w: SimpleNamespace) -> None:
    member = await w.member()
    await w.sql("UPDATE profile_counters SET posts_count = 3 WHERE user_id = :i", i=member)
    assert await CounterReconciliation(w.db, FrozenClock(AFTER_TWO)).run() >= 1
    fixed = await w.sql("SELECT posts_count FROM profile_counters WHERE user_id = :i", i=member)
    assert fixed.scalar_one() == 0  # no published post
