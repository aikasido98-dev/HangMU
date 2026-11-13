"""Sessions, refresh tokens and the login log (spec 10 §10.3 mục 2, 4, 7; §10.4; TC-AUTH-009)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4, uuid7

import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.settings import Settings
from app.modules.auth.otp import AuthDeps
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import refresh_token_hash

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)
PHONE = Device("android", "1.0.0", "Pixel 9", "16")


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db, clock, source = Database(fresh_database), FrozenClock(T0), MemoryConfigSource()
    config = ConfigService(REGISTRY, source, clock)
    await config.start()
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), config, clock)
    user = uuid7()
    async with db.transaction() as session:
        await session.execute(
            text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
            {"i": user, "t": T0},
        )
    yield SimpleNamespace(
        db=db, clock=clock, source=source, config=config, user=user, sessions=SessionService(deps)
    )
    await db.dispose()


async def login(env: SimpleNamespace, installation: UUID | None = None) -> Any:
    request = Login(env.user, "user", installation or uuid4(), PHONE, "203.0.113.7")
    async with env.db.transaction() as session:
        return await env.sessions.create(session, request)


async def rows(env: SimpleNamespace, sql: str) -> list[Any]:
    async with env.db.transaction() as session:
        return list((await session.execute(text(sql))).all())


@pytest.mark.anyio
async def test_a_session_keeps_only_the_token_hash_and_logs_the_login(env: SimpleNamespace) -> None:
    installation = uuid4()
    first = await login(env, installation)
    second = await login(env, installation)
    assert (first.new_installation, second.new_installation) == (True, False)
    (stored,) = await rows(
        env, f"SELECT * FROM refresh_tokens WHERE session_id = '{first.session_id}'"
    )
    assert stored.token_hash == refresh_token_hash(first.refresh_token)
    assert first.refresh_token not in str(stored._mapping)
    assert first.refresh_expires_at == T0 + timedelta(days=30)
    (session,) = await rows(env, f"SELECT * FROM sessions WHERE id = '{first.session_id}'")
    assert session.absolute_expires_at == T0 + timedelta(days=90)
    logins = await rows(env, "SELECT event, host(ip) AS ip FROM legal.login_events")
    assert [(r.event, r.ip) for r in logins] == [("login", "203.0.113.7")] * 2
    events = await rows(
        env, "SELECT payload FROM outbox_events WHERE event_type = 'session.created'"
    )
    assert sorted(e.payload["new_installation"] for e in events) == [False, True]


@pytest.mark.anyio
async def test_tc_auth_009_the_eleventh_session_revokes_the_least_recently_used(
    env: SimpleNamespace,
) -> None:
    created = []
    for _ in range(11):
        created.append(await login(env))
        env.clock.advance(timedelta(minutes=1))
    revoked = await rows(env, "SELECT id, revoke_reason FROM sessions WHERE revoked_at IS NOT NULL")
    assert [(r.id, r.revoke_reason) for r in revoked] == [(created[0].session_id, "session_limit")]
    audit = await rows(env, "SELECT action, target_id, reason_code FROM audit_logs")
    assert [(a.action, a.reason_code) for a in audit] == [("auth.session_revoked", "session_limit")]
    assert audit[0].target_id == str(created[0].session_id)
    outbox = await rows(
        env, "SELECT payload FROM outbox_events WHERE event_type = 'session.revoked'"
    )
    assert [o.payload["reason"] for o in outbox] == ["session_limit"]


@pytest.mark.anyio
async def test_a_refresh_token_never_outlives_its_session(env: SimpleNamespace) -> None:
    env.source.values["auth.session.absolute_ttl_days"] = 20
    await env.config.refresh()
    issued = await login(env)
    assert issued.refresh_expires_at == T0 + timedelta(days=20)


@pytest.mark.anyio
async def test_revoking_twice_changes_nothing_the_second_time(env: SimpleNamespace) -> None:
    issued = await login(env)
    for expected in (1, 0):
        async with env.db.transaction() as session:
            count = await env.sessions.revoke(session, [issued.session_id], "logout")
        assert count == expected
