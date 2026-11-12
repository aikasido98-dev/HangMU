"""Outbox rules of spec 03 §3.5 and P-G G.6 on a real PostgreSQL."""

import asyncio
import sys
from collections import Counter
from collections.abc import AsyncIterator, Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import FrozenClock
from app.core.config import Registry
from app.core.db import Database
from app.core.outbox import (
    Backlog,
    NewEvent,
    OutboxEvent,
    OutboxRelay,
    OutboxWriter,
    RelayPolicy,
)
from app.core.settings import Settings
from app.workers.runtime import sample_backlog

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
MAX_ATTEMPTS = int(REGISTRY.value("outbox.max_attempts"))
RETENTION = timedelta(days=int(REGISTRY.value("outbox.retention_days")))
POLICY = RelayPolicy(MAX_ATTEMPTS, RETENTION)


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


@pytest.fixture
def clock() -> FrozenClock:
    return FrozenClock(datetime(2026, 11, 12, 10, tzinfo=UTC))


async def add_posts(db: Database, clock: FrozenClock, count: int) -> list[UUID]:
    writer, ids = OutboxWriter(clock), []
    async with db.transaction() as session:
        for _ in range(count):
            post_id = uuid7()
            await writer.add(
                session,
                NewEvent(
                    "post.published",
                    "post",
                    post_id,
                    {"post_id": post_id, "version": 1},
                    f"post:{post_id}:1",
                ),
            )
            ids.append(post_id)
    return ids


async def status_of(db: Database) -> Counter[str]:
    async with db.transaction() as session:
        return Counter((await session.execute(text("SELECT status FROM outbox_events"))).scalars())


@pytest.mark.anyio
async def test_events_follow_the_business_transaction_and_dedupe(
    db: Database, clock: FrozenClock
) -> None:
    writer, post_id = OutboxWriter(clock), uuid7()
    with pytest.raises(RuntimeError):
        async with db.transaction() as session:
            await writer.add(
                session, NewEvent("post.published", "post", post_id, {"post_id": post_id}, "k")
            )
            raise RuntimeError("business failure")
    async with db.transaction() as session:
        first = await writer.add(session, NewEvent("post.published", "post", post_id, {}, "k"))
        again = await writer.add(session, NewEvent("post.published", "post", post_id, {}, "k"))
    assert first is not None and again is None
    assert await status_of(db) == Counter({"pending": 1})


@pytest.mark.parametrize(
    ("event_type", "payload", "message"),
    [
        ("PostPublished", {}, "past_tense"),
        ("post.published", {"body": "xin chào"}, "content"),
        ("post.published", {"phone": "0912345678"}, "personal data"),
        ("post.published", {"score": 1.5}, "ID, enum or integer"),
    ],
)
@pytest.mark.anyio
async def test_invalid_events_are_refused(
    db: Database, clock: FrozenClock, event_type: str, payload: dict[str, Any], message: str
) -> None:
    async with db.transaction() as session:
        with pytest.raises(ValueError, match=message):
            await OutboxWriter(clock).add(
                session, NewEvent(event_type, "post", uuid7(), payload, "k")
            )


@pytest.mark.anyio
async def test_each_consumer_handles_an_event_once(db: Database, clock: FrozenClock) -> None:
    (post_id,) = await add_posts(db, clock, 1)
    seen: list[tuple[str, UUID]] = []

    def consumer(name: str) -> tuple[str, Any]:
        async def handle(_: AsyncSession, event: OutboxEvent) -> None:
            seen.append((name, UUID(event.payload["post_id"])))

        return (name, handle)

    relay = OutboxRelay(
        db,
        clock,
        {"post.published": [consumer("search"), consumer("noti")]},
        POLICY,
    )
    assert (await relay.run_once()).published == 1
    async with db.transaction() as session:  # simulate a crash before "published" was saved
        await session.execute(text("UPDATE outbox_events SET status = 'pending'"))
    assert (await relay.run_once()).published == 1
    assert sorted(seen) == [("noti", post_id), ("search", post_id)]


@pytest.mark.anyio
async def test_failing_consumer_backs_off_then_dead_letters(
    db: Database, clock: FrozenClock
) -> None:
    await add_posts(db, clock, 1)
    calls = Counter[str]()

    async def ok(_: AsyncSession, __: OutboxEvent) -> None:
        calls["ok"] += 1

    async def broken(_: AsyncSession, __: OutboxEvent) -> None:
        calls["broken"] += 1
        raise RuntimeError("downstream unavailable 0912345678")

    relay = OutboxRelay(db, clock, {"post.published": [("ok", ok), ("broken", broken)]}, POLICY)
    first = await relay.run_once()
    assert (first.retried, await relay.run_once()) == (1, type(first)())  # not due yet
    for _ in range(MAX_ATTEMPTS - 1):
        clock.advance(timedelta(minutes=11))
        result = await relay.run_once()
    assert len(result.dead) == 1 and await status_of(db) == Counter({"dead": 1})
    assert (calls["ok"], calls["broken"]) == (1, MAX_ATTEMPTS)
    async with db.transaction() as session:
        error = (await session.execute(text("SELECT last_error FROM outbox_events"))).scalar_one()
    assert error == "broken: RuntimeError"
    assert await relay.backlog() == Backlog(lag=timedelta(0), dead=1)  # alert "DLQ > 0"


@pytest.mark.anyio
async def test_backlog_reports_how_long_due_events_wait(
    db: Database, clock: FrozenClock, metric_points: Callable[[str], list[Any]]
) -> None:
    relay = OutboxRelay(db, clock, {}, POLICY)
    assert await relay.backlog() == Backlog(lag=timedelta(0), dead=0)
    await add_posts(db, clock, 2)
    clock.advance(timedelta(seconds=90))
    assert await relay.backlog() == Backlog(lag=timedelta(seconds=90), dead=0)
    await sample_backlog(relay)
    assert [p.value for p in metric_points("hangmu.outbox.lag")] == [90.0]
    assert [p.value for p in metric_points("hangmu.outbox.dead")] == [0]


@pytest.mark.anyio
async def test_concurrent_relays_never_deliver_an_event_twice(
    db: Database, clock: FrozenClock
) -> None:
    await add_posts(db, clock, 30)
    handled: list[UUID] = []

    async def handle(_: AsyncSession, event: OutboxEvent) -> None:
        handled.append(event.id)
        await asyncio.sleep(0)

    relays = [
        OutboxRelay(
            db,
            clock,
            {"post.published": [("c", handle)]},
            RelayPolicy(MAX_ATTEMPTS, RETENTION, batch_size=10),
        )
        for _ in range(2)
    ]
    while (await status_of(db))["pending"]:
        await asyncio.gather(*(r.run_once() for r in relays))
    assert len(handled) == len(set(handled)) == 30


@pytest.mark.anyio
async def test_purge_removes_published_events_after_retention(
    db: Database, clock: FrozenClock
) -> None:
    await add_posts(db, clock, 2)
    relay = OutboxRelay(db, clock, {}, POLICY)
    await relay.run_once()
    assert await relay.purge() == 0
    clock.advance(RETENTION + timedelta(seconds=1))
    assert await relay.purge() == 2
