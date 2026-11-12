from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import uuid7

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import DBAPIError

from .conftest import BACKEND, alembic

TABLES = {
    "outbox_events",
    "consumer_inbox",
    "idempotency_keys",
    "audit_logs",
    "audit_seals",
    "config_entries",
}


@pytest.fixture
def migrated(fresh_database: str) -> Iterator[Connection]:
    alembic(fresh_database, "upgrade", "head")
    engine = create_engine(fresh_database)
    with engine.connect() as conn:
        yield conn
    engine.dispose()


def _audit_row(conn: Connection) -> None:
    conn.execute(
        text(
            "INSERT INTO audit_logs (id, occurred_at, actor_type, action, result, row_hash) "
            "VALUES (:id, :at, 'system', 'test.recorded', 'success', '\\x00')"
        ),
        {"id": uuid7(), "at": datetime(2026, 11, 12, tzinfo=UTC)},
    )


def _fails(conn: Connection, sql: str) -> str:
    savepoint = conn.begin_nested()
    with pytest.raises(DBAPIError) as caught:
        conn.execute(text(sql))
    savepoint.rollback()
    return str(caught.value.orig)


def test_single_head_creates_tables_and_schemas(migrated: Connection) -> None:
    heads = ScriptDirectory.from_config(Config(str(BACKEND / "alembic.ini"))).get_heads()
    assert len(heads) == 1  # one Alembic head (P-L §L.5)
    found = set(
        migrated.execute(
            text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
        ).scalars()
    )
    assert found >= TABLES
    schemas = set(migrated.execute(text("SELECT nspname FROM pg_namespace")).scalars())
    assert {"legal", "analytics", "kb"} <= schemas


def test_audit_logs_reject_update_delete_truncate_even_for_the_owner(migrated: Connection) -> None:
    _audit_row(migrated)
    for sql in (
        "UPDATE audit_logs SET action = 'x'",
        "DELETE FROM audit_logs",
        "TRUNCATE audit_logs",
    ):
        assert "append-only" in _fails(migrated, sql)


def test_application_role_can_only_insert_audit_rows(migrated: Connection) -> None:
    migrated.execute(text("SET ROLE hangmu_app"))
    _audit_row(migrated)
    assert "permission denied" in _fails(migrated, "UPDATE audit_logs SET action = 'x'")
    migrated.execute(text("RESET ROLE"))


def test_audit_seals_allow_only_the_verification_result_to_change(migrated: Connection) -> None:
    migrated.execute(
        text(
            "INSERT INTO audit_seals (hour_start, row_count, root_hash, object_key, sealed_at, "
            "verify_status) VALUES (:h, 1, '\\x01', 'seals/2026111203.json', :h, 'pending')"
        ),
        {"h": datetime(2026, 11, 12, 3, tzinfo=UTC)},
    )
    migrated.execute(text("UPDATE audit_seals SET verify_status = 'ok', last_verified_at = now()"))
    assert "only last_verified_at" in _fails(migrated, "UPDATE audit_seals SET root_hash = '\\x02'")
    assert "append-only" in _fails(migrated, "DELETE FROM audit_seals")


def test_downgrade_then_upgrade_again(fresh_database: str) -> None:
    alembic(fresh_database, "upgrade", "head")
    alembic(fresh_database, "downgrade", "base")
    alembic(fresh_database, "upgrade", "head")
