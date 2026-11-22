"""The rows of the pre-moderation hook that slice 04 applies (spec 18 §18.3.4 rows 2, 3 and 9;
HM-MODR-528; DEC-065 item 2)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.modules.moderation.premod import Decision, RulePolicy, Submission, Verdict

from .people import world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


async def judge(
    w: SimpleNamespace, author: UUID, surface: str = "post", *, link: bool = False, images: int = 0
) -> Verdict:
    policy = RulePolicy(w.app.state.config, w.clock)
    async with w.db.transaction() as session:
        return await policy.evaluate(
            session, Submission(surface, author, "Bàn thắng đẹp", link, images)
        )


@pytest.mark.anyio
async def test_row_2_holds_every_post_and_comment_of_a_member_aged_13_to_15(
    w: SimpleNamespace,
) -> None:
    child = await w.member("13_15")
    for surface in ("post", "comment"):
        verdict = await judge(w, child, surface)
        assert (verdict.decision, verdict.reason_code) == (Decision.HOLD, "minor_premod")
    assert (await judge(w, child, "profile")).decision is Decision.ALLOW


@pytest.mark.anyio
async def test_row_3_holds_links_and_images_of_young_accounts_on_posts_only(
    w: SimpleNamespace,
) -> None:
    adult = await w.member()  # created now: younger than modr.premod.new_account_hours
    held = await judge(w, adult, link=True)
    assert (held.decision, held.reason_code) == (Decision.HOLD, "new_account_media_link")
    assert (await judge(w, adult, images=1)).decision is Decision.HOLD
    assert (await judge(w, adult, "comment", link=True)).decision is Decision.ALLOW
    assert (await judge(w, adult)).decision is Decision.ALLOW
    w.clock.advance(timedelta(hours=w.app.state.config.value("modr.premod.new_account_hours")))
    verdict = await judge(w, adult, link=True)
    assert verdict == Verdict(Decision.ALLOW)
    assert (verdict.audience_restriction, verdict.masked) == ("all", None)


@pytest.mark.anyio
async def test_row_3_treats_members_aged_16_17_as_new_accounts(w: SimpleNamespace) -> None:
    older = await w.member("16_17")  # 22.5: "quy tắc như người lớn mới" (DEC-065 item 4)
    w.clock.advance(timedelta(days=365))
    assert (await judge(w, older, link=True)).reason_code == "new_account_media_link"
    assert (await judge(w, older)).decision is Decision.ALLOW
