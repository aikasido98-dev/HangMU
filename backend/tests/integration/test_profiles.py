"""AUTH-03 and nickname changes on PostgreSQL (spec 10 HM-AUTH-009, §10.4; 11 HM-PROF-105–107,
AC-PROF-13, AC-PROF-15; DEC-061)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.errors import AppError
from app.core.settings import Settings
from app.modules.auth.otp import AuthDeps
from app.modules.privacy.consents import ConsentChange, ConsentService
from app.modules.profile.service import ProfileChange, ProfileService

from .conftest import alembic
from .test_consents import AUTH_09, add_document

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 17, 9, 0, tzinfo=UTC)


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

    async def account(band: str = "18_plus", *, consented: bool = True) -> UUID:
        """A pending account that finished AUTH-08 (and AUTH-09 when ``consented``)."""
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text(
                    "INSERT INTO users (id, age_band, birth_date_enc, created_at)"
                    " VALUES (:i, :b, 'sealed', :t)"
                ),
                {"i": user, "b": band, "t": T0},
            )
        for consent, version in AUTH_09 if consented else ():
            await consents.change(user, ConsentChange(consent, "grant", version))
        return user

    async def member(nickname: str) -> UUID:
        user = await account()
        await profiles.update(user, 0, ProfileChange(nickname))
        return user

    profiles = ProfileService(deps)
    yield SimpleNamespace(
        db=db, clock=clock, profiles=profiles, consents=consents, account=account, member=member
    )
    await db.dispose()


async def refused(call: Any) -> AppError:
    with pytest.raises(AppError) as failed:
        await call
    return failed.value


@pytest.mark.anyio
async def test_hm_auth_009_the_nickname_ends_onboarding_and_activates(
    env: SimpleNamespace,
) -> None:
    early = await env.account(consented=False)
    assert (await env.profiles.me(early)).next_step == "consents"
    error = await refused(env.profiles.update(early, 0, ProfileChange("Quy.Do")))
    assert error.code == "STATE_TRANSITION_INVALID"
    child = await env.account("13_15", consented=False)
    assert (await env.profiles.me(child)).next_step == "guardian"
    assert (await refused(env.profiles.update(child, 0, ProfileChange("Be.Na")))).status == 409

    user = await env.account()
    before = await env.profiles.me(user)
    assert (before.status, before.version, before.next_step) == (
        "pending_verification",
        0,
        "nickname",
    )
    assert (await refused(env.profiles.update(user, 0, ProfileChange()))).details == {
        "fields": [{"field": "nickname", "code": "REQUIRED"}]
    }
    me = await env.profiles.update(user, 0, ProfileChange(" Quy\u200b.Do "))
    assert (me.status, me.nickname, me.version, me.next_step) == ("active", "Quy.Do", 1, "none")
    assert me.avatar_preset is not None and me.avatar_preset.startswith("avatar-")
    async with env.db.transaction() as session:
        audit = (await session.execute(text("SELECT action, actor_id FROM audit_logs"))).all()
        events = (
            await session.execute(text("SELECT event_type, dedupe_key FROM outbox_events"))
        ).all()
    assert [tuple(row) for row in audit] == [("auth.activated", user)]
    assert [tuple(row) for row in events] == [("user.registered", f"user.registered:{user}")]
    stale = await refused(env.profiles.update(user, 0, ProfileChange(avatar_preset="avatar-02")))
    assert (stale.code, stale.details) == ("PRECONDITION_FAILED", {"current_version": 1})


@pytest.mark.anyio
async def test_ac_prof_13_names_clash_after_normalising(env: SimpleNamespace) -> None:
    await env.member("Quy.Do")
    other = await env.account()
    for clash in ("QUY.DO", "Quỷ.Đỏ", "Admin", "Báo.MU"):
        assert not await env.profiles.available(other, clash)
        error = await refused(env.profiles.update(other, 0, ProfileChange(clash)))
        assert (error.code, int(error.status)) == ("NICKNAME_UNAVAILABLE", 409)
    assert not await env.profiles.available(other, "ab")
    bad = await refused(env.profiles.update(other, 0, ProfileChange("quy do")))
    assert bad.details == {"fields": [{"field": "nickname", "code": "INVALID"}]}
    assert await env.profiles.available(other, "quy_do")
    assert (await env.profiles.update(other, 0, ProfileChange("quy_do"))).nickname == "quy_do"


@pytest.mark.anyio
async def test_ac_prof_15_hm_prof_107_one_change_a_month_and_the_old_name_is_held(
    env: SimpleNamespace,
) -> None:
    user = await env.member("Alpha.One")
    other = await env.account()
    changed = await env.profiles.update(user, 1, ProfileChange("Beta.Two"))  # first change
    assert (changed.nickname, changed.version) == ("Beta.Two", 2)
    assert not await env.profiles.available(other, "alpha.one")  # held for its owner
    env.clock.advance(timedelta(days=1))
    too_soon = await refused(env.profiles.update(user, 2, ProfileChange("Gamma.Three")))
    assert (too_soon.code, int(too_soon.status)) == ("NICKNAME_CHANGE_TOO_SOON", 429)
    assert too_soon.details == {"next_change_at": (T0 + timedelta(days=30)).isoformat()}
    assert too_soon.headers == {"Retry-After": str(29 * 24 * 3600)}
    avatar = await env.profiles.update(user, 2, ProfileChange(avatar_preset="avatar-07"))
    assert (avatar.nickname, avatar.avatar_preset, avatar.version) == ("Beta.Two", "avatar-07", 3)
    env.clock.advance(timedelta(days=29))
    back = await env.profiles.update(user, 3, ProfileChange("ALPHA.one"))  # the owner takes it back
    assert back.nickname == "ALPHA.one"
    assert not await env.profiles.available(other, "beta.two")
    env.clock.advance(timedelta(days=31))
    assert await env.profiles.available(other, "beta.two")  # the hold is over
