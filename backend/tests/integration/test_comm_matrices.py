"""The matrix test cases of spec 12 §12.11 that slice 04 owns (TC-COMM-003, 008, 011, 012, 013, 026,
028, 030; AC-COMM-01, 02, 04, 25, 26, 27, 32, 35, 37; DEC-065). Search, images and uploads join
these matrices with slices 15 and 06."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest
from fakeredis import FakeAsyncRedis, FakeServer

from app.modules.profile.nickname import display_form, normal_form

from .community import TEXT, events, fresh_key, publish_terms, send_post, writer
from .content import add_comment, add_post
from .people import T0, world

BANDS = ("under_13", "13_15", "16_17", "18_plus")


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        await publish_terms(env)
        yield env


@pytest.fixture
async def limited(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database, redis=FakeAsyncRedis(server=FakeServer())):
        await publish_terms(env)
        yield env


async def get(w: SimpleNamespace, viewer: UUID, url: str, **params: Any) -> Any:
    return await w.client.get(url, params=params, headers=await w.bearer(viewer))


def ids(answer: Any) -> list[str]:
    return [row["id"] for row in answer.json()["data"]]


def code(answer: Any) -> str:
    return str(answer.json()["error"]["code"])


async def rename(w: SimpleNamespace, member: UUID, nickname: str) -> None:
    """A nickname stored as the profile service stores it (DEC-061 normal form)."""
    await w.sql(
        "UPDATE user_profiles SET nickname = :n, nickname_normalized = :k WHERE user_id = :i",
        n=nickname,
        k=normal_form(display_form(nickname)),
        i=member,
    )


@pytest.mark.anyio
async def test_tc_comm_003_ten_copies_at_once_make_one_post_counted_once(
    w: SimpleNamespace,
) -> None:
    author = await writer(w)
    headers = await w.bearer(author) | fresh_key()
    copies = await asyncio.gather(
        *(w.client.post("/posts", json={"body": TEXT}, headers=headers) for _ in range(10))
    )
    assert {c.status_code for c in copies} == {201} and len({c.json()["id"] for c in copies}) == 1
    assert (await w.sql("SELECT count(*) FROM posts")).scalar_one() == 1
    assert len(await events(w, "post.published")) == 1
    cap = int(w.app.state.config.value("comm.post.max_per_day.new_account"))
    for n in range(cap - 1):  # the daily limit counted the ten copies once (R4)
        assert (await send_post(w, author, f"Bài {n}")).status_code == 201
    assert code(await send_post(w, author, "Bài thừa")) == "RATE_LIMITED"


@pytest.mark.anyio
async def test_tc_comm_008_three_pages_skip_nothing_and_repeat_nothing(w: SimpleNamespace) -> None:
    author, reader, other = await writer(w), await writer(w), await writer(w)
    older = [str(await add_post(w, author, T0 - timedelta(minutes=n))) for n in range(45)]
    first = await get(w, reader, "/feed")
    for n in range(5):  # published after the first page was read
        await add_post(w, author, T0 + timedelta(minutes=n + 1))
    await w.sql("UPDATE posts SET status = 'hidden' WHERE id = :i", i=older[25])
    second = await get(w, reader, "/feed", cursor=first.json()["next_cursor"])
    third = await get(w, reader, "/feed", cursor=second.json()["next_cursor"])
    seen = ids(first) + ids(second) + ids(third)
    assert seen == older[:25] + older[26:] and not third.json()["has_more"]
    cursor = first.json()["next_cursor"]
    assert code(await get(w, other, "/feed", cursor=cursor)) == "CURSOR_INVALID"
    assert (
        code(await get(w, reader, "/feed", cursor=cursor, filter="following")) == "CURSOR_INVALID"
    )
    w.clock.advance(timedelta(hours=int(w.app.state.config.value("api.cursor.ttl_hours")) + 1))
    assert code(await get(w, reader, "/feed", cursor=cursor)) == "CURSOR_INVALID"


@pytest.mark.anyio
async def test_tc_comm_011_twenty_likes_at_once_count_twenty(w: SimpleNamespace) -> None:
    author = await writer(w)
    post = (await send_post(w, author)).json()["id"]
    fans = [await writer(w) for _ in range(20)]
    url = f"/targets/post/{post}/reaction"
    tokens = [await w.bearer(fan) for fan in fans]
    liked = await asyncio.gather(*(w.client.put(url, json={}, headers=t) for t in tokens))
    assert {r.status_code for r in liked} == {200}
    count = "SELECT reaction_count FROM posts WHERE id = :i"
    assert (await w.sql(count, i=post)).scalar_one() == 20
    taken = await asyncio.gather(*(w.client.delete(url, headers=t) for t in tokens))
    assert {r.status_code for r in taken} == {200}
    assert (await w.sql(count, i=post)).scalar_one() == 0


@pytest.mark.anyio
async def test_tc_comm_012_a_block_hides_both_ways_on_every_surface(w: SimpleNamespace) -> None:
    a, b, c = await writer(w), await writer(w), await writer(w)
    for member, name in ((a, "quya"), (b, "quyb")):
        await rename(w, member, name)
    post_a, post_b = (await send_post(w, a)).json()["id"], (await send_post(w, b)).json()["id"]
    post_c = (await send_post(w, c)).json()["id"]
    for author, other in ((b, a), (a, b)):
        body = {"body": "Ý kiến"}
        url = f"/posts/{post_c}/comments"
        await w.client.post(url, json=body, headers=await w.bearer(author) | fresh_key())
        await w.client.put(
            f"/targets/post/{post_c}/reaction", json={}, headers=await w.bearer(other)
        )
    await w.block(a, b)
    for viewer, hidden, hidden_post in ((a, b, post_b), (b, a, post_a)):
        assert hidden_post not in ids(await get(w, viewer, "/feed"))
        assert (await get(w, viewer, f"/posts/{hidden_post}")).status_code == 404
        thread = (await get(w, viewer, f"/posts/{post_c}/comments")).json()["data"]
        assert [row["author"]["id"] for row in thread] == [str(viewer)]
        assert ids(await get(w, viewer, f"/targets/post/{post_c}/reactions")) == [str(viewer)]
        found = await get(w, viewer, "/users/mention-candidates", q="quy")
        assert str(hidden) not in ids(found)
    counts = await get(w, c, f"/posts/{post_c}")
    assert (counts.json()["comment_count"], counts.json()["reaction_count"]) == (2, 2)  # R9


@pytest.mark.anyio
async def test_tc_comm_013_the_write_class_allows_ten_writes_a_minute(
    limited: SimpleNamespace,
) -> None:
    w = limited
    author = await writer(w)
    settled = "UPDATE users SET created_at = :t WHERE id = :i"
    await w.sql(settled, t=T0 - timedelta(days=30), i=author)  # 50 posts a day, not 10
    per_minute = int(w.app.state.config.value("ratelimit.ugc_write.per_minute"))
    for n in range(per_minute):
        assert (await send_post(w, author, f"Bài {n}")).status_code == 201
    refused = await send_post(w, author, "Bài thừa")
    assert (refused.status_code, refused.json()["error"]["details"]["limit_class"]) == (
        429,
        "write",
    )
    assert "Retry-After" in refused.headers


WRITES = {
    # band: (post, post with images, comment, edit, delete, like, mention candidates)
    "under_13": (403, (403, "MINR_AGE_RESTRICTED"), 403, 403, 204, 200, 403),
    "13_15": (201, (403, "MINR_AGE_RESTRICTED"), 201, 200, 204, 200, 200),
    "16_17": (201, (403, "FEATURE_DISABLED"), 201, 200, 204, 200, 200),
    "18_plus": (201, (403, "FEATURE_DISABLED"), 201, 200, 204, 200, 200),
}


@pytest.mark.anyio
@pytest.mark.parametrize("band", BANDS)
async def test_tc_comm_026_what_each_age_band_may_write(w: SimpleNamespace, band: str) -> None:
    member, poster = await writer(w, band), await writer(w)
    target = (await send_post(w, poster)).json()["id"]
    own = str(await add_post(w, member, T0))  # one of their own, to edit and delete
    expected = WRITES[band]
    auth = await w.bearer(member)
    answers = [
        await send_post(w, member),
        await send_post(w, member, media_ids=[str(uuid4())]),
        await w.client.post(
            f"/posts/{target}/comments", json={"body": "Hay"}, headers=auth | fresh_key()
        ),
        await w.client.patch(
            f"/posts/{own}", json={"body": "Sửa"}, headers=auth | {"If-Match": '"v1"'}
        ),
        await w.client.delete(f"/posts/{own}", headers=auth),
        await w.client.put(f"/targets/post/{target}/reaction", json={}, headers=auth),
        await w.client.get("/users/mention-candidates", params={"q": "fan"}, headers=auth),
    ]
    statuses = [a.status_code for a in answers]
    assert statuses == [e if isinstance(e, int) else e[0] for e in expected], band
    assert code(answers[1]) == expected[1][1]  # the age check comes before the closed gate
    if band == "13_15":  # R40: everything a member aged 13–15 writes waits for a moderator
        assert answers[0].json()["status"] == answers[2].json()["status"] == "pending_moderation"


@pytest.mark.anyio
@pytest.mark.parametrize("band", BANDS)
async def test_tc_comm_028_adults_only_content_for_each_age_band(
    w: SimpleNamespace, band: str
) -> None:
    author, replier, viewer = await writer(w), await writer(w), await writer(w, band)
    labelled = await add_post(w, author, T0 - timedelta(minutes=1))
    plain = await add_post(w, author, T0 - timedelta(minutes=2))
    await w.sql("UPDATE posts SET audience_restriction = 'adults_only' WHERE id = :i", i=labelled)
    hidden_comment = await add_comment(w, plain, author, T0)
    await w.sql(
        "UPDATE comments SET audience_restriction = 'adults_only' WHERE id = :i", i=hidden_comment
    )
    await w.sql(
        "INSERT INTO comments (id, post_id, author_id, parent_comment_id, body, status, created_at)"
        " VALUES (:i, :p, :a, :c, 'Trả lời', 'published', :t)",
        i=uuid4(),
        p=plain,
        a=replier,
        c=hidden_comment,
        t=T0 + timedelta(seconds=1),
    )
    adult = band == "18_plus"
    home = await get(w, viewer, "/feed", limit=w.app.state.config.value("home.highlights.count"))
    for page in (
        await get(w, viewer, "/feed"),
        home,
        await get(w, viewer, f"/users/{author}/posts"),
    ):
        assert (str(labelled) in ids(page)) is adult, band
        assert all("audience_restriction" in post for post in page.json()["data"])
    assert ((await get(w, viewer, f"/posts/{labelled}")).status_code == 200) is adult
    (top,) = (await get(w, viewer, f"/posts/{plain}/comments")).json()["data"]
    assert top["kind"] == ("comment" if adult else "hidden_for_minor")
    replies = (await get(w, viewer, f"/comments/{hidden_comment}/replies")).json()
    assert (replies["parent"]["kind"], len(replies["data"])) == (top["kind"], 1)
    if band == "16_17":  # an author under 18 still sees their own adults-only post
        own = await add_post(w, viewer, T0)
        await w.sql("UPDATE posts SET audience_restriction = 'adults_only' WHERE id = :i", i=own)
        assert (await get(w, viewer, f"/posts/{own}")).status_code == 200


MENTIONABLE = {
    # writer band: the bands of members their mention reaches (R43, R44)
    "13_15": {"13_15", "16_17", "18_plus"},
    "16_17": {"13_15", "16_17", "18_plus"},
    "18_plus": {"16_17", "18_plus"},
}


@pytest.mark.anyio
@pytest.mark.parametrize("band", ("13_15", "16_17", "18_plus"))
async def test_tc_comm_030_who_a_writer_may_mention(w: SimpleNamespace, band: str) -> None:
    author = await writer(w, band)
    members = {b: await writer(w, b) for b in BANDS}
    for b, member in members.items():
        await rename(w, member, f"m{b.replace('_', '')}")
    sent = await send_post(w, author, mention_user_ids=[str(m) for m in members.values()][:3])
    sent_last = await send_post(
        w, author, "Thêm một bài", mention_user_ids=[str(members["18_plus"])]
    )
    assert sent.status_code == sent_last.status_code == 201
    stored = set((await w.sql("SELECT mentioned_user_id FROM content_mentions")).scalars())
    reached = {b for b, m in members.items() if m in stored}
    assert reached == MENTIONABLE[band], band
    found = await get(w, author, "/users/mention-candidates", q="m")
    assert {b for b, m in members.items() if str(m) in ids(found)} == MENTIONABLE[band], band
