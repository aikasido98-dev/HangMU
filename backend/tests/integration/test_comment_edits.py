"""Editing and deleting comments over HTTP (spec 12 R5, R6, R9, R12; HM-COMM-103, 105; AC-COMM-03;
TC-COMM-009; DEC-065 items 3, 6, 7 and 8)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any

import pytest

from app.modules.moderation.premod import Decision

from .commenting import comment, counts, error, thread
from .community import events, publish_terms, send_post, writer
from .hooks import Hook, use_hook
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


@pytest.mark.anyio
async def test_ac_comm_03_a_deleted_comment_leaves_a_tombstone_while_a_reply_shows(
    w: SimpleNamespace,
) -> None:
    poster, first, second, fan = [await writer(w) for _ in range(4)]
    post = (await send_post(w, poster)).json()["id"]
    kept = (await comment(w, first, post, "Sẽ bị xóa")).json()["id"]
    await comment(w, second, post, "Vẫn còn", parent=kept)
    lone = (await comment(w, first, post, "Không ai trả lời")).json()["id"]
    for target in (kept, lone):
        removed = await w.client.delete(f"/comments/{target}", headers=await w.bearer(first))
        assert removed.status_code == 204
    assert await thread(w, fan, post) == [
        {
            "id": kept,
            "post_id": post,
            "parent_comment_id": None,
            "kind": "tombstone",
            "tombstone": "deleted",
            "reply_count": 1,
        }
    ]
    assert await counts(w, post, kept) == (1, 1)


@pytest.mark.anyio
async def test_edits_and_deletes_follow_the_rules_of_posts(w: SimpleNamespace) -> None:
    poster, fan, other = await writer(w), await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    top = (await comment(w, fan, post, "Bản đầu")).json()["id"]
    reply = (await comment(w, other, post, parent=top)).json()["id"]
    url, mine = f"/comments/{top}", await w.bearer(fan)
    edited = await w.client.patch(
        url, json={"body": "Bản sửa"}, headers=mine | {"If-Match": '"v1"'}
    )
    assert (edited.status_code, edited.json()["body"], edited.headers["ETag"]) == (
        200,
        "Bản sửa",
        '"v2"',
    )
    stranger = await w.client.patch(url, json={"body": "x"}, headers=await w.bearer(poster))
    assert error(stranger) == (404, "NOT_FOUND")  # not 428
    ((payload, _),) = await events(w, "comment.updated")
    assert payload == {"comment_id": top, "post_id": post, "version": 2, "added_mention_ids": []}
    use_hook(w, Hook(Decision.HOLD, "threat"))
    held = await w.client.patch(
        f"/comments/{reply}",
        json={"body": "Giữ lại"},
        headers=await w.bearer(other) | {"If-Match": '"v1"'},
    )
    assert held.json()["status"] == "pending_moderation" and await counts(w, post, top) == (1, 0)
    w.clock.advance(timedelta(minutes=61))
    mine = await w.bearer(fan)  # a fresh token: the first one has expired
    late = await w.client.patch(url, json={"body": "Muộn"}, headers=mine | {"If-Match": '"v2"'})
    assert error(late) == (409, "COMM_EDIT_WINDOW_CLOSED")
    await w.block(poster, fan)  # the author may still take their comment back (DEC-065 item 8)
    for _ in range(2):
        assert (await w.client.delete(url, headers=mine)).status_code == 204
    assert await counts(w, post) == (0,)
    assert error(await w.client.delete(url, headers=await w.bearer(poster))) == (404, "NOT_FOUND")


@pytest.mark.anyio
async def test_removed_and_rejected_comments_stay_for_evidence_and_appeal(
    w: SimpleNamespace,
) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    for status in ("removed", "rejected", "hidden"):
        said = (await comment(w, fan, post, f"Ý kiến {status}")).json()["id"]
        await w.sql("UPDATE comments SET status = :s WHERE id = :i", s=status, i=said)
        answer = await w.client.delete(f"/comments/{said}", headers=await w.bearer(fan))
        if status == "hidden":  # 12.4: the author may still delete a hidden comment
            assert answer.status_code == 204
        else:
            assert error(answer) == (409, "STATE_TRANSITION_INVALID"), status
