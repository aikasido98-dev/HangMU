"""Transactional outbox (spec 03 §3.5, P-G G.6). Writer first; the relay follows.

Events are inserted in the business transaction. The relay delivers them at least once, locking a
batch with FOR UPDATE SKIP LOCKED in id (UUIDv7) order; each consumer is idempotent through
``consumer_inbox(consumer, event_id)`` and runs in its own savepoint. After
``outbox.max_attempts`` failed deliveries an event becomes ``dead`` and is logged at ERROR (alert
"DLQ > 0", spec 03 §3.11). Published rows are purged after ``outbox.retention_days``. Payloads
carry IDs and enums only — no content, no personal data.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .clock import Clock
from .logging import scrub

_EVENT_TYPE = re.compile(r"^[a-z][a-z_]*\.[a-z][a-z_]*$")  # <aggregate>.<past_tense>
_TOKEN = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")  # an ID or an enum value

_INSERT = text(
    "INSERT INTO outbox_events (id, event_type, event_version, aggregate_type, aggregate_id,"
    " payload, dedupe_key, available_at, created_at) VALUES (:id, :event_type, :event_version,"
    " :aggregate_type, :aggregate_id, CAST(:payload AS jsonb), :dedupe_key, :now, :now)"
    " ON CONFLICT (dedupe_key) DO NOTHING RETURNING id"
)
_PURGE = text("DELETE FROM outbox_events WHERE status = 'published' AND published_at < :before")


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
