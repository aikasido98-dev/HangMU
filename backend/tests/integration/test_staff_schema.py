"""Staff tables, the seeded permission matrix and the guards the database keeps itself (spec 19
§19.3.2, §19.3.3 A1, A7, §19.7; HM-ADM-201, HM-GOV-007; AC-ADM-04 at the database; DEC-067)."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import DBAPIError

from .conftest import alembic

NOW = datetime(2026, 11, 27, 3, tzinfo=UTC)


@pytest.fixture
def migrated(fresh_database: str) -> Iterator[Connection]:
    alembic(fresh_database, "upgrade", "head")
    engine = create_engine(fresh_database)
    with engine.connect() as conn:
        yield conn
    engine.dispose()


def _fails(conn: Connection, sql: str, **params: object) -> str:
    savepoint = conn.begin_nested()
    with pytest.raises(DBAPIError) as caught:
        conn.execute(text(sql), params)
    savepoint.rollback()
    return str(caught.value.orig)


def _staff(conn: Connection, email: str) -> UUID:
    staff = uuid4()
    conn.execute(
        text(
            "INSERT INTO staff_users (id, email_normalized, display_name, status, created_at)"
            " VALUES (:id, :email, 'Nhân sự thử', 'active', :now)"
        ),
        {"id": staff, "email": email, "now": NOW},
    )
    return staff


def _granted(conn: Connection, role: str) -> dict[str, object]:
    rows = conn.execute(
        text("SELECT permission, condition FROM role_permissions WHERE role_code = :r"), {"r": role}
    )
    return {row.permission: row.condition for row in rows}


def test_the_whole_matrix_of_19_3_2_is_seeded(migrated: Connection) -> None:
    roles = set(migrated.execute(text("SELECT DISTINCT role_code FROM role_permissions")).scalars())
    assert len(roles) == 8 and "finance_operator" not in roles  # DEC-006: no payment role
    analyst = _granted(migrated, "analyst")
    assert set(analyst) == {
        "config.read",
        "dashboard.view",
        "legal.thresholds.view",
        "minr.dashboard.view",
        "ai.ops.view",
    }  # aggregates only, never user-level data (19.3.2)
    officer = _granted(migrated, "compliance_officer")
    assert officer["staff.manage"] == {"actions": ["disable"]}
    reveal = officer["user.pii.reveal"]  # note (b), D9: an S0/S1 case for minors and guardians
    assert isinstance(reveal, dict) and reveal["minors_and_guardians"] == {
        "needs_one_of": ["legal_request_id", "dsr_request_id", "case_id"],
        "case_severity": ["S0", "S1"],
    }
    assert officer["config.request"] == {"groups": ["legal"]}
    admin = _granted(migrated, "super_admin")
    assert "user.pii.reveal" not in admin and "modr.case.read" not in admin  # 19.3.2 SA row
    assert admin["ops.kill.resume"] is None and "ops.kill.resume" not in _granted(
        migrated, "tech_ops"
    )


def test_only_a_migration_changes_the_matrix(migrated: Connection) -> None:
    migrated.execute(text("SET ROLE hangmu_app"))
    for sql in (
        "INSERT INTO role_permissions (role_code, permission) VALUES ('analyst', 'user.read')",
        "UPDATE role_permissions SET condition = NULL",
        "DELETE FROM role_permissions",
    ):
        assert "permission denied" in _fails(migrated, sql)
    migrated.execute(text("RESET ROLE"))


def test_nobody_grants_a_role_to_themselves(migrated: Connection) -> None:
    admin, other = _staff(migrated, "sa@hangmu.test"), _staff(migrated, "mo@hangmu.test")
    grant = (
        "INSERT INTO staff_role_assignments (id, staff_id, role_code, granted_by, approved_by,"
        " granted_at) VALUES (:id, :staff, 'super_admin', :by, :ok, :now)"
    )
    params = {"id": uuid4(), "now": NOW}
    assert "check" in _fails(migrated, grant, **params, staff=admin, by=admin, ok=None)
    assert "check" in _fails(migrated, grant, **params, staff=other, by=admin, ok=admin)
    assert "check" in _fails(migrated, grant, **params, staff=other, by=admin, ok=other)
    assert "check" in _fails(  # a role outside the eight of 19.3.2 is refused too
        migrated,
        grant.replace("'super_admin'", "'finance_operator'"),
        **params,
        staff=other,
        by=admin,
        ok=None,
    )


def test_an_approval_is_decided_by_someone_else_and_pending_once(migrated: Connection) -> None:
    asker, other = _staff(migrated, "a@hangmu.test"), _staff(migrated, "b@hangmu.test")
    insert = (
        "INSERT INTO approvals (id, type, target_type, target_id, payload, payload_hash,"
        " requested_by, requested_at, reason_code, status, decided_by, expires_at)"
        " VALUES (:id, 'config_change', 'config', 'modr.premod.max_pending_hours', '{}', '\\x00',"
        " :by, :now, 'tuning', :status, :decided, :until)"
    )
    params = {"by": asker, "now": NOW, "until": NOW + timedelta(hours=24)}
    selfish = _fails(migrated, insert, **params, id=uuid4(), status="applied", decided=asker)
    assert "check" in selfish  # A1
    migrated.execute(text(insert), {**params, "id": uuid4(), "status": "pending", "decided": None})
    twice = _fails(migrated, insert, **params, id=uuid4(), status="pending", decided=None)
    assert "uq_approval_pending" in twice  # A7
    migrated.execute(
        text(insert), {**params, "id": uuid4(), "status": "rejected", "decided": other}
    )


def test_config_changes_are_append_only(migrated: Connection) -> None:
    migrated.execute(
        text(
            "INSERT INTO config_changes (id, key, new_value, from_version, to_version,"
            " change_approval, requested_by, reason_code, applied_at)"
            " VALUES (:id, 'ui.feed.card.collapsed_lines', '9', 1, 2, 'single', :by, 'tuning',"
            " :now)"
        ),
        {"id": uuid4(), "by": uuid4(), "now": NOW},
    )
    for sql in ("UPDATE config_changes SET reason_code = 'x'", "DELETE FROM config_changes"):
        assert "append-only" in _fails(migrated, sql)
    migrated.execute(text("SET ROLE hangmu_app"))
    assert "permission denied" in _fails(migrated, "TRUNCATE config_changes")
    migrated.execute(text("RESET ROLE"))


def test_there_is_one_break_glass_account(migrated: Connection) -> None:
    insert = (
        "INSERT INTO staff_users (id, email_normalized, display_name, status, is_break_glass,"
        " created_at) VALUES (:id, :email, 'Break-glass', 'sealed', true, :now)"
    )
    migrated.execute(text(insert), {"id": uuid4(), "email": "vault@hangmu.test", "now": NOW})
    second = _fails(migrated, insert, id=uuid4(), email="vault2@hangmu.test", now=NOW)
    assert "ux_staff_users_break_glass" in second  # S14
