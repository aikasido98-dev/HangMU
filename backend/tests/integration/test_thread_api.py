"""GET /posts/{id}/comments and GET /comments/{id}/replies over HTTP (spec 12 §12.6; HM-COMM-105,
106, 112; DEC-065 items 6 and 12). The rules themselves are tested at the service."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any

import pytest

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


@pytest.mark.anyio
async def test_threads_and_replies_page_by_cursor_over_http(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    post = await add_post(w, poster, T0)
    tops = [await add_comment(w, post, poster, T0 + timedelta(seconds=n)) for n in range(2)]
    reply = await add_comment(w, post, fan, T0 + timedelta(seconds=5), parent=tops[0])
    headers = await w.bearer(fan)
    first = (await w.client.get(f"/posts/{post}/comments?limit=1", headers=headers)).json()
    second = await w.client.get(
        f"/posts/{post}/comments", params={"cursor": first["next_cursor"]}, headers=headers
    )
    assert [c["id"] for c in first["data"] + second.json()["data"]] == [str(t) for t in tops]
    assert "version" not in first["data"][0]  # the author's alone (DEC-065 item 12)
    assert first["data"][0]["author"]["id"] == str(poster) and not first["data"][0]["liked"]
    replies = (await w.client.get(f"/comments/{tops[0]}/replies", headers=headers)).json()
    assert set(replies) == {"parent", "data", "next_cursor", "has_more"}
    assert [r["id"] for r in replies["data"]] == [str(reply)]
    assert replies["data"][0]["version"] == 1  # the viewer wrote it


@pytest.mark.anyio
async def test_hidden_posts_and_comments_answer_404_over_http(w: SimpleNamespace) -> None:
    poster, fan = await writer(w), await writer(w)
    waiting = await add_post(w, poster, T0, "pending_moderation")
    gone = await add_comment(w, await add_post(w, poster, T0), poster, T0, "deleted")
    headers = await w.bearer(fan)
    for url in (f"/posts/{waiting}/comments", f"/comments/{gone}/replies"):
        answer = await w.client.get(url, headers=headers)
        assert (answer.status_code, answer.json()["error"]["code"]) == (404, "NOT_FOUND"), url
