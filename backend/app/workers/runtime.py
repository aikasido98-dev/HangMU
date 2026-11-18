"""Worker and scheduler loops (spec 03 §3.1, §3.5; P-L ADR-005).

- worker: drains the outbox continuously; consumers are registered by modules in CONSUMERS.
- scheduler: exactly one leader at a time, elected with a PostgreSQL advisory lock held on a
  dedicated connection; runs periodic maintenance (outbox purge, expired idempotency keys, then
  the jobs modules hand in, e.g. the account purge of chapter 10) and samples the outbox lag and
  dead events for the alerts of spec 03 §3.11.
Jobs on Procrastinate arrive with the first slice that needs a job queue (ADR-005).
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from datetime import timedelta

from opentelemetry import metrics
from sqlalchemy import text

from app.core.clock import Clock
from app.core.config import Registry
from app.core.db import Database
from app.core.outbox import Handler, OutboxRelay, RelayPolicy

_log = logging.getLogger("hangmu.workers")

# Technical cadences, not business parameters (spec 00 §0.3): how often idle loops look again.
IDLE_POLL = timedelta(seconds=1)
MAINTENANCE_EVERY = timedelta(hours=1)
SAMPLE_EVERY = timedelta(seconds=15)  # alert: queue lag > nfr.alert.queue_lag.page_seconds
LEADER_RETRY = timedelta(seconds=30)
SCHEDULER_LOCK_ID = 0x48414E474D55  # "HANGMU"

_meter = metrics.get_meter("hangmu.outbox")
_LAG = _meter.create_gauge(
    "hangmu.outbox.lag", unit="s", description="Wait of the oldest due event"
)
_DEAD = _meter.create_gauge("hangmu.outbox.dead", unit="1", description="Dead events (DLQ)")

# event_type → [(consumer name, handler)]; modules add theirs in later slices.
CONSUMERS: Mapping[str, Sequence[tuple[str, Handler]]] = {}

# A maintenance job returns how many rows it handled; (name, job) pairs run in order every hour.
Job = Callable[[], Awaitable[int]]


def relay_for(
    db: Database,
    clock: Clock,
    registry: Registry,
    consumers: Mapping[str, Sequence[tuple[str, Handler]]] = CONSUMERS,
) -> OutboxRelay:
    policy = RelayPolicy(
        max_attempts=int(registry.value("outbox.max_attempts")),
        retention=timedelta(days=int(registry.value("outbox.retention_days"))),
    )
    return OutboxRelay(db, clock, consumers, policy)


async def run_worker(relay: OutboxRelay, stop: asyncio.Event) -> None:
    while not stop.is_set():
        result = await relay.run_once()
        if result.published == 0 and result.retried == 0 and not result.dead:
            await _sleep(stop, IDLE_POLL)


async def purge_idempotency_keys(db: Database, clock: Clock) -> int:
    async with db.transaction() as session:
        deleted = await session.execute(
            text("DELETE FROM idempotency_keys WHERE expires_at < :now"), {"now": clock.now()}
        )
    return int(getattr(deleted, "rowcount", 0))


async def maintain(
    db: Database, clock: Clock, relay: OutboxRelay, jobs: Sequence[tuple[str, Job]] = ()
) -> None:
    done = {
        "outbox": await relay.purge(),
        "idempotency_keys": await purge_idempotency_keys(db, clock),
    }
    for name, job in jobs:
        try:
            done[name] = await job()
        except Exception:  # one failing job must not starve the others; it runs again next hour
            _log.exception("maintenance job failed", extra={"job": name})
    _log.info("maintenance done", extra={"handled": done})


async def sample_backlog(relay: OutboxRelay) -> None:
    backlog = await relay.backlog()
    _LAG.set(backlog.lag.total_seconds())
    _DEAD.set(backlog.dead)


async def run_scheduler(
    db: Database,
    clock: Clock,
    relay: OutboxRelay,
    stop: asyncio.Event,
    jobs: Sequence[tuple[str, Job]] = (),
) -> None:
    while not stop.is_set():
        async with db.engine.connect() as conn:  # the lock lives as long as this connection
            leader = bool(
                await conn.scalar(
                    text("SELECT pg_try_advisory_lock(:id)"), {"id": SCHEDULER_LOCK_ID}
                )
            )
            if leader:
                _log.info("scheduler is leader")
                next_maintenance = clock.now()
                while not stop.is_set():
                    if clock.now() >= next_maintenance:
                        await maintain(db, clock, relay, jobs)
                        next_maintenance = clock.now() + MAINTENANCE_EVERY
                    await sample_backlog(relay)
                    await _sleep(stop, SAMPLE_EVERY)
                await conn.scalar(text("SELECT pg_advisory_unlock(:id)"), {"id": SCHEDULER_LOCK_ID})
                return
        await _sleep(stop, LEADER_RETRY)


async def _sleep(stop: asyncio.Event, delay: timedelta) -> None:
    with contextlib.suppress(TimeoutError):
        await asyncio.wait_for(stop.wait(), delay.total_seconds())
