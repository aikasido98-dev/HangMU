"""Consent and legal document endpoints (spec 20 §20.6, AUTH-09, HM-LEGAL-008, HM-PRIV-512)."""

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
from app.modules.privacy.consents import ConsentService

from .conftest import alembic
from .test_consents import add_document

T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)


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
    app.state.consents = ConsentService(db, clock)
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    await add_document(db, "terms", (1, 1), T0 - timedelta(days=1))
    await add_document(db, "terms", (2, 0), T0 + timedelta(days=7))  # not yet in force

    async def bearer(age_band: str) -> tuple[Any, dict[str, str]]:
        """A pending account that finished AUTH-08 with this age band."""
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text("INSERT INTO users (id, age_band, created_at) VALUES (:i, :b, :t)"),
                {"i": user, "b": age_band, "t": T0},
            )
            login = Login(user, "pending", uuid4(), Device("android", "1.4.0"), None)
            issued = await SessionService(deps).create(session, login)
        token = tokens.issue(user, issued.session_id, "pending", age_band)[0]
        return user, {"Authorization": f"Bearer {token}"}

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api/api/v1") as client:
        yield SimpleNamespace(client=client, db=db, bearer=bearer)
    await db.dispose()


@pytest.mark.anyio
async def test_the_documents_in_force_are_public(api: SimpleNamespace) -> None:
    response = await api.client.get("/legal/documents/current")
    assert response.status_code == 200
    documents = response.json()["data"]
    assert [(d["doc_type"], d["version"]) for d in documents] == [
        ("community_standards", "1.0"),
        ("privacy", "1.0"),
        ("terms", "1.1"),
    ]
    assert documents[2]["content_md"].startswith("# terms")
    assert documents[2]["hash"] == "hash-terms-(1, 1)"


@pytest.mark.anyio
async def test_auth_09_grants_name_the_version_read_and_keep_the_evidence(
    api: SimpleNamespace,
) -> None:
    user, auth = await api.bearer("18_plus")
    stale = await api.client.put(
        "/me/consents/terms", json={"action": "grant", "document_version": "1.0"}, headers=auth
    )
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "PRIV_DOCUMENT_OUTDATED"
    assert stale.json()["error"]["details"] == {"current_version": "1.1"}
    evidence = auth | {"X-App-Version": "1.4.0", "Accept-Language": "vi-VN,vi;q=0.9"}
    granted = await api.client.put(
        "/me/consents/terms",
        json={"action": "grant", "document_version": "1.1", "surface": "AUTH-09"},
        headers=evidence,
    )
    assert granted.status_code == 204
    analytics = {"action": "grant", "surface": "AUTH-09"}
    odd = auth | {"X-App-Version": "<b>1.4</b>", "Accept-Language": ""}
    assert (await api.client.put("/me/consents/analytics", json=analytics, headers=odd)).is_success
    withdraw = {"action": "withdraw", "surface": "PRIV-03"}
    assert (await api.client.put("/me/consents/analytics", json=withdraw, headers=auth)).is_success

    mine = (await api.client.get("/me/consents", headers=auth)).json()["data"]
    state = {row["type"]: (row["granted"], row["document_version"]) for row in mine}
    assert state == {"terms": (True, "1.1"), "analytics": (False, None)}
    async with api.db.transaction() as session:
        log = (
            await session.execute(
                text(
                    "SELECT consent_type, action, document_hash, surface, app_version, locale"
                    " FROM user_consents WHERE user_id = :u ORDER BY occurred_at, id"
                ),
                {"u": user},
            )
        ).all()
    assert [tuple(row) for row in log] == [
        ("terms", "grant", "hash-terms-(1, 1)", "AUTH-09", "1.4.0", "vi-VN"),
        ("analytics", "grant", None, "AUTH-09", None, None),  # not a version, no language
        ("analytics", "withdraw", None, "PRIV-03", None, None),
    ]


@pytest.mark.anyio
async def test_under_16_strangers_and_bad_requests_change_nothing(api: SimpleNamespace) -> None:
    _, auth = await api.bearer("13_15")
    body = {"action": "grant", "document_version": "1.1"}
    refused = await api.client.put("/me/consents/terms", json=body, headers=auth)
    assert (refused.status_code, refused.json()["error"]["code"]) == (403, "MINR_AGE_RESTRICTED")
    anonymous = await api.client.put("/me/consents/terms", json=body)
    assert (anonymous.status_code, anonymous.json()["error"]["code"]) == (401, "AUTH_REQUIRED")
    _, adult = await api.bearer("18_plus")
    unknown = await api.client.put("/me/consents/marketing", json=body, headers=adult)
    assert (unknown.status_code, unknown.json()["error"]["code"]) == (404, "NOT_FOUND")
    for bad in (
        {"action": "grant", "document_version": "1"},
        {"action": "accept"},
        {"action": "grant", "surface": "home"},
        {"action": "grant", "ip": "203.0.113.9"},
    ):
        invalid = await api.client.put("/me/consents/analytics", json=bad, headers=adult)
        assert (invalid.status_code, invalid.json()["error"]["code"]) == (422, "VALIDATION_FAILED")
    async with api.db.transaction() as session:
        count = (await session.execute(text("SELECT count(*) FROM user_consents"))).scalar_one()
    assert count == 0
    assert (await api.client.get("/me/consents", headers=auth)).json() == {"data": []}
