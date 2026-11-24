"""PATCH and DELETE /posts/{id} (spec 12 R5, R6, R7, R12, R40, R41; HM-COMM-103, 120; AC-COMM-11,
12, 15, 29, 33, 36, 39; DEC-065 items 3, 7, 8, 12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID

import pytest

from app.modules.moderation.premod import Decision

from .community import TEXT, events, publish_terms, send_post, writer
from .hooks import Hook, use_hook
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


async def patch(
    w: SimpleNamespace, user: UUID, post: str, body: str, version: int | None = 1, **extra: Any
) -> Any:
    headers = await w.bearer(user)
    if version is not None:
        headers["If-Match"] = f'"v{version}"'
    return await w.client.patch(f"/posts/{post}", json={"body": body, **extra}, headers=headers)


async def stored(w: SimpleNamespace, post: str) -> Any:
    return (
        await w.sql(
            "SELECT body, status, version, audience_restriction FROM posts WHERE id = :i", i=post
        )
    ).one()


def error(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


@pytest.mark.anyio
async def test_ac_comm_11_the_author_edits_until_the_window_closes(w: SimpleNamespace) -> None:
    author = await writer(w)
    post = (await send_post(w, author)).json()["id"]
    w.clock.advance(timedelta(minutes=59))
    first = await patch(w, author, post, "Bản sửa một")
    assert (first.status_code, first.headers["ETag"]) == (200, '"v2"')
    assert first.json()["edited_at"] == "2026-11-20T18:59:00Z" and first.json()["version"] == 2
    w.clock.advance(timedelta(minutes=1))  # the last minute of the window still counts
    assert (await patch(w, author, post, "Bản sửa hai", 2)).status_code == 200
    w.clock.advance(timedelta(minutes=1))
    assert error(await patch(w, author, post, "Quá hạn", 3)) == (409, "COMM_EDIT_WINDOW_CLOSED")
    assert tuple(await stored(w, post)) == ("Bản sửa hai", "published", 3, "all")
    revisions = await w.sql(
        "SELECT version, body, edited_at FROM content_revisions WHERE content_id = :i"
        " ORDER BY version",
        i=post,
    )
    assert [tuple(r) for r in revisions] == [
        (1, TEXT, T0),  # the old text and when it was written
        (2, "Bản sửa một", T0 + timedelta(minutes=59)),
    ]
    updated = await events(w, "post.updated")
    assert [key for _, key in updated] == [f"post.updated:{post}:2", f"post.updated:{post}:3"]
    assert updated[0][0] == {"post_id": post, "version": 2, "added_mention_ids": []}


@pytest.mark.anyio
async def test_ac_comm_12_someone_else_gets_404_and_nothing_changes(w: SimpleNamespace) -> None:
    author, other = await writer(w), await writer(w)
    post = (await send_post(w, author)).json()["id"]
    assert error(await patch(w, other, post, "Sửa trộm")) == (404, "NOT_FOUND")
    assert error(await patch(w, other, post, "Sửa trộm", None)) == (404, "NOT_FOUND")  # not 428
    removed = await w.client.delete(f"/posts/{post}", headers=await w.bearer(other))
    assert error(removed) == (404, "NOT_FOUND")
    assert tuple(await stored(w, post)) == (TEXT, "published", 1, "all")


@pytest.mark.anyio
async def test_the_author_gets_428_then_412_then_the_window_then_the_state(
    w: SimpleNamespace,
) -> None:
    author = await writer(w)
    post = (await send_post(w, author)).json()["id"]
    assert error(await patch(w, author, post, "x", None)) == (428, "PRECONDITION_REQUIRED")
    stale = await patch(w, author, post, "x", 7)
    assert error(stale) == (412, "PRECONDITION_FAILED")
    assert stale.json()["error"]["details"] == {"current_version": 1}
    garbled = await w.client.patch(
        f"/posts/{post}", json={"body": "x"}, headers=await w.bearer(author) | {"If-Match": "v1"}
    )
    assert error(garbled) == (412, "PRECONDITION_FAILED")
    await w.sql("UPDATE posts SET status = 'hidden' WHERE id = :i", i=post)  # a moderator hid it
    assert error(await patch(w, author, post, "x")) == (409, "STATE_TRANSITION_INVALID")
    w.clock.advance(timedelta(minutes=61))
    assert error(await patch(w, author, post, "x", 7)) == (412, "PRECONDITION_FAILED")
    assert error(await patch(w, author, post, "x")) == (409, "COMM_EDIT_WINDOW_CLOSED")


@pytest.mark.anyio
async def test_ac_comm_15_a_held_edit_takes_the_post_back_to_moderation(
    w: SimpleNamespace,
) -> None:
    author, reader = await writer(w), await writer(w)
    post = (await send_post(w, author)).json()["id"]
    use_hook(w, Hook(Decision.HOLD, "threat"))
    edited = await patch(w, author, post, "Bản sửa bị giữ")
    assert edited.json()["status"] == "pending_moderation"
    assert (await w.client.get(f"/posts/{post}", headers=await w.bearer(reader))).status_code == 404
    ((change, key),) = await events(w, "content.status_changed")
    assert (change["from"], change["to"], change["version"]) == (
        "published",
        "pending_moderation",
        2,
    )
    assert key == f"content.status_changed:post:{post}:pending_moderation:2"


@pytest.mark.anyio
async def test_an_edit_never_publishes_a_post_waiting_for_a_moderator(w: SimpleNamespace) -> None:
    author = await writer(w)
    use_hook(w, Hook(Decision.HOLD, "threat"))
    post = (await send_post(w, author)).json()["id"]
    use_hook(w, Hook(Decision.ALLOW))
    assert (await patch(w, author, post, "Đã sửa cho ổn")).json()["status"] == "pending_moderation"
    assert await events(w, "post.published") == []


@pytest.mark.anyio
async def test_ac_comm_33_an_edit_by_a_member_aged_13_to_15_waits_again(
    w: SimpleNamespace,
) -> None:
    teen = await writer(w, "13_15")
    post = (await send_post(w, teen)).json()["id"]
    await w.sql(
        "UPDATE posts SET status = 'published', published_at = :t WHERE id = :i", i=post, t=T0
    )  # a moderator approved it
    use_hook(w, Hook(Decision.ALLOW))
    assert (await patch(w, teen, post, "Sửa lại")).json()["status"] == "pending_moderation"


@pytest.mark.anyio
async def test_ac_comm_36_the_adults_only_label_never_falls(w: SimpleNamespace) -> None:
    author = await writer(w)
    labelled, plain = [(await send_post(w, author)).json()["id"] for _ in range(2)]
    await w.sql("UPDATE posts SET audience_restriction = 'adults_only' WHERE id = :i", i=labelled)
    assert (await patch(w, author, labelled, "Sửa")).json()["audience_restriction"] == "adults_only"
    use_hook(w, Hook(audience="adults_only"))
    assert (await patch(w, author, plain, "Sửa")).json()["audience_restriction"] == "adults_only"


@pytest.mark.anyio
async def test_a_rejected_edit_keeps_the_old_text(w: SimpleNamespace) -> None:
    author = await writer(w)
    post = (await send_post(w, author)).json()["id"]
    use_hook(w, Hook(Decision.REJECT, "scam"))
    assert error(await patch(w, author, post, "Link cá cược")) == (422, "COMM_CONTENT_BLOCKED")
    assert tuple(await stored(w, post)) == (TEXT, "published", 1, "all")
    assert (await w.sql("SELECT count(*) FROM content_revisions")).scalar_one() == 0


@pytest.mark.anyio
async def test_r7_an_edit_reports_only_the_members_mentioned_for_the_first_time(
    w: SimpleNamespace,
) -> None:
    author, friend, newcomer = await writer(w), await w.member(), await w.member()
    created = await send_post(w, author, mention_user_ids=[str(friend)])
    post = created.json()["id"]
    edited = await patch(w, author, post, "Thêm bạn", mention_user_ids=[str(friend), str(newcomer)])
    assert edited.status_code == 200
    ((payload, _),) = await events(w, "post.updated")
    assert payload["added_mention_ids"] == [str(newcomer)]


@pytest.mark.anyio
async def test_ac_comm_29_a_deleted_post_is_gone_for_everyone(w: SimpleNamespace) -> None:
    author, reader = await writer(w), await writer(w)
    post = (await send_post(w, author)).json()["id"]
    for _ in range(2):
        gone = await w.client.delete(f"/posts/{post}", headers=await w.bearer(author))
        assert gone.status_code == 204
    for viewer in (author, reader):
        seen = await w.client.get(f"/posts/{post}", headers=await w.bearer(viewer))
        assert error(seen) == (404, "NOT_FOUND")
    assert error(await patch(w, author, post, "x", 2)) == (404, "NOT_FOUND")
    assert tuple(await stored(w, post)) == (TEXT, "deleted", 2, "all")
    ((change, key),) = await events(w, "content.status_changed")
    assert (change["from"], change["to"], key) == (
        "published",
        "deleted",
        f"content.status_changed:post:{post}:deleted:2",
    )


@pytest.mark.anyio
async def test_ac_comm_39_a_locked_account_still_deletes_its_posts(w: SimpleNamespace) -> None:
    author = await writer(w)
    post = (await send_post(w, author)).json()["id"]
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=author)
    assert error(await patch(w, author, post, "Sửa")) == (403, "MINR_AGE_RESTRICTED")
    gone = await w.client.delete(f"/posts/{post}", headers=await w.bearer(author))
    assert gone.status_code == 204


@pytest.mark.anyio
async def test_others_never_see_an_edit_made_while_the_post_waited(w: SimpleNamespace) -> None:
    use_hook(w, Hook(Decision.HOLD, "threat"))
    author, reader = await writer(w), await writer(w)
    post = (await send_post(w, author)).json()["id"]
    w.clock.advance(timedelta(minutes=20))
    assert (await patch(w, author, post, "Sửa lỗi chính tả")).status_code == 200
    w.clock.advance(timedelta(hours=4))
    await w.sql(  # a moderator approves it (R18: published_at is the time of approval)
        "UPDATE posts SET status = 'published', published_at = :t WHERE id = :i",
        t=T0 + timedelta(hours=4, minutes=20),
        i=post,
    )
    seen = await w.client.get(f"/posts/{post}", headers=await w.bearer(reader))
    assert seen.json()["edited_at"] is None  # DEC-065 item 16
    own = await w.client.get(f"/posts/{post}", headers=await w.bearer(author))
    assert own.json()["edited_at"] == "2026-11-20T18:20:00Z"


@pytest.mark.anyio
async def test_removed_and_rejected_posts_stay_for_evidence_and_appeal(w: SimpleNamespace) -> None:
    author = await writer(w)
    for status in ("removed", "rejected"):
        post = (await send_post(w, author, f"Bài {status}")).json()["id"]
        await w.sql("UPDATE posts SET status = :s WHERE id = :i", s=status, i=post)
        kept = await w.client.delete(f"/posts/{post}", headers=await w.bearer(author))
        assert error(kept) == (409, "STATE_TRANSITION_INVALID"), status
        assert tuple(await stored(w, post))[1] == status
