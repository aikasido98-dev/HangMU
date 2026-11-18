"""Worker drains the outbox; only one scheduler leads (spec 03 §3.1, §3.5)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4, uuid7

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import FrozenClock
from app.core.config import Registry
from app.core.db import Database
from app.core.outbox import NewEvent, OutboxEvent, OutboxWriter
from app.core.settings import Settings
from app.workers.runtime import (
    maintain,
    purge_idempotency_keys,
    relay_for,
    run_scheduler,
    run_worker,
)

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
NOW = datetime(2026, 11, 12, 13, tzinfo=UTC)


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return (
        "asyncio",
        {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {},
    )


@pytest.fixture
async def db(fresh_database: str) -> AsyncIterator[Database]:
    alembic(fresh_database, "upgrade", "head")
    database = Database(fresh_database)
    yield database
    await database.dispose()


@pytest.mark.anyio
async def test_worker_drains_the_outbox_and_stops_cleanly(db: Database) -> None:
    clock, handled = FrozenClock(NOW), asyncio.Event()

    async def handle(_: AsyncSession, __: OutboxEvent) -> None:
        handled.set()

    async with db.transaction() as session:
        post = uuid7()
        await OutboxWriter(clock).add(session, NewEvent("post.published", "post", post, {}, "p"))
    relay = relay_for(db, clock, REGISTRY, {"post.published": [("test", handle)]})
    stop = asyncio.Event()
    worker = asyncio.create_task(run_worker(relay, stop))
    await asyncio.wait_for(handled.wait(), timeout=10)
    stop.set()
    await asyncio.wait_for(worker, timeout=10)


@pytest.mark.anyio
async def test_only_one_scheduler_leads(db: Database) -> None:
    clock, runs = FrozenClock(NOW), []
    relay = relay_for(db, clock, REGISTRY)

    async def counting_purge() -> int:
        runs.append(1)
        return 0

    relay.purge = counting_purge  # type: ignore[method-assign]
    stop = asyncio.Event()
    schedulers = [asyncio.create_task(run_scheduler(db, clock, relay, stop)) for _ in range(2)]
    await asyncio.sleep(2)
    stop.set()
    await asyncio.wait_for(asyncio.gather(*schedulers), timeout=40)
    assert runs == [1]


@pytest.mark.anyio
async def test_expired_idempotency_keys_are_purged(db: Database) -> None:
    async with db.transaction() as session:
        for expires in (NOW - timedelta(seconds=1), NOW + timedelta(hours=1)):
            await session.execute(
                text(
                    "INSERT INTO idempotency_keys (scope_key, route, key, request_hash, status,"
                    " expires_at) VALUES ('device:x', 'POST /x', :k, '\\x00', 'completed', :e)"
                ),
                {"k": uuid4(), "e": expires},
            )
    assert await purge_idempotency_keys(db, FrozenClock(NOW)) == 1


@pytest.mark.anyio
async def test_a_failing_maintenance_job_does_not_stop_the_next(db: Database) -> None:
    clock, ran = FrozenClock(NOW), []

    async def broken() -> int:
        raise RuntimeError("database went away")

    async def counted() -> int:
        ran.append("counted")
        return 3

    await maintain(db, clock, relay_for(db, clock, REGISTRY), (("a", broken), ("b", counted)))
    assert ran == ["counted"]
