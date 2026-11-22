"""Mentions and mention candidates (spec 12 R3, R7, R43, R44; HM-COMM-107, HM-COMM-126; AC-COMM-26,
AC-COMM-37 at the service; DEC-065 item 11)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest

from app.core.errors import AppError
from app.modules.community.gates import Writer
from app.modules.community.mentions import Mentions, Place

from .content import add_post, passes, refusal, settled, young
from .people import T0, world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


def mentions_of(w: SimpleNamespace) -> Mentions:
    return Mentions(w.app.state.config, w.clock)


async def record(
    w: SimpleNamespace,
    writer: Writer,
    post_author: UUID,
    content: UUID,
    ids: list[UUID],
    *,
    adults_only: bool = False,
) -> list[UUID]:
    place = Place(post_author, adults_only)
    return list(
        await passes(
            w, lambda s: mentions_of(w).record(s, writer, place, ("comment", content), ids)
        )
    )


@pytest.mark.anyio
async def test_the_cap_counts_distinct_ids_sent_before_any_is_checked(w: SimpleNamespace) -> None:
    author, mentions = await w.member(), mentions_of(w)
    cap = w.app.state.config.value("comm.mention.max_per_item.new_account")
    strangers = [uuid7() for _ in range(cap)]  # nobody has these ids: they count all the same
    mentions.check_count(young(author), strangers + strangers)
    with pytest.raises(AppError) as failed:
        mentions.check_count(young(author), [*strangers, uuid7()])
    assert failed.value.details == {"fields": [{"field": "mention_user_ids", "code": "TOO_MANY"}]}
    mentions.check_count(settled(author), [*strangers, uuid7()])
    with pytest.raises(AppError):  # 22.5: aged 16–17 keeps the cap of a new account
        mentions.check_count(settled(author, "16_17"), [*strangers, uuid7()])


@pytest.mark.anyio
async def test_ac_comm_26_37_invalid_mentions_stay_plain_text(w: SimpleNamespace) -> None:
    adult, poster, friend, other, restricted = [await w.member() for _ in range(5)]
    teen, child, unknown = [await w.member(band) for band in ("13_15", "under_13", "unknown")]
    blocker, shy, locked, leaving, reviewed = [await w.member() for _ in range(5)]
    await w.block(blocker, adult)  # blocked the writer (AC-COMM-26)
    await w.block(poster, shy)  # in a block with the post's author
    await w.sql("UPDATE users SET status = 'restricted' WHERE id = :i", i=restricted)
    await w.sql("UPDATE users SET guardian_pending_lock = true WHERE id = :i", i=locked)
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    await w.sql(
        "UPDATE users SET deletion_scheduled_for = :t WHERE id = :i",
        i=leaving,
        t=T0 + timedelta(days=30),
    )
    ids = [friend, restricted, teen, child, unknown, blocker, shy, locked, leaving, reviewed, adult]
    content = uuid7()
    valid = await record(w, settled(adult), poster, content, ids)
    assert valid == sorted([friend, restricted])  # others see a restricted member as usual
    stored = await w.sql("SELECT mentioned_user_id FROM content_mentions ORDER BY 1")
    assert list(stored.scalars()) == valid
    # Mentioned again: nothing new to tell; only the new member is returned (R7).
    assert await record(w, settled(adult), poster, content, [friend, other]) == [other]


@pytest.mark.anyio
async def test_r43_r44_who_may_be_mentioned_depends_on_the_writer_and_the_content(
    w: SimpleNamespace,
) -> None:
    bands = ("18_plus", "18_plus", "16_17", "13_15", "unknown")
    poster, adult, older, teen, unknown = [await w.member(band) for band in bands]
    # A writer under 18 may mention a member aged 13–15; one of unknown age may not (22.5).
    assert await record(w, settled(older, "16_17"), poster, uuid7(), [teen]) == [teen]
    assert await record(w, settled(unknown, "unknown"), poster, uuid7(), [teen]) == []
    # Adults-only content: only adults may be mentioned (R42, DEC-065 item 11).
    labelled = await record(
        w, settled(adult), poster, uuid7(), [older, teen, poster], adults_only=True
    )
    assert labelled == [poster]


@pytest.mark.anyio
async def test_a_post_hidden_from_the_writer_answers_like_an_unknown_one(
    w: SimpleNamespace,
) -> None:
    author, writer, blocker = await w.member(), await w.member(), await w.member()
    mine = await add_post(w, writer, T0, "pending_moderation")
    hidden = await add_post(w, author, T0, "pending_moderation")
    blocked = await add_post(w, blocker, T0)
    await w.block(blocker, writer)
    mentions = mentions_of(w)
    assert await passes(w, lambda s: mentions.place(s, writer, mine)) == Place(writer)
    for post in (hidden, blocked, uuid7()):
        refused = await refusal(w, lambda s, post=post: mentions.place(s, writer, post))
        assert refused.details == {"fields": [{"field": "post_id", "code": "INVALID"}]}


@pytest.mark.anyio
async def test_candidates_start_with_the_query_under_the_same_rules(w: SimpleNamespace) -> None:
    adult, mentions = await w.member(), mentions_of(w)
    names = {"quydo": await w.member(), "quy_hn": await w.member("16_17")}
    names["quyteen"] = await w.member("13_15")
    for name, user in names.items():
        await w.sql(
            "UPDATE user_profiles SET nickname = :n, nickname_normalized = :n WHERE user_id = :i",
            n=name,
            i=user,
        )

    async def found(query: str, writer: Writer, place: Place | None = None) -> list[str]:
        rows = await passes(w, lambda s: mentions.candidates(s, writer, place, query))
        return [row[1] for row in rows]

    assert await found("@Quy", settled(adult)) == ["quy_hn", "quydo"]  # no member aged 13–15
    assert await found("quy_", settled(adult)) == ["quy_hn"]  # "_" is not a wildcard
    older = settled(await w.member("16_17"), "16_17")
    assert await found("quy", older) == ["quy_hn", "quydo", "quyteen"]
    # On an adults-only post, only adults may see it, so only they are offered (HM-COMM-107).
    assert await found("quy", settled(adult), Place(adult, adults_only=True)) == ["quydo"]
    assert await found("@", settled(adult)) == []
