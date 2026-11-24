"""POST /posts/{id}/comments over HTTP (spec 12 §12.6, R3, R42; HM-COMM-106, 114; AC-COMM-24, 35;
DEC-065 items 3, 6 and 13). The rules themselves are tested at the service."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any

import pytest

from app.modules.moderation.premod import Decision

from .commenting import comment, counts, error, thread
from .community import events, fresh_key, publish_terms, send_post, writer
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
async def test_a_comment_sent_again_with_its_key_is_the_same_comment(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    post = (await send_post(w, poster)).json()["id"]
    headers = await w.bearer(fan) | fresh_key()
    url = f"/posts/{post}/comments"
    sent = [await w.client.post(url, json={"body": "Hay"}, headers=headers) for _ in range(2)]
    sent += await asyncio.gather(
        *(w.client.post(url, json={"body": "Hay"}, headers=headers) for _ in range(2))
    )
    assert all(copy.json() == sent[0].json() for copy in sent)
    assert all(copy.headers["Idempotent-Replayed"] == "true" for copy in sent[1:])
    assert sent[0].headers["ETag"] == '"v1"' and await counts(w, post) == (1,)
    ((payload, key),) = await events(w, "comment.created")
    assert key == f"comment.created:{sent[0].json()['id']}" and payload["parent_id"] is None
    reply = await comment(w, poster, post, parent=sent[0].json()["id"])
    assert (reply.status_code, reply.json()["parent_comment_id"]) == (201, sent[0].json()["id"])


@pytest.mark.anyio
async def test_ac_comm_24_closed_posts_answer_409_and_hidden_ones_404(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    locked = (await send_post(w, poster)).json()["id"]
    await w.sql("UPDATE posts SET comments_locked = true WHERE id = :i", i=locked)
    use_hook(w, Hook(Decision.HOLD, "threat"))
    waiting = (await send_post(w, poster)).json()["id"]
    use_hook(w, Hook())
    for author, post, expected in (
        (fan, locked, (409, "COMM_COMMENTS_CLOSED")),
        (poster, waiting, (409, "COMM_COMMENTS_CLOSED")),
        (fan, waiting, (404, "NOT_FOUND")),
    ):
        assert error(await comment(w, author, post)) == expected


@pytest.mark.anyio
async def test_ac_comm_35_an_adults_only_comment_is_a_placeholder_for_minors(
    w: SimpleNamespace,
) -> None:
    poster, adult, older = await writer(w), await writer(w), await writer(w, "16_17")
    post = (await send_post(w, poster)).json()["id"]
    use_hook(w, Hook(audience="adults_only"))
    labelled = (await comment(w, adult, post, "Chỉ người lớn")).json()["id"]
    use_hook(w, Hook())
    assert await thread(w, older, post) == [
        {
            "id": labelled,
            "post_id": post,
            "parent_comment_id": None,
            "kind": "hidden_for_minor",
            "reply_count": 0,
        }
    ]
    (full,) = await thread(w, poster, post)
    assert (full["kind"], full["audience_restriction"], full["body"]) == (
        "comment",
        "adults_only",
        "Chỉ người lớn",
    )
    assert error(await comment(w, older, post, "Trả lời", parent=labelled)) == (404, "NOT_FOUND")
