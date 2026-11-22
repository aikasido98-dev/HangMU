"""Anti-spam limits on posts and comments (spec 12 R4; AC-COMM-27 at the service; 22.5; DEC-065
item 4)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any

import pytest

from app.modules.community.limits import Limits

from .content import add_comment, add_post, passes, refusal, settled, young
from .people import T0, world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


@pytest.mark.anyio
async def test_ac_comm_27_new_account_posts_until_midnight_in_vietnam(w: SimpleNamespace) -> None:
    author, config = await w.member(), w.app.state.config
    limits, cap = Limits(config, w.clock), config.value("comm.post.max_per_day.new_account")
    await add_post(w, author, T0 - timedelta(hours=1, minutes=1))  # 23:59 yesterday in Vietnam
    await add_post(w, author, T0, "deleted")  # deleting does not give the place back
    for n in range(cap - 2):
        await add_post(w, author, T0 + timedelta(minutes=n))
    await passes(w, lambda s: limits.post(s, young(author)))
    await add_post(w, author, T0 + timedelta(hours=1))
    refused = await refusal(w, lambda s: limits.post(s, young(author)))
    assert (refused.code, refused.headers) == ("RATE_LIMITED", {"Retry-After": str(23 * 3600)})
    assert refused.details == {"limit_class": "write", "retry_after_seconds": 23 * 3600}
    await passes(w, lambda s: limits.post(s, settled(author)))  # comm.post.max_per_day.default
    # 22.5 gives members aged 16–17 the rules of a new adult account, whatever its age.
    assert (await refusal(w, lambda s: limits.post(s, settled(author, "16_17")))).headers


@pytest.mark.anyio
async def test_comments_wait_until_enough_leave_the_hour(w: SimpleNamespace) -> None:
    author, config = await w.member(), w.app.state.config
    limits, cap = Limits(config, w.clock), config.value("comm.comment.max_per_hour.new_account")
    post = await add_post(w, author, T0)
    w.clock.advance(timedelta(minutes=30))
    await add_comment(w, post, author, T0 - timedelta(minutes=31))  # left the hour already
    for n in range(cap - 1):
        await add_comment(w, post, author, T0 + timedelta(seconds=n), "deleted")
    await passes(w, lambda s: limits.comment(s, young(author)))
    for n in (cap - 1, cap):  # a lowered limit can leave more than it in the hour
        await add_comment(w, post, author, T0 + timedelta(seconds=n))
    refused = await refusal(w, lambda s: limits.comment(s, young(author)))
    # Two must leave: the second oldest leaves the hour at T0 + 1 s + 60 min.
    assert refused.headers == {"Retry-After": str(30 * 60 + 1)}
    await passes(w, lambda s: limits.comment(s, settled(author)))
