"""Signals behind the platform alerts of spec 03 §3.11: DB pool usage, audit write failures."""

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import pytest

from app.core.audit import SYSTEM, AuditEntry, AuditWriter
from app.core.clock import FrozenClock
from app.core.db import Database
from app.core.telemetry import observe_database

Points = Callable[[str], list[Any]]


def test_pool_usage_is_exported_for_the_process_database(metric_points: Points) -> None:
    db = Database("postgresql+psycopg://hangmu:secret@127.0.0.1:1/none")  # connects lazily
    assert db.pool_usage() == 0.0
    observe_database(db)
    values = [p.value for p in metric_points("hangmu.db.pool.usage")]
    assert values and set(values) == {0.0}  # nothing checked out in any database of the run
    asyncio.run(db.dispose())


def test_failed_audit_writes_are_counted(metric_points: Points) -> None:
    def failures() -> float:
        points = metric_points("hangmu.audit.write_failures")
        return sum(p.value for p in points if p.attributes.get("error.type") == "ValueError")

    before = failures()
    writer = AuditWriter(FrozenClock(datetime(2026, 11, 12, tzinfo=UTC)))
    session: Any = None  # validation fails before the session is used
    with pytest.raises(ValueError, match="must look like"):
        asyncio.run(writer.record(session, AuditEntry("NotAnAction", SYSTEM)))
    assert failures() == before + 1
