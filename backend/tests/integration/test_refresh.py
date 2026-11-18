"""Refresh rotation, grace window and reuse detection (spec 10 §10.3 mục 2, §10.4, AC-AUTH-12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import jwt
import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.errors import AppError
from app.core.settings import Settings
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps
from app.modules.auth.refresh import RefreshService
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import TokenSigner, signing_keys

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db, clock = Database(fresh_database), FrozenClock(T0)
    config = ConfigService(REGISTRY, MemoryConfigSource(), clock)
    await config.start()
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), config, clock)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    user, sessions = uuid7(), SessionService(deps)
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO users (id, status, created_at) VALUES (:i, 'pending_verification', :t)"
            ),
            {"i": user, "t": T0},
        )
        issued = [
            await sessions.create(
                session, Login(user, "pending", uuid4(), Device("ios", "1.0"), None)
            )
            for _ in range(2)
        ]
    service = RefreshService(deps, tokens, Guard(deps, tokens, None))
    yield SimpleNamespace(db=db, clock=clock, user=user, issued=issued, service=service)
    await db.dispose()


async def rows(env: SimpleNamespace, sql: str) -> list[Any]:
    async with env.db.transaction() as session:
        return list((await session.execute(text(sql))).all())


async def refused(env: SimpleNamespace, token: str) -> str:
    with pytest.raises(AppError) as failed:
        await env.service.refresh(token, "203.0.113.7")
    return str(failed.value.code)


@pytest.mark.anyio
async def test_a_token_rotates_once_and_the_new_one_follows_the_account(
    env: SimpleNamespace,
) -> None:
    first = await env.service.refresh(env.issued[0].refresh_token, None)
    assert jwt.decode(first.access_token, options={"verify_signature": False})["scope"] == "pending"
    async with env.db.transaction() as session:
        await session.execute(
            text("UPDATE users SET status = 'active' WHERE id = :i"), {"i": env.user}
        )
    env.clock.advance(timedelta(minutes=5))
    second = await env.service.refresh(first.refresh_token, None)
    assert jwt.decode(second.access_token, options={"verify_signature": False})["scope"] == "user"
    (old,) = await rows(
        env,
        "SELECT grace_enc FROM refresh_tokens WHERE replaced_by IS NOT NULL"
        " AND used_at = (SELECT min(used_at) FROM refresh_tokens)",
    )
    assert old.grace_enc is None  # cleared once the next rotation happened


@pytest.mark.anyio
async def test_ac_auth_12_two_refreshes_within_the_grace_window_get_the_same_pair(
    env: SimpleNamespace,
) -> None:
    token = env.issued[0].refresh_token
    one, two = await asyncio.gather(
        env.service.refresh(token, None), env.service.refresh(token, None)
    )
    assert one == two
    env.clock.advance(timedelta(seconds=9))
    assert await env.service.refresh(token, None) == one


@pytest.mark.anyio
async def test_ac_auth_12_reuse_after_the_window_revokes_every_session(
    env: SimpleNamespace,
) -> None:
    token = env.issued[0].refresh_token
    await env.service.refresh(token, "203.0.113.7")
    env.clock.advance(timedelta(seconds=11))
    assert await refused(env, token) == "AUTH_REFRESH_REUSED"
    revoked = await rows(env, "SELECT revoke_reason FROM sessions")
    assert [r.revoke_reason for r in revoked] == ["refresh_reuse", "refresh_reuse"]
    audit = await rows(env, "SELECT action, result FROM audit_logs ORDER BY occurred_at, action")
    assert ("auth.refresh_reuse_detected", "denied") in [(a.action, a.result) for a in audit]
    events = await rows(env, "SELECT event FROM legal.login_events ORDER BY occurred_at")
    assert events[-1].event == "refresh_reuse"
    assert await refused(env, env.issued[1].refresh_token) == "AUTH_SESSION_REVOKED"


@pytest.mark.anyio
async def test_unknown_expired_and_dead_session_tokens_are_refused(env: SimpleNamespace) -> None:
    assert await refused(env, "made-up-token") == "AUTH_REFRESH_INVALID"
    env.clock.advance(timedelta(days=31))
    assert await refused(env, env.issued[0].refresh_token) == "AUTH_REFRESH_INVALID"
    env.clock.advance(timedelta(days=60))
    assert await refused(env, env.issued[1].refresh_token) == "AUTH_SESSION_REVOKED"  # 91 days


@pytest.mark.anyio
async def test_refreshing_never_answers_auth_13(env: SimpleNamespace) -> None:
    """A session waiting for the owner's answer keeps its scope (ASM-399)."""
    async with env.db.transaction() as session:
        await session.execute(
            text("UPDATE users SET status = 'active' WHERE id = :i"), {"i": env.user}
        )
        await session.execute(
            text("UPDATE sessions SET scope = 'pending.owner_check' WHERE id = :s"),
            {"s": env.issued[0].session_id},
        )
    pair = await env.service.refresh(env.issued[0].refresh_token, None)
    claims = jwt.decode(pair.access_token, options={"verify_signature": False})
    assert claims["scope"] == "pending.owner_check"
