"""POST /posts and GET /posts/{id} over HTTP (spec 12 §12.6; HM-COMM-001, 123, 124, 127; AC-COMM-01,
14, 32, 39; DEC-065 items 3, 13, 16)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest

from app.modules.moderation.premod import Decision

from .community import TEXT, events, fresh_key, publish_terms, send_post, writer
from .hooks import Hook, use_hook
from .people import world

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


async def count(w: SimpleNamespace, table: str) -> int:
    return int((await w.sql(f"SELECT count(*) FROM {table}")).scalar_one())


async def read(w: SimpleNamespace, viewer: UUID, post: str) -> Any:
    return await w.client.get(f"/posts/{post}", headers=await w.bearer(viewer))


@pytest.mark.anyio
async def test_ac_comm_01_copies_in_sequence_and_at_once_get_the_first_post(
    w: SimpleNamespace,
) -> None:
    author = await writer(w)
    headers, body = await w.bearer(author) | fresh_key(), {"body": TEXT}
    first = await w.client.post("/posts", json=body, headers=headers)
    assert (first.status_code, first.headers["ETag"]) == (201, '"v1"')
    copies = [await w.client.post("/posts", json=body, headers=headers) for _ in range(3)]
    copies += await asyncio.gather(
        *(w.client.post("/posts", json=body, headers=headers) for _ in range(3))
    )
    for copy in copies:
        assert (copy.status_code, copy.json()) == (201, first.json())
        assert copy.headers["Idempotent-Replayed"] == "true" and copy.headers["ETag"] == '"v1"'
    racing_headers = await w.bearer(author) | fresh_key()
    racing = await asyncio.gather(
        *(
            w.client.post("/posts", json={"body": "Ba bản cùng lúc"}, headers=racing_headers)
            for _ in range(3)
        )
    )
    assert [r.status_code for r in racing] == [201, 201, 201]
    assert len({r.json()["id"] for r in racing}) == 1
    assert sum("Idempotent-Replayed" in r.headers for r in racing) == 2
    assert await count(w, "posts") == 2 and len(await events(w, "post.published")) == 2
    reused = await w.client.post("/posts", json={"body": "Nội dung khác"}, headers=headers)
    assert (reused.status_code, reused.json()["error"]["code"]) == (422, "IDEMPOTENCY_KEY_REUSED")


@pytest.mark.anyio
async def test_the_author_alone_gets_the_version_and_etag(w: SimpleNamespace) -> None:
    author, reader = await writer(w), await writer(w)
    created = (await send_post(w, author)).json()
    assert set(created) >= AUTHOR_ONLY and created["created_at"].endswith("Z")
    own = await read(w, author, created["id"])
    assert (own.headers["ETag"], own.json()) == ('"v1"', created)  # the same encoding as the 201
    seen = await read(w, reader, created["id"])
    assert seen.status_code == 200 and "ETag" not in seen.headers
    assert seen.json() == {key: value for key, value in created.items() if key not in AUTHOR_ONLY}
    missing = await read(w, reader, str(uuid4()))
    assert (missing.status_code, missing.json()["error"]["code"]) == (404, "NOT_FOUND")


@pytest.mark.anyio
async def test_ac_comm_14_a_refusal_is_replayed_for_the_same_key(w: SimpleNamespace) -> None:
    use_hook(w, Hook(Decision.REJECT, "scam"))
    headers = await w.bearer(await writer(w)) | fresh_key()
    for replayed in (False, True):
        refused = await w.client.post("/posts", json={"body": TEXT}, headers=headers)
        assert (refused.status_code, refused.json()["error"]["code"]) == (
            422,
            "COMM_CONTENT_BLOCKED",
        )
        assert refused.json()["error"]["details"] == {"reason_code": "scam"}
        assert ("Idempotent-Replayed" in refused.headers) is replayed
    assert await count(w, "posts") == 0


@pytest.mark.anyio
async def test_ac_comm_32_39_refused_members_leave_no_trace(w: SimpleNamespace) -> None:
    child, reviewed, stranger = await writer(w, "under_13"), await writer(w), await w.member()
    await w.sql("UPDATE users SET age_review_lock = true WHERE id = :i", i=reviewed)
    for member, code in (
        (child, "MINR_AGE_RESTRICTED"),
        (reviewed, "MINR_AGE_RESTRICTED"),
        (stranger, "CONSENT_REQUIRED"),
    ):
        refused = await send_post(w, member)
        assert (refused.status_code, refused.json()["error"]["code"]) == (403, code)
    limited = await w.client.post(
        "/posts",
        json={"body": TEXT},
        headers=await w.bearer(await writer(w), "limited.suspended") | fresh_key(),
    )
    assert (limited.status_code, limited.json()["error"]["code"]) == (403, "SCOPE_INSUFFICIENT")
    assert await count(w, "posts") == 0 and await count(w, "idempotency_keys") == 0


@pytest.mark.anyio
async def test_images_meet_the_age_check_then_the_closed_gate(w: SimpleNamespace) -> None:
    images = {"media_ids": [str(uuid4())]}
    for band, code in (("13_15", "MINR_AGE_RESTRICTED"), ("18_plus", "FEATURE_DISABLED")):
        refused = await send_post(w, await writer(w, band), **images)
        assert (refused.status_code, refused.json()["error"]["code"]) == (403, code)
