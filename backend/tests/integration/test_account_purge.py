"""Pending accounts are purged after ``auth.unverified_purge_hours``, OTP challenges after 24 hours
(spec 10 §10.3 mục 10, §10.7, TC-AUTH-012; 20.3.4; ASM-396)."""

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
from app.modules.auth.purge import AccountPurge
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.privacy.consents import ConsentChange, ConsentService
from app.modules.profile.service import ProfileChange, ProfileService

from .conftest import alembic
from .test_consents import AUTH_09, add_document

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 18, 9, 0, tzinfo=UTC)
PURGE_AFTER = timedelta(hours=int(REGISTRY.value("auth.unverified_purge_hours")))
LEFT_BEHIND = {  # rows an account leaves in each table, by the column that names it
    "users": "SELECT count(*) FROM users WHERE id = :u",
    "sessions": "SELECT count(*) FROM sessions WHERE user_id = :u",
    "refresh_tokens": "SELECT count(*) FROM refresh_tokens r JOIN sessions s"
    " ON s.id = r.session_id WHERE s.user_id = :u",
    "user_consents": "SELECT count(*) FROM user_consents WHERE user_id = :u",
    "legal.login_events": "SELECT count(*) FROM legal.login_events WHERE user_id = :u",
}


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
    consents = ConsentService(db, clock)
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    await add_document(db, "terms", (1, 1), T0 - timedelta(days=1))

    async def signed_up() -> UUID:
        """Verified OTP, signed in, passed AUTH-08 and AUTH-09, no nickname yet."""
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text(
                    "INSERT INTO users (id, phone_e164, age_band, birth_date_enc, created_at)"
                    " VALUES (:i, :p, '18_plus', 'sealed', :t)"
                ),
                {"i": user, "p": f"+8490{user.int % 10**7:07d}", "t": clock.now()},
            )
            login = Login(user, "pending", uuid4(), Device("android", "1.4.0"), "203.0.113.7")
            await SessionService(deps).create(session, login)
        for consent, version in AUTH_09:
            await consents.change(user, ConsentChange(consent, "grant", version))
        return user

    async def left(user: UUID) -> dict[str, int]:
        async with db.transaction() as session:
            return {
                table: int((await session.execute(text(sql), {"u": user})).scalar_one())
                for table, sql in LEFT_BEHIND.items()
            }

    yield SimpleNamespace(
        db=db,
        clock=clock,
        purge=AccountPurge(db, clock, config),
        profiles=ProfileService(deps),
        signed_up=signed_up,
        left=left,
    )
    await db.dispose()


@pytest.mark.anyio
async def test_tc_auth_012_a_pending_account_is_gone_after_72_hours(env: SimpleNamespace) -> None:
    stale, member = await env.signed_up(), await env.signed_up()
    await env.profiles.update(member, 0, ProfileChange("Quy.Do"))
    env.clock.advance(PURGE_AFTER - timedelta(seconds=1))
    fresh = await env.signed_up()
    assert await env.purge.pending_accounts() == 0
    env.clock.advance(timedelta(seconds=2))
    assert await env.purge.pending_accounts() == 1
    kept = {"users": 1, "sessions": 1, "refresh_tokens": 1, "user_consents": 3}
    assert await env.left(stale) == dict.fromkeys(kept, 0) | {"legal.login_events": 1}
    assert await env.left(member) == kept | {"legal.login_events": 1}
    assert await env.left(fresh) == kept | {"legal.login_events": 1}
    assert await env.purge.pending_accounts() == 0


@pytest.mark.anyio
async def test_otp_challenges_are_deleted_after_24_hours(env: SimpleNamespace) -> None:
    ages = {uuid7(): timedelta(hours=24, seconds=1), uuid7(): timedelta(hours=23)}
    async with env.db.transaction() as session:
        for challenge, age in ages.items():
            await session.execute(
                text(
                    "INSERT INTO otp_challenges (id, phone_hash, purpose, code_hmac,"
                    " installation_id, expires_at, created_at)"
                    " VALUES (:i, 'h', 'login', 'c', :d, :t, :t)"
                ),
                {"i": challenge, "d": uuid4(), "t": T0 - age},
            )
    assert await env.purge.otp_challenges() == 1
    async with env.db.transaction() as session:
        left = (await session.execute(text("SELECT id FROM otp_challenges"))).scalars().all()
    assert left == [challenge]
