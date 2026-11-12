"""Auth tables of migration 0003 (spec 10 §10.7, 22.13, 20 legal store; DEC-060)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import uuid7

import pytest
from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import DBAPIError

from .conftest import alembic

AT = datetime(2026, 11, 12, tzinfo=UTC)
PHONE = "+84900000001"  # fictional


@pytest.fixture
def db(fresh_database: str) -> Iterator[Connection]:
    alembic(fresh_database, "upgrade", "head")
    engine = create_engine(fresh_database)
    with engine.connect() as conn:
        yield conn
    engine.dispose()


def add_user(conn: Connection, phone: str | None, status: str = "active") -> object:
    user_id = uuid7()
    conn.execute(
        text("INSERT INTO users (id, phone_e164, status, created_at) VALUES (:i, :p, :s, :at)"),
        {"i": user_id, "p": phone, "s": status, "at": AT},
    )
    return user_id


def fails(conn: Connection, statement: str, **params: object) -> str:
    savepoint = conn.begin_nested()
    with pytest.raises(DBAPIError) as caught:
        conn.execute(text(statement), params)
    savepoint.rollback()
    return str(caught.value.orig)


def test_a_phone_belongs_to_one_live_account(db: Connection) -> None:
    first = add_user(db, PHONE)
    insert = "INSERT INTO users (id, phone_e164, created_at) VALUES (:i, :p, :at)"
    assert "uq_users_phone" in fails(db, insert, i=uuid7(), p=PHONE, at=AT)
    db.execute(text("UPDATE users SET status = 'deleted' WHERE id = :i"), {"i": first})
    add_user(db, PHONE)  # a deleted account releases the number (10.4)
    add_user(db, None, "pending_verification")  # children sign in with a parent's number (22.13)
    add_user(db, None, "pending_verification")


def test_columns_only_take_the_values_of_the_spec(db: Connection) -> None:
    insert = "INSERT INTO users (id, phone_e164, created_at) VALUES (:i, :p, :at)"
    assert "users_phone_e164_check" in fails(db, insert, i=uuid7(), p="0912345678", at=AT)
    user = add_user(db, PHONE)
    assert "check" in fails(db, "UPDATE users SET age_band = 'adult' WHERE id = :i", i=user)
    session = (
        "INSERT INTO sessions (id, user_id, installation_id, platform, app_version, scope,"
        " created_at, last_seen_at, absolute_expires_at, revoked_at, revoke_reason)"
        " VALUES (:i, :u, :i, 'android', '1.0.0', :scope, :at, :at, :at, :revoked, :reason)"
    )
    common = {"i": uuid7(), "u": user, "at": AT}
    assert "ck_sessions_revoked" in fails(
        db, session, **common, scope="user", revoked=AT, reason=None
    )
    assert "check" in fails(db, session, **common, scope="admin", revoked=None, reason=None)


def test_the_login_log_is_write_only_for_the_app(db: Connection) -> None:
    db.execute(text("SET ROLE hangmu_app"))
    db.execute(
        text(
            "INSERT INTO legal.login_events (id, user_id, event, ip, occurred_at)"
            " VALUES (:i, :u, 'login', '203.0.113.7', :at)"
        ),
        {"i": uuid7(), "u": uuid7(), "at": AT},
    )
    assert "permission denied" in fails(db, "SELECT count(*) FROM legal.login_events")
    db.execute(text("RESET ROLE"))
    assert "append-only" in fails(db, "UPDATE legal.login_events SET event = 'logout'")
