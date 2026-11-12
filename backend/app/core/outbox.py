"""Transactional outbox (spec 03 §3.5, P-G G.6).

Events are inserted in the business transaction. The relay delivers them at least once, locking a
batch with FOR UPDATE SKIP LOCKED in id (UUIDv7) order; each consumer is idempotent through
``consumer_inbox(consumer, event_id)`` and runs in its own savepoint. After
``outbox.max_attempts`` failed deliveries an event becomes ``dead`` and is logged at ERROR (alert
"DLQ > 0", spec 03 §3.11). Published rows are purged after ``outbox.retention_days``. Payloads
carry IDs and enums only — no content, no personal data.
"""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .clock import Clock
from .db import Database
from .logging import scrub

_log = logging.getLogger("hangmu.outbox")
_EVENT_TYPE = re.compile(r"^[a-z][a-z_]*\.[a-z][a-z_]*$")  # <aggregate>.<past_tense>
_TOKEN = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")  # an ID or an enum value
MAX_BACKOFF = timedelta(minutes=10)

_INSERT = text(
    "INSERT INTO outbox_events (id, event_type, event_version, aggregate_type, aggregate_id,"
    " payload, dedupe_key, available_at, created_at) VALUES (:id, :event_type, :event_version,"
    " :aggregate_type, :aggregate_id, CAST(:payload AS jsonb), :dedupe_key, :now, :now)"
    " ON CONFLICT (dedupe_key) DO NOTHING RETURNING id"
)
_PENDING = text(
    "SELECT id, event_type, event_version, aggregate_type, aggregate_id, payload, attempts"
    " FROM outbox_events WHERE status = 'pending' AND available_at <= :now"
    " ORDER BY id LIMIT :limit FOR UPDATE SKIP LOCKED"
)
_INBOX = text(
    "INSERT INTO consumer_inbox (consumer, event_id, processed_at) VALUES (:consumer, :id, :now)"
    " ON CONFLICT DO NOTHING RETURNING event_id"
)
_PUBLISHED = text(
    "UPDATE outbox_events SET status = 'published', published_at = :now WHERE id = :id"
)
_FAILED = text(
    "UPDATE outbox_events SET status = :status, attempts = :attempts, last_error = :error,"
    " available_at = :available_at WHERE id = :id"
)
_PURGE = text("DELETE FROM outbox_events WHERE status = 'published' AND published_at < :before")
_BACKLOG = text(
    "SELECT (SELECT min(available_at) FROM outbox_events"
    "        WHERE status = 'pending' AND available_at <= :now) AS due,"
    "       (SELECT count(*) FROM outbox_events WHERE status = 'dead') AS dead"
)


def check_payload(payload: Mapping[str, Any], path: str = "") -> None:
    """Payload values must be IDs, enums, integers, booleans or null (spec 03 §3.5)."""
    for key, value in payload.items():
        where = f"{path}{key}"
        if isinstance(value, Mapping):
            check_payload(value, f"{where}.")
        elif isinstance(value, list | tuple):
            check_payload({f"{key}[{i}]": item for i, item in enumerate(value)}, path)
        elif isinstance(value, str):
            if not _TOKEN.match(value) or scrub(value) != value:
                raise ValueError(f"outbox payload carries content or personal data: {where}")
        elif value is not None and not isinstance(value, bool | int | UUID):
            raise ValueError(f"outbox payload value must be an ID, enum or integer: {where}")


@dataclass(frozen=True, slots=True)
class OutboxEvent:
    id: UUID
    event_type: str
    event_version: int
    aggregate_type: str
    aggregate_id: UUID
    payload: dict[str, Any]


@dataclass(frozen=True, slots=True)
class NewEvent:
    event_type: str  # "<aggregate>.<past_tense>", catalogue in P-G G.6 and the owning chapter
    aggregate_type: str
    aggregate_id: UUID
    payload: Mapping[str, Any]
    dedupe_key: str
    event_version: int = 1


class OutboxWriter:
    def __init__(self, clock: Clock) -> None:
        self._clock = clock

    async def add(self, session: AsyncSession, event: NewEvent) -> UUID | None:
        """Queue an event in the caller's transaction; a repeated ``dedupe_key`` is ignored."""
        if not _EVENT_TYPE.match(event.event_type):
            raise ValueError(
                f"event type must read '<aggregate>.<past_tense>': {event.event_type!r}"
            )
        check_payload(event.payload)
        params = {
            "id": uuid7(),
            "event_type": event.event_type,
            "event_version": event.event_version,
            "aggregate_type": event.aggregate_type,
            "aggregate_id": event.aggregate_id,
            "payload": json.dumps(event.payload, default=str),
            "dedupe_key": event.dedupe_key,
            "now": self._clock.now(),
        }
        row = (await session.execute(_INSERT, params)).first()
        return None if row is None else UUID(str(row[0]))


Handler = Callable[[AsyncSession, OutboxEvent], Awaitable[None]]


@dataclass
class RelayResult:
    published: int = 0
    retried: int = 0
    dead: list[UUID] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class RelayPolicy:
    max_attempts: int  # outbox.max_attempts
    retention: timedelta  # outbox.retention_days
    batch_size: int = 100


@dataclass(frozen=True, slots=True)
class Backlog:
    """Queue lag (how long the oldest due event has waited) and dead events (spec 03 §3.11)."""

    lag: timedelta
    dead: int


class OutboxRelay:
    def __init__(
        self,
        db: Database,
        clock: Clock,
        consumers: Mapping[str, Sequence[tuple[str, Handler]]],
        policy: RelayPolicy,
    ) -> None:
        self._db = db
        self._clock = clock
        self._consumers = consumers
        self._max_attempts = policy.max_attempts
        self._retention = policy.retention
        self._batch_size = policy.batch_size

    async def run_once(self) -> RelayResult:
        result = RelayResult()
        now = self._clock.now()
        async with self._db.transaction() as session:
            rows = (await session.execute(_PENDING, {"now": now, "limit": self._batch_size})).all()
            for row in rows:
                event = OutboxEvent(
                    row.id,
                    row.event_type,
                    row.event_version,
                    row.aggregate_type,
                    row.aggregate_id,
                    dict(row.payload),
                )
                error = await self._deliver(session, event)
                if error is None:
                    await session.execute(_PUBLISHED, {"id": event.id, "now": now})
                    result.published += 1
                    continue
                attempts = row.attempts + 1
                dead = attempts >= self._max_attempts
                delay = min(timedelta(seconds=2**attempts), MAX_BACKOFF)
                await session.execute(
                    _FAILED,
                    {
                        "id": event.id,
                        "status": "dead" if dead else "pending",
                        "attempts": attempts,
                        "error": error,
                        "available_at": now if dead else now + delay,
                    },
                )
                if dead:
                    result.dead.append(event.id)
                    _log.error(
                        "outbox event is dead",
                        extra={
                            "event_id": str(event.id),
                            "event_type": event.event_type,
                            "attempts": attempts,
                        },
                    )
                else:
                    result.retried += 1
        return result

    async def _deliver(self, session: AsyncSession, event: OutboxEvent) -> str | None:
        for name, handler in self._consumers.get(event.event_type, ()):
            try:
                async with session.begin_nested():
                    claimed = await session.execute(
                        _INBOX, {"consumer": name, "id": event.id, "now": self._clock.now()}
                    )
                    if claimed.first() is not None:
                        await handler(session, event)
            except Exception as exc:  # recorded without the message: it may contain data
                return f"{name}: {type(exc).__name__}"
        return None

    async def backlog(self) -> Backlog:
        now = self._clock.now()
        async with self._db.transaction() as session:
            row = (await session.execute(_BACKLOG, {"now": now})).one()
        due: datetime | None = row.due
        return Backlog(lag=now - due if due is not None else timedelta(0), dead=int(row.dead))

    async def purge(self) -> int:
        """Delete published events older than the retention window."""
        async with self._db.transaction() as session:
            deleted = await session.execute(_PURGE, {"before": self._clock.now() - self._retention})
        return int(getattr(deleted, "rowcount", 0))
