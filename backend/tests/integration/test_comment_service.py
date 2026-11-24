"""Creating comments at the service (spec 12 R2, R3, R9, R40; HM-COMM-106, 114; AC-COMM-23, 24, 37;
TC-COMM-010; DEC-065 items 3, 7 and 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator, Sequence
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest

from app.modules.community.comments import CommentDraft

from .community import events, publish_terms, writer
from .content import add_comment, add_post, passes, refusal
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


def draft(body: str = "Đồng ý", parent: UUID | None = None, mentions: Sequence[UUID] = ()) -> Any:
    return CommentDraft(body, parent, tuple(mentions))


async def say(w: SimpleNamespace, author: UUID, post: UUID, **sent: Any) -> Any:
    return await passes(w, lambda s: w.app.state.comments.create(s, author, post, draft(**sent)))


async def refused(w: SimpleNamespace, author: UUID, post: UUID, **sent: Any) -> str:
    def call(session: Any) -> Any:
        return w.app.state.comments.create(session, author, post, draft(**sent))

    return str((await refusal(w, call)).code)


async def counts(w: SimpleNamespace, post: UUID, top: UUID) -> tuple[int, int]:
    found = await w.sql(
        "SELECT p.comment_count, c.reply_count FROM posts p, comments c"
        " WHERE p.id = :p AND c.id = :c",
        p=post,
        c=top,
    )
    posts, replies = found.one()
    return posts, replies


@pytest.mark.anyio
async def test_ac_comm_23_a_reply_to_a_reply_joins_the_top_and_mentions_its_author(
    w: SimpleNamespace,
) -> None:
    poster, first, second, third = [await writer(w) for _ in range(4)]
    post = await add_post(w, poster, T0)
    top = (await say(w, first, post))["id"]
    reply = (await say(w, second, post, parent=top))["id"]
    answer = await say(w, third, post, parent=reply)
    assert answer["parent_comment_id"] == top  # never a third level
    mentioned = await w.sql(
        "SELECT mentioned_user_id FROM content_mentions WHERE content_id = :i", i=answer["id"]
    )
    assert list(mentioned.scalars()) == [second]
    assert await counts(w, post, top) == (3, 2)
    created = [payload for payload, _ in await events(w, "comment.created")]
    assert [p["parent_id"] for p in created] == [None, str(top), str(top)]


@pytest.mark.anyio
async def test_ac_comm_24_comments_close_on_locked_and_unpublished_posts(
    w: SimpleNamespace,
) -> None:
    poster, fan = await writer(w), await writer(w)
    locked, waiting = (
        await add_post(w, poster, T0),
        await add_post(w, poster, T0, "pending_moderation"),
    )
    await w.sql("UPDATE posts SET comments_locked = true WHERE id = :i", i=locked)
    assert await refused(w, fan, locked) == "COMM_COMMENTS_CLOSED"
    assert await refused(w, poster, waiting) == "COMM_COMMENTS_CLOSED"
    assert await refused(w, fan, waiting) == "NOT_FOUND"  # nothing tells that it exists
    assert await refused(w, fan, uuid4()) == "NOT_FOUND"


@pytest.mark.anyio
async def test_a_reply_needs_its_parent_shown_in_full_to_the_writer(w: SimpleNamespace) -> None:
    poster, fan, blocker = await writer(w), await writer(w), await writer(w)
    post, other_post = await add_post(w, poster, T0), await add_post(w, poster, T0)
    theirs = await add_comment(w, post, blocker, T0)
    await w.block(blocker, fan)
    waiting = await add_comment(w, post, fan, T0, "pending_moderation")
    gone = await add_comment(w, post, poster, T0, "deleted")
    labelled = await add_comment(w, post, poster, T0)
    await w.sql(
        "UPDATE comments SET audience_restriction = 'adults_only' WHERE id = :i", i=labelled
    )
    elsewhere = await add_comment(w, other_post, poster, T0)
    for parent in (theirs, waiting, gone, elsewhere, uuid4()):
        assert await refused(w, fan, post, parent=parent) == "NOT_FOUND", parent
    older = await writer(w, "16_17")  # a placeholder for them: nothing to answer (DEC-065 item 6)
    assert await refused(w, older, post, parent=labelled) == "NOT_FOUND"


@pytest.mark.anyio
async def test_r40_comments_of_members_aged_13_to_15_wait_and_do_not_count(
    w: SimpleNamespace,
) -> None:
    poster, teen = await writer(w), await writer(w, "13_15")
    post = await add_post(w, poster, T0)
    top = await add_comment(w, post, poster, T0)
    waiting = await say(w, teen, post, parent=top)
    assert waiting["status"] == "pending_moderation" and await counts(w, post, top) == (0, 0)
    assert await events(w, "comment.created") == []
    ((change, _),) = await events(w, "content.status_changed")
    assert (change["content_type"], change["to"]) == ("comment", "pending_moderation")


@pytest.mark.anyio
async def test_ac_comm_37_an_adult_answer_never_notifies_a_member_under_16(
    w: SimpleNamespace,
) -> None:
    teen, adult, friend = await writer(w, "13_15"), await writer(w), await writer(w)
    post = await add_post(w, teen, T0)  # published by a moderator
    said = await add_comment(w, post, teen, T0)
    await say(w, adult, post, parent=said)
    adult_top = (await say(w, adult, post))["id"]
    await say(w, friend, post, parent=adult_top)
    flags = [
        (payload["notify_post_author"], payload["notify_parent_author"])
        for payload, _ in await events(w, "comment.created")
    ]
    assert flags == [(False, False), (False, False), (False, True)]
    assert (await w.sql("SELECT count(*) FROM content_mentions")).scalar_one() == 0


@pytest.mark.anyio
async def test_the_text_is_required_and_bounded(w: SimpleNamespace) -> None:
    poster = await writer(w)
    post = await add_post(w, poster, T0 - timedelta(minutes=1))
    longest = int(w.app.state.config.value("comm.comment.max_chars"))
    assert await refused(w, poster, post, body=" " + chr(0x202E) + " ") == "VALIDATION_FAILED"
    assert await refused(w, poster, post, body="a" * (longest + 1)) == "VALIDATION_FAILED"
    assert (await say(w, poster, post, body="a" * longest))["status"] == "published"


@pytest.mark.anyio
async def test_a_reply_to_a_reply_tells_the_author_of_the_top_level_comment(
    w: SimpleNamespace,
) -> None:
    teen, adult, other = await writer(w, "13_15"), await writer(w), await writer(w)
    post = await add_post(w, adult, T0)
    teen_top = await add_comment(w, post, teen, T0)  # approved by a moderator
    middle = await add_comment(w, post, other, T0 + timedelta(seconds=1), parent=teen_top)
    await say(w, adult, post, parent=middle)  # 17 row 2 tells the top-level author: a minor
    adult_top = await add_comment(w, post, other, T0 + timedelta(seconds=2))
    teen_middle = await add_comment(w, post, teen, T0 + timedelta(seconds=3), parent=adult_top)
    await say(w, adult, post, parent=teen_middle)  # the adult top-level author is told
    own_top = await add_comment(w, post, adult, T0 + timedelta(seconds=4))
    their_reply = await add_comment(w, post, other, T0 + timedelta(seconds=5), parent=own_top)
    await say(w, adult, post, parent=their_reply)  # nobody is told of their own thread
    told = [p["notify_parent_author"] for p, _ in await events(w, "comment.created")]
    assert told == [False, True, False]
