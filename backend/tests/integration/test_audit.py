import asyncio
import json
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Any
from uuid import uuid7

import pytest
from sqlalchemy import text

from app.core.audit import Actor, AuditEntry, AuditWriter, row_hash
from app.core.clock import FrozenClock
from app.core.db import Database
from app.core.request_context import request_id_var

from .conftest import alembic

NOW = datetime(2026, 11, 12, 9, 30, tzinfo=UTC)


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
async def test_audit_row_is_written_with_request_id_and_verifiable_hash(db: Database) -> None:
    writer = AuditWriter(FrozenClock(NOW))
    staff = Actor("staff", uuid7(), ("super_admin",))
    request_id = str(uuid7())
    token = request_id_var.set(request_id)
    try:
        async with db.transaction() as session:
            audit_id = await writer.record(
                session,
                AuditEntry(
                    action="config.change_applied",
                    actor=staff,
                    target_type="config",
                    target_id="feature.srch.enabled",
                    reason_code="ops",
                    changes={"value": {"from": False, "to": True}},
                ),
            )
    finally:
        request_id_var.reset(token)
    async with db.transaction() as session:
        row = (await session.execute(text("SELECT * FROM audit_logs"))).mappings().one()
    assert (row["id"], str(row["request_id"]), row["actor_roles"]) == (
        audit_id,
        request_id,
        ["super_admin"],
    )
    stored = {k: v for k, v in row.items() if k != "row_hash"}
    stored["changes"] = json.loads(json.dumps(stored["changes"]))
    assert bytes(row["row_hash"]) == row_hash(stored)


@pytest.mark.anyio
async def test_audit_row_rolls_back_with_the_action(db: Database) -> None:
    writer = AuditWriter(FrozenClock(NOW))
    with pytest.raises(RuntimeError):
        async with db.transaction() as session:
            await writer.record(session, AuditEntry("staff.login", Actor("staff", uuid7())))
            raise RuntimeError("action failed")
    async with db.transaction() as session:
        assert (await session.execute(text("SELECT count(*) FROM audit_logs"))).scalar_one() == 0


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("action", "changes", "message"),
    [
        ("Login", None, "domain.verb"),
        ("account.updated", {"phone_e164": {"from": "a", "to": "b"}}, "personal data"),
        ("account.updated", {"profile": {"birth_date": "x"}}, "profile.birth_date"),
    ],
)
async def test_invalid_audit_input_is_refused(
    db: Database, action: str, changes: Any, message: str
) -> None:
    writer = AuditWriter(FrozenClock(NOW))
    async with db.transaction() as session:
        with pytest.raises(ValueError, match=message):
            await writer.record(session, AuditEntry(action, Actor("system"), changes=changes))
