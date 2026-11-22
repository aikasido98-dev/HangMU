"""Checks before a member writes in the community (spec 12 R38, R39, R46, HM-COMM-123, HM-COMM-124,
HM-COMM-127; 22 §22.5; AC-COMM-32, AC-COMM-34, AC-COMM-39 at the service; DEC-065 item 3)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.core.errors import AppError
from app.modules.community.gates import Gates, Write, Writer

from .community import publish_terms, writer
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


async def check(w: SimpleNamespace, user: UUID, write: Write, *, images: bool = False) -> str:
    """``ok`` when the write may go on, else the error code."""
    gates = Gates(w.app.state.consents)
    try:
        async with w.db.transaction() as session:
            assert isinstance(await gates.writer(session, user, write, images=images), Writer)
    except AppError as exc:
        return str(exc.code)
    return "ok"


@pytest.mark.anyio
async def test_under_13_reads_and_likes_but_writes_no_text(w: SimpleNamespace) -> None:
    child = await writer(w, "under_13")
    assert await check(w, child, Write.TEXT) == "MINR_AGE_RESTRICTED"
    assert await check(w, child, Write.LIKE) == "ok"
    assert await check(w, child, Write.DELETE) == "ok"


@pytest.mark.anyio
async def test_age_review_lock_leaves_only_deleting_own_content(w: SimpleNamespace) -> None:
    member = await writer(w)
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=member)
    assert await check(w, member, Write.TEXT) == "MINR_AGE_RESTRICTED"
    assert await check(w, member, Write.LIKE) == "MINR_AGE_RESTRICTED"
    assert await check(w, member, Write.DELETE) == "ok"


@pytest.mark.anyio
async def test_images_are_refused_by_age_before_the_closed_gate(w: SimpleNamespace) -> None:
    teen, older, adult = await writer(w, "13_15"), await writer(w, "16_17"), await writer(w)
    assert await check(w, teen, Write.TEXT, images=True) == "MINR_AGE_RESTRICTED"
    # The flag is on in CI, but the CsamGate has no verified hash source before slice 06.
    assert w.app.state.config.enabled("feature.comm.media_image.enabled")
    assert await check(w, older, Write.TEXT, images=True) == "FEATURE_DISABLED"
    assert await check(w, adult, Write.TEXT, images=True) == "FEATURE_DISABLED"


@pytest.mark.anyio
async def test_every_write_but_deleting_needs_the_current_terms(w: SimpleNamespace) -> None:
    member = await w.member()  # never accepted anything
    assert await check(w, member, Write.TEXT) == "CONSENT_REQUIRED"
    assert await check(w, member, Write.LIKE) == "CONSENT_REQUIRED"
    assert await check(w, member, Write.DELETE) == "ok"
