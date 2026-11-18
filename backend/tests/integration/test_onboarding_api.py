"""POST /me/onboarding/identity and GET /me/account (spec 10 AUTH-08, AUTH-10, HM-AUTH-010,
501–503, AC-AUTH-11; ASM-397)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import httpx2
import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.account import AccountService
from app.modules.auth.guard import Guard
from app.modules.auth.onboarding import OnboardingService
from app.modules.auth.otp import AuthDeps
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import TokenSigner, signing_keys

from .conftest import alembic

T0 = datetime(2026, 11, 13, 3, 0, tzinfo=UTC)  # 10:00 in Vietnam
NAME = "Trần Thị Hư Cấu"  # fictional
URL = "/api/v1/me/onboarding/identity"


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    app = create_app(Settings(app_env="ci", database_url=fresh_database))
    await app.state.config.start()
    clock, db = FrozenClock(T0), app.state.database
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), app.state.config, clock)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    app.state.guard = Guard(deps, tokens, None)
    app.state.identify = app.state.guard.identify
    app.state.onboarding = OnboardingService(deps)
    app.state.accounts = AccountService(deps)

    async def signed_in(user: Any, scope: str) -> str:
        async with db.transaction() as session:
            login = Login(user, scope, uuid4(), Device("ios", "1.0"), None)
            issued = await SessionService(deps).create(session, login)
        return tokens.issue(user, issued.session_id, scope, "unknown")[0]

    async def pending_token() -> tuple[Any, str]:
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text("INSERT INTO users (id, created_at) VALUES (:i, :t)"), {"i": user, "t": T0}
            )
        return user, await signed_in(user, "pending")

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client, db=db, keys=deps.keys, pending_token=pending_token, signed_in=signed_in
        )
    await db.dispose()


def send(api: SimpleNamespace, token: str, birth: str) -> Any:
    headers = {"Authorization": f"Bearer {token}", "Idempotency-Key": str(uuid4())}
    return api.client.post(URL, json={"full_name": NAME, "birth_date": birth}, headers=headers)


@pytest.mark.anyio
async def test_an_adult_moves_on_to_consents_and_the_identity_is_encrypted(
    api: SimpleNamespace,
) -> None:
    user, token = await api.pending_token()
    response = await send(api, token, "1990-05-17")
    assert (response.status_code, response.json()) == (200, {"next_step": "consents"})
    async with api.db.transaction() as session:
        row = (await session.execute(text("SELECT * FROM users WHERE id = :i"), {"i": user})).one()
    assert (row.age_band, row.age_band_source) == ("18_plus", "self_declared")
    assert NAME not in str(row._mapping) and "1990-05-17" not in str(row._mapping)
    assert api.keys.fields.decrypt(row.full_name_enc, context=f"users.full_name:{user}") == NAME
    again = await send(api, token, "1991-01-01")
    assert (again.status_code, again.json()["error"]["code"]) == (409, "STATE_TRANSITION_INVALID")


@pytest.mark.anyio
async def test_ac_auth_11_under_16_goes_to_the_guardian_flow(api: SimpleNamespace) -> None:
    _, almost = await api.pending_token()
    assert (await send(api, almost, "2010-11-14")).json() == {"next_step": "guardian"}
    _, sixteen = await api.pending_token()
    assert (await send(api, sixteen, "2010-11-13")).json() == {"next_step": "consents"}


@pytest.mark.anyio
async def test_future_dates_and_blank_names_are_refused_next_to_the_field(
    api: SimpleNamespace,
) -> None:
    _, token = await api.pending_token()
    future = await send(api, token, "2027-01-01")
    assert future.json()["error"]["details"] == {
        "fields": [{"field": "birth_date", "code": "INVALID"}]
    }
    headers = {"Authorization": f"Bearer {token}", "Idempotency-Key": str(uuid4())}
    blank = await api.client.post(
        URL, json={"full_name": "  ", "birth_date": "1990-01-01"}, headers=headers
    )
    assert blank.json()["error"]["details"] == {
        "fields": [{"field": "full_name", "code": "REQUIRED"}]
    }


@pytest.mark.anyio
async def test_auth_10_shows_the_number_and_birth_date_half_hidden(api: SimpleNamespace) -> None:
    user, pending = await api.pending_token()
    await send(api, pending, "1995-08-30")
    async with api.db.transaction() as session:
        await session.execute(
            text("UPDATE users SET phone_e164 = '+84912345678', status = 'active' WHERE id = :i"),
            {"i": user},
        )
    member = {"Authorization": f"Bearer {await api.signed_in(user, 'user')}"}
    account = await api.client.get("/api/v1/me/account", headers=member)
    assert account.json() == {
        "phone_masked": "+84 91* *** 678",
        "birth_date_masked": "**/**/1995",
        "status": "active",
        "deletion_scheduled_for": None,
    }
    early = await api.client.get(
        "/api/v1/me/account", headers={"Authorization": f"Bearer {pending}"}
    )
    assert (early.status_code, early.json()["error"]["code"]) == (403, "SCOPE_INSUFFICIENT")
