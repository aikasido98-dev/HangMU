"""Reading comment threads at the service (spec 12 R16, R42; HM-COMM-105, 106, 112; AC-COMM-03,
AC-COMM-35; TC-COMM-009; DEC-065 item 6). Comments are written straight to PostgreSQL here."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest

from app.core.errors import AppError

from .community import publish_terms, writer
from .content import add_comment, add_post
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


async def thread(w: SimpleNamespace, viewer: UUID, post: UUID, **page: Any) -> list[Any]:
    found = await w.app.state.threads.top_level(viewer, post, page.get("cursor"), page.get("limit"))
    return [(row["id"], row["kind"], row.get("tombstone")) for row in found.data]


async def refused(call: Any) -> str:
    with pytest.raises(AppError) as failed:
        await call
    return str(failed.value.code)


@pytest.mark.anyio
async def test_tc_comm_009_a_tombstone_stays_only_while_a_reply_shows(w: SimpleNamespace) -> None:
    poster, first, second, fan = [await writer(w) for _ in range(4)]
    post = await add_post(w, poster, T0)
    kept = await add_comment(w, post, first, T0, "deleted")
    await add_comment(w, post, second, T0 + timedelta(seconds=1), parent=kept)
    await add_comment(w, post, first, T0 + timedelta(seconds=2), "deleted")  # no reply: gone
    assert await thread(w, fan, post) == [(kept, "tombstone", "deleted")]
    for status, kind in (
        ("removed", "removed"),
        ("hidden", "removed"),
        ("rejected", "deleted"),  # 12.4: a rejection reads like a deletion
        ("pending_moderation", "unavailable"),
    ):
        await w.sql("UPDATE comments SET status = :s WHERE id = :i", s=status, i=kept)
        assert await thread(w, fan, post) == [(kept, "tombstone", kind)], status
    await w.sql("UPDATE comments SET status = 'published' WHERE id = :i", i=kept)
    await w.sql("UPDATE users SET status = 'deleted' WHERE id = :i", i=first)
    assert await thread(w, fan, post) == [(kept, "tombstone", "deleted")]  # 20.3.4
    await w.block(fan, second)  # its only reply no longer shows: the tombstone goes too
    assert await thread(w, fan, post) == []


@pytest.mark.anyio
async def test_ac_comm_35_an_adults_only_comment_is_a_placeholder_for_non_adults(
    w: SimpleNamespace,
) -> None:
    poster, adult, reviewed = await writer(w), await writer(w), await writer(w)
    post = await add_post(w, poster, T0)
    labelled = await add_comment(w, post, adult, T0)
    await w.sql(
        "UPDATE comments SET audience_restriction = 'adults_only' WHERE id = :i", i=labelled
    )
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    for viewer in (await writer(w, "16_17"), await writer(w, "unknown"), reviewed):
        assert await thread(w, viewer, post) == [(labelled, "hidden_for_minor", None)]
    assert await thread(w, poster, post) == [(labelled, "comment", None)]
    (row,) = (await w.app.state.threads.top_level(await writer(w, "16_17"), post, None, None)).data
    assert set(row) == {"id", "post_id", "parent_comment_id", "kind", "reply_count", "created_at"}


@pytest.mark.anyio
async def test_replies_answer_404_unless_their_comment_appears(w: SimpleNamespace) -> None:
    poster, fan, other = await writer(w), await writer(w), await writer(w)
    post = await add_post(w, poster, T0)
    shown = await add_comment(w, post, poster, T0)
    mine = await add_comment(
        w, post, fan, T0 + timedelta(seconds=1), "pending_moderation", parent=shown
    )
    gone = await add_comment(w, post, poster, T0 + timedelta(seconds=2), "deleted")
    page = await w.app.state.threads.replies(fan, shown, None, None)
    assert [r["id"] for r in page["data"]] == [mine] and page["parent"]["kind"] == "comment"
    assert (await w.app.state.threads.replies(other, shown, None, None))["data"] == []
    for comment in (gone, mine, uuid4()):  # a tombstone without replies, a reply, nothing
        assert await refused(w.app.state.threads.replies(fan, comment, None, None)) == "NOT_FOUND"
    await w.sql("UPDATE posts SET status = 'deleted' WHERE id = :i", i=post)
    assert await refused(w.app.state.threads.replies(fan, shown, None, None)) == "NOT_FOUND"
    assert await refused(w.app.state.threads.top_level(fan, post, None, None)) == "NOT_FOUND"


@pytest.mark.anyio
async def test_threads_page_oldest_first_by_cursor(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    post = await add_post(w, poster, T0)
    comments = [await add_comment(w, post, poster, T0 + timedelta(seconds=n)) for n in range(5)]
    first = await w.app.state.threads.top_level(fan, post, None, 2)
    second = await w.app.state.threads.top_level(fan, post, first.next_cursor, 2)
    third = await w.app.state.threads.top_level(fan, post, second.next_cursor, 2)
    seen = [row["id"] for page in (first, second, third) for row in page.data]
    assert seen == comments and third.next_cursor is None
