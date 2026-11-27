"""GET /me, PATCH /me, GET /nicknames/availability (spec 10 AUTH-03, 11 §11.6; ASM-395)."""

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
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import TokenSigner, signing_keys
from app.modules.privacy.consents import ConsentChange, ConsentService
from app.modules.profile.service import ProfileService

from .conftest import alembic
from .test_consents import AUTH_09, add_document

T0 = datetime(2026, 11, 17, 9, 0, tzinfo=UTC)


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
    app.state.profiles = ProfileService(deps)
    consents = ConsentService(db, clock)
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    await add_document(db, "terms", (1, 1), T0 - timedelta(days=1))

    async def bearer(scope: str = "pending") -> dict[str, str]:
        """An adult that finished AUTH-08 and AUTH-09, signed in with this scope."""
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text(
                    "INSERT INTO users (id, age_band, birth_date_enc, created_at)"
                    " VALUES (:i, '18_plus', 'sealed', :t)"
                ),
                {"i": user, "t": T0},
            )
            login = Login(user, scope, uuid4(), Device("android", "1.4.0"), None)
            issued = await SessionService(deps).create(session, login)
        for consent, version in AUTH_09:
            await consents.change(user, ConsentChange(consent, "grant", version))
        token = tokens.issue(user, issued.session_id, scope, "18_plus")[0]
        return {"Authorization": f"Bearer {token}"}

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api/api/v1") as client:
        yield SimpleNamespace(client=client, bearer=bearer)
    await db.dispose()


@pytest.mark.anyio
async def test_auth_03_over_http_ends_onboarding(api: SimpleNamespace) -> None:
    auth = await api.bearer()
    before = await api.client.get("/me", headers=auth)
    assert (before.status_code, before.headers["ETag"]) == (200, '"v0"')
    assert before.json()["next_step"] == "nickname" and before.json()["nickname"] is None
    missing = await api.client.patch("/me", json={"nickname": "Quy.Do"}, headers=auth)
    assert (missing.status_code, missing.json()["error"]["code"]) == (428, "PRECONDITION_REQUIRED")
    done = await api.client.patch(
        "/me", json={"nickname": "Quy.Do"}, headers=auth | {"If-Match": '"v0"'}
    )
    assert (done.status_code, done.headers["ETag"]) == (200, '"v1"')
    body = done.json()
    assert body["counts"] == {"followers": 0, "following": 0, "posts": 0} and body["bio"] is None
    assert set(body["field_visibility"].values()) == {"public"}
    fields = {"bio": "Fan" + chr(10) + "lâu năm", "fan_since_year": 2001}
    patch = {"field_visibility": {"bio": "followers"}} | fields
    edited = await api.client.patch("/me", json=patch, headers=auth | {"If-Match": '"v1"'})
    assert edited.json()["field_visibility"]["bio"] == "followers"
    assert {key: edited.json()[key] for key in fields} == fields
    wrong = await api.client.patch(
        "/me", json={"field_visibility": {"bio": "friends"}}, headers=auth | {"If-Match": '"v2"'}
    )
    assert (wrong.status_code, wrong.json()["error"]["code"]) == (422, "VALIDATION_FAILED")
    assert (body["status"], body["nickname"], body["next_step"]) == ("active", "Quy.Do", "none")
    assert body["avatar_preset"].startswith("avatar-")
    again = await api.client.patch(
        "/me", json={"avatar_preset": "avatar-03"}, headers=auth | {"If-Match": '"v0"'}
    )
    assert (again.status_code, again.json()["error"]["details"]) == (412, {"current_version": 2})


@pytest.mark.anyio
async def test_availability_and_refusals_say_no_more_than_needed(api: SimpleNamespace) -> None:
    taken = await api.bearer()
    await api.client.patch("/me", json={"nickname": "Quy.Do"}, headers=taken | {"If-Match": '"v0"'})
    auth = await api.bearer()
    for nickname, available in (
        ("QUY.DO", False),
        ("Admin", False),
        ("ab", False),
        ("quy_do", True),
    ):
        answer = await api.client.get(
            "/nicknames/availability", params={"nickname": nickname}, headers=auth
        )
        assert answer.json() == {"available": available}
    assert (
        await api.client.get("/nicknames/availability", params={"nickname": "x"})
    ).status_code == 401
    write = auth | {"If-Match": '"v0"'}
    clash = await api.client.patch("/me", json={"nickname": "Quỷ.Đỏ"}, headers=write)
    assert (clash.status_code, clash.json()["error"]["code"]) == (409, "NICKNAME_UNAVAILABLE")
    short = await api.client.patch("/me", json={"nickname": "ab"}, headers=write)
    assert short.json()["error"]["details"] == {
        "fields": [{"field": "nickname", "code": "TOO_SHORT"}]
    }
    for bad in ({"photo": "me.jpg"}, {"avatar_preset": "my-photo"}, {"bio": "x" * 161}):
        refused = await api.client.patch("/me", json=bad | {"nickname": "quy_do"}, headers=write)
        assert (refused.status_code, refused.json()["error"]["code"]) == (422, "VALIDATION_FAILED")


@pytest.mark.anyio
async def test_a_suspended_account_reads_me_but_cannot_write(api: SimpleNamespace) -> None:
    auth = await api.bearer("limited.suspended")
    assert (await api.client.get("/me", headers=auth)).status_code == 200
    write = await api.client.patch(
        "/me", json={"nickname": "Quy.Do"}, headers=auth | {"If-Match": '"v0"'}
    )
    assert (write.status_code, write.json()["error"]["code"]) == (403, "SCOPE_INSUFFICIENT")


@pytest.mark.anyio
async def test_a_session_waiting_for_auth_13_only_reads_me(api: SimpleNamespace) -> None:
    auth = await api.bearer("pending.owner_check")
    me = await api.client.get("/me", headers=auth)
    assert (me.status_code, me.json()["next_step"]) == (200, "confirm_owner")
    assert set(me.json()) == {"nickname", "avatar_preset", "next_step"}  # no id, status, version
    assert "ETag" not in me.headers
    write = await api.client.patch(
        "/me", json={"nickname": "Quy.Do"}, headers=auth | {"If-Match": '"v0"'}
    )
    consent = await api.client.put(
        "/me/consents/analytics",
        json={"action": "grant", "document_version": "1.0", "surface": "AUTH-09"},
        headers=auth | {"Idempotency-Key": str(uuid4())},
    )
    assert [response.status_code for response in (write, consent)] == [403, 403]
