"""The post service: create and read (spec 12 R1, R7, R10, R16, R40, R42; HM-COMM-108, 112, 115,
124, 125; AC-COMM-13, 14, 26, 33, 35 at the service; TC-COMM-007; DEC-065 items 2, 5, 11, 16)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.core.errors import AppError
from app.modules.community.posts import Draft
from app.modules.moderation.premod import Decision

from .community import TEXT, events, publish_terms, writer
from .content import passes, refusal
from .hooks import Hook, use_hook
from .people import T0, world

AUTHOR_ONLY = {"version", "created_at"}  # DEC-065 item 16


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        await publish_terms(env)
        yield env


async def create(w: SimpleNamespace, author: UUID, body: str = TEXT, **draft: Any) -> Any:
    return await passes(w, lambda s: w.app.state.posts.create(s, author, Draft(body, **draft)))


async def shown(w: SimpleNamespace, viewer: UUID, post: UUID) -> bool:
    try:
        await w.app.state.posts.read(viewer, post)
    except AppError as exc:
        assert exc.code == "NOT_FOUND"
        return False
    return True


async def count(w: SimpleNamespace, table: str) -> int:
    return int((await w.sql(f"SELECT count(*) FROM {table}")).scalar_one())


@pytest.mark.anyio
async def test_a_post_shows_its_author_and_nothing_of_their_age(w: SimpleNamespace) -> None:
    author, reader = await writer(w, "16_17"), await writer(w)
    post = await create(w, author)
    assert post["id"].version == 4  # a UUIDv7 would tell when it was sent
    assert set(post["author"]) == {"id", "nickname", "avatar_preset"}
    assert (post["author"]["id"], post["body"], post["status"]) == (author, TEXT, "published")
    assert (post["audience_restriction"], post["version"], post["liked"]) == ("all", 1, False)
    assert post["published_at"] == post["created_at"] == T0 and post["edited_at"] is None
    seen = await w.app.state.posts.read(reader, post["id"])
    assert seen == {key: value for key, value in post.items() if key not in AUTHOR_ONLY}
    ((payload, key),) = await events(w, "post.published")
    assert payload == {"post_id": str(post["id"]), "version": 1}
    assert key == f"post.published:{post['id']}:1"


@pytest.mark.anyio
async def test_ac_comm_13_a_held_post_shows_to_its_author_only(w: SimpleNamespace) -> None:
    use_hook(w, Hook(Decision.HOLD, "threat"))
    author, reader = await writer(w), await writer(w)
    post = await create(w, author)
    assert (post["status"], post["published_at"]) == ("pending_moderation", None)
    assert await shown(w, author, post["id"]) and not await shown(w, reader, post["id"])
    assert await events(w, "post.published") == []
    ((change, _),) = await events(w, "content.status_changed")
    assert (change["from"], change["to"], change["version"]) == (None, "pending_moderation", 1)


@pytest.mark.anyio
async def test_ac_comm_14_a_rejected_post_stores_nothing(w: SimpleNamespace) -> None:
    use_hook(w, Hook(Decision.REJECT, "scam"))
    author = await writer(w)
    refused = await refusal(w, lambda s: w.app.state.posts.create(s, author, Draft(TEXT)))
    assert (refused.code, refused.details) == ("COMM_CONTENT_BLOCKED", {"reason_code": "scam"})
    assert await count(w, "posts") == 0
    assert await events(w, "post.published") == await events(w, "content.status_changed") == []


@pytest.mark.anyio
async def test_tc_comm_007_readers_see_the_masked_text_and_the_original_stays(
    w: SimpleNamespace,
) -> None:
    hook = use_hook(w, Hook(Decision.MASK, "profanity"))
    post = await create(w, await writer(w), "  Một câu   có từ tục  ")
    assert (post["body"], post["status"]) == ("***", "published")
    assert hook.seen[0].text == "Một câu   có từ tục"  # normalised: trimmed, inner spaces kept
    row = await w.sql("SELECT body, body_masked FROM posts WHERE id = :i", i=post["id"])
    assert tuple(row.one()) == ("Một câu   có từ tục", "***")  # 18 §18.3.4 row 7


@pytest.mark.anyio
async def test_ac_comm_33_members_aged_13_to_15_always_wait(w: SimpleNamespace) -> None:
    use_hook(w, Hook(Decision.ALLOW))
    teen, adult = await writer(w, "13_15"), await writer(w)
    post = await create(w, teen)
    assert post["status"] == "pending_moderation"
    assert await shown(w, teen, post["id"]) and not await shown(w, adult, post["id"])


@pytest.mark.anyio
async def test_ac_comm_35_adults_only_posts_reach_adults_and_their_author(
    w: SimpleNamespace,
) -> None:
    use_hook(w, Hook(audience="adults_only"))
    adult, minor_author = await writer(w), await writer(w, "16_17")
    post = (await create(w, adult))["id"]
    reviewed = await writer(w)  # an adult under age review reads as the younger band suspected
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    for viewer, visible in (
        (await writer(w), True),
        (await writer(w, "16_17"), False),
        (await writer(w, "unknown"), False),
        (reviewed, False),
    ):
        assert await shown(w, viewer, post) is visible
    assert await shown(w, minor_author, (await create(w, minor_author))["id"])


@pytest.mark.anyio
async def test_r16_blocks_hidden_authors_and_deletion_hide_posts(w: SimpleNamespace) -> None:
    author, blocked, blocking, reader = [await writer(w) for _ in range(4)]
    post = (await create(w, author))["id"]
    await w.block(author, blocked)
    await w.block(blocking, author)
    assert not await shown(w, blocked, post) and not await shown(w, blocking, post)
    for change, visible in (
        ("status = 'suspended'", True),  # R16: posts of suspended authors stay
        ("status = 'active', guardian_pending_lock = true", False),
        ("guardian_pending_lock = false, deletion_scheduled_for = :t", False),
        ("deletion_scheduled_for = NULL, status = 'deleted'", False),
    ):
        await w.sql(f"UPDATE users SET {change} WHERE id = :i", i=author, t=T0 + timedelta(days=30))
        assert await shown(w, reader, post) is visible, change


@pytest.mark.anyio
async def test_the_text_is_required_and_bounded(w: SimpleNamespace) -> None:
    author = await writer(w)
    longest = int(w.app.state.config.value("comm.post.max_chars"))
    for body, code in (
        ("   ", "REQUIRED"),
        (chr(0x202E) + chr(0x200F), "REQUIRED"),
        ("a" * (longest + 1), "TOO_LONG"),
    ):
        refused = await refusal(
            w, lambda s, body=body: w.app.state.posts.create(s, author, Draft(body))
        )
        assert refused.details == {"fields": [{"field": "body", "code": code}]}
    assert (await create(w, author, "a" * longest))["status"] == "published"


@pytest.mark.anyio
async def test_ac_comm_26_mentions_are_capped_then_filtered_quietly(w: SimpleNamespace) -> None:
    author, friend, blocker = await writer(w), await w.member(), await w.member()
    await w.block(blocker, author)
    cap = int(w.app.state.config.value("comm.mention.max_per_item.new_account"))
    too_many = tuple([await w.member() for _ in range(cap + 1)])
    refused = await refusal(
        w, lambda s: w.app.state.posts.create(s, author, Draft(TEXT, mention_ids=too_many))
    )
    assert refused.details == {"fields": [{"field": "mention_user_ids", "code": "TOO_MANY"}]}
    await create(w, author, mention_ids=(blocker, friend))
    stored = await w.sql("SELECT mentioned_user_id FROM content_mentions")
    assert list(stored.scalars()) == [friend]
