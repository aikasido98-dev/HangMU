"""Comments sent and read over HTTP (slice 04 tests; spec 12 §12.6). Texts are fictional."""

from __future__ import annotations

from collections.abc import Sequence
from types import SimpleNamespace
from typing import Any
from uuid import UUID

from .community import fresh_key


async def comment(
    w: SimpleNamespace,
    author: UUID,
    post: str,
    body: str = "Đồng ý với bạn.",
    *,
    parent: Any = None,
    mentions: Sequence[UUID] = (),
) -> Any:
    sent: dict[str, Any] = {"body": body, "mention_user_ids": [str(m) for m in mentions]}
    if parent is not None:
        sent["parent_comment_id"] = str(parent)
    headers = await w.bearer(author) | fresh_key()
    return await w.client.post(f"/posts/{post}/comments", json=sent, headers=headers)


async def thread(w: SimpleNamespace, viewer: UUID, post: str) -> list[dict[str, Any]]:
    answer = await w.client.get(f"/posts/{post}/comments", headers=await w.bearer(viewer))
    assert answer.status_code == 200, answer.json()
    return [{k: v for k, v in row.items() if k != "created_at"} for row in answer.json()["data"]]


async def counts(w: SimpleNamespace, post: str, top: str | None = None) -> tuple[int, ...]:
    posts = await w.sql("SELECT comment_count FROM posts WHERE id = :i", i=post)
    found = [posts.scalar_one()]
    if top is not None:
        found.append(
            (await w.sql("SELECT reply_count FROM comments WHERE id = :i", i=top)).scalar_one()
        )
    return tuple(found)


def error(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]
