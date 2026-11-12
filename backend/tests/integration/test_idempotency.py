"""AC-API-11 and the storage rules of P-F F.4 on a real PostgreSQL."""

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Annotated, Any
from uuid import UUID, uuid4, uuid7

import httpx2
import pytest
from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import FrozenClock
from app.core.config import Registry
from app.core.db import Database
from app.core.errors import AppError, CoreError
from app.core.idempotency import IdempotencyKey, IdempotencyStore, idempotency_key
from app.core.idempotency import request_fingerprint as fingerprint
from app.core.settings import Settings
from app.main import create_app

from .conftest import alembic

URL = "/api/v1/probes"
INSTALLATION = str(uuid4())
SETTINGS = Settings(app_env="ci")
REGISTRY = Registry.load(SETTINGS.config_dir, "ci")
TTL = timedelta(hours=REGISTRY.value("api.idempotency.ttl_hours"))
TIMEOUT = timedelta(seconds=REGISTRY.value("api.idempotency.in_progress_timeout_seconds"))


class ProbeIn(BaseModel):
    name: str


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return (
        "asyncio",
        {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {},
    )


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db = Database(fresh_database)
    async with db.transaction() as session:
        await session.execute(text("CREATE TABLE probes (id uuid PRIMARY KEY, name text)"))
    clock = FrozenClock(datetime(2026, 11, 12, 8, tzinfo=UTC))
    store = IdempotencyStore(db, clock, ttl=TTL, in_progress_timeout=TIMEOUT)
    gate, started = asyncio.Event(), asyncio.Event()
    app = create_app(SETTINGS)

    @app.post(URL, status_code=201)
    async def create_probe(
        body: ProbeIn, ident: Annotated[IdempotencyKey, Depends(idempotency_key)]
    ) -> Any:
        async def work(session: AsyncSession) -> dict[str, str]:
            await session.execute(
                text("INSERT INTO probes VALUES (:i, :n)"), {"i": uuid7(), "n": body.name}
            )
            if body.name == "slow":
                started.set()
                await gate.wait()
            if body.name in ("invalid", "denied"):
                code = (
                    CoreError.VALIDATION_FAILED if body.name == "invalid" else CoreError.FORBIDDEN
                )
                raise AppError(code, body.name)
            return {"name": body.name}

        return await store.execute(ident, 201, work)

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as client:
        yield SimpleNamespace(client=client, db=db, clock=clock, gate=gate, started=started)
    await db.dispose()


def headers(key: UUID) -> dict[str, str]:
    return {"Idempotency-Key": str(key), "X-Installation-Id": INSTALLATION}


async def count(db: Database, table: str) -> int:
    async with db.transaction() as session:
        return int((await session.execute(text(f"SELECT count(*) FROM {table}"))).scalar_one())


@pytest.mark.anyio
async def test_ac_api_11_duplicate_in_flight_gets_409_then_replay(env: SimpleNamespace) -> None:
    key = uuid4()
    first = asyncio.create_task(env.client.post(URL, json={"name": "slow"}, headers=headers(key)))
    await env.started.wait()
    second = await env.client.post(URL, json={"name": "slow"}, headers=headers(key))
    assert (second.status_code, second.json()["error"]["code"]) == (409, "IDEMPOTENCY_IN_PROGRESS")
    assert second.headers["Retry-After"] == "1"
    env.gate.set()
    created = await first
    third = await env.client.post(URL, json={"name": "slow"}, headers=headers(key))
    assert (created.status_code, third.status_code) == (201, 201)
    assert third.json() == created.json() and third.headers["Idempotent-Replayed"] == "true"
    assert await count(env.db, "probes") == 1


@pytest.mark.anyio
async def test_same_key_with_another_body_is_rejected(env: SimpleNamespace) -> None:
    key = uuid4()
    assert (await env.client.post(URL, json={"name": "a"}, headers=headers(key))).status_code == 201
    other = await env.client.post(URL, json={"name": "b"}, headers=headers(key))
    assert (other.status_code, other.json()["error"]["code"]) == (422, "IDEMPOTENCY_KEY_REUSED")


@pytest.mark.anyio
async def test_missing_key_or_installation_is_a_bad_request(env: SimpleNamespace) -> None:
    missing = await env.client.post(
        URL, json={"name": "a"}, headers={"X-Installation-Id": INSTALLATION}
    )
    assert missing.json()["error"]["code"] == "IDEMPOTENCY_KEY_REQUIRED"
    bad = await env.client.post(URL, json={"name": "a"}, headers={"Idempotency-Key": str(uuid4())})
    assert (bad.status_code, bad.json()["error"]["code"]) == (400, "BAD_REQUEST")


@pytest.mark.anyio
async def test_request_errors_are_stored_and_replayed(env: SimpleNamespace) -> None:
    key = uuid4()
    first = await env.client.post(URL, json={"name": "invalid"}, headers=headers(key))
    again = await env.client.post(URL, json={"name": "invalid"}, headers=headers(key))
    assert (first.status_code, again.status_code) == (422, 422)
    assert again.headers["Idempotent-Replayed"] == "true"
    assert await count(env.db, "probes") == 0


@pytest.mark.anyio
async def test_authorization_errors_are_not_stored(env: SimpleNamespace) -> None:
    key = uuid4()
    for _ in range(2):
        response = await env.client.post(URL, json={"name": "denied"}, headers=headers(key))
        assert response.status_code == 403 and "Idempotent-Replayed" not in response.headers
    assert await count(env.db, "idempotency_keys") == 0


@pytest.mark.anyio
async def test_stuck_attempt_is_taken_over_after_the_timeout(env: SimpleNamespace) -> None:
    key, now = uuid4(), env.clock.now()
    async with env.db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO idempotency_keys (scope_key, route, key, request_hash, status,"
                " created_at, expires_at) VALUES (:s, :r, :k, :h, 'in_progress', :now, :exp)"
            ),
            {
                "s": f"device:{INSTALLATION}",
                "r": f"POST {URL}",
                "k": key,
                "now": now,
                "exp": now + TTL,
                "h": fingerprint("POST", URL, {}, json.dumps({"name": "ok"}).encode()),
            },
        )
    assert (
        await env.client.post(URL, json={"name": "ok"}, headers=headers(key))
    ).status_code == 409
    env.clock.advance(TIMEOUT + timedelta(seconds=1))
    assert (
        await env.client.post(URL, json={"name": "ok"}, headers=headers(key))
    ).status_code == 201
    assert await count(env.db, "probes") == 1


@pytest.mark.anyio
async def test_expired_key_starts_a_new_request(env: SimpleNamespace) -> None:
    key = uuid4()
    assert (await env.client.post(URL, json={"name": "a"}, headers=headers(key))).status_code == 201
    env.clock.advance(TTL + timedelta(seconds=1))
    fresh = await env.client.post(URL, json={"name": "b"}, headers=headers(key))
    assert fresh.status_code == 201 and "Idempotent-Replayed" not in fresh.headers
