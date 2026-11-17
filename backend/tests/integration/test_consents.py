"""Consent log and current legal documents (spec 20 §20.3.1, §20.3.2, HM-LEGAL-008)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid7

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.core.clock import FrozenClock
from app.core.db import Database
from app.core.errors import AppError
from app.modules.privacy.consents import ConsentChange, ConsentService

from .conftest import alembic

T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)
AUTH_09 = (("terms", "1.1"), ("community_standards", "1.0"), ("privacy_notice", "1.0"))


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


async def add_document(db: Database, doc_type: str, version: tuple[int, int], at: datetime) -> None:
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO legal_documents (id, doc_type, version_major, version_minor,"
                " content_md, content_hash, effective_at, created_at)"
                " VALUES (:i, :t, :ma, :mi, :c, :h, :at, :at)"
            ),
            {
                "i": uuid7(),
                "t": doc_type,
                "ma": version[0],
                "mi": version[1],
                "c": f"# {doc_type} {version} (văn bản giả lập)",
                "h": f"hash-{doc_type}-{version}",
                "at": at,
            },
        )


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db = Database(fresh_database)
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    await add_document(db, "terms", (1, 1), T0 - timedelta(days=1))
    await add_document(db, "terms", (2, 0), T0 + timedelta(days=7))  # not yet in force
    adult, child = uuid7(), uuid7()
    async with db.transaction() as session:
        for user, band in ((adult, "18_plus"), (child, "13_15")):
            await session.execute(
                text("INSERT INTO users (id, age_band, created_at) VALUES (:i, :b, :t)"),
                {"i": user, "b": band, "t": T0},
            )
    service = ConsentService(db, FrozenClock(T0))
    yield SimpleNamespace(db=db, service=service, adult=adult, child=child)
    await db.dispose()


async def refused(call: Any) -> AppError:
    with pytest.raises(AppError) as failed:
        await call
    return failed.value


@pytest.mark.anyio
async def test_the_current_document_is_the_latest_one_in_force(env: SimpleNamespace) -> None:
    documents = await env.service.documents()
    assert {k: d.version for k, d in documents.items()} == {
        "terms": "1.1",
        "community_standards": "1.0",
        "privacy": "1.0",
    }


@pytest.mark.anyio
async def test_auth_09_grants_need_the_current_version(env: SimpleNamespace) -> None:
    stale = await refused(env.service.change(env.adult, ConsentChange("terms", "grant", "1.0")))
    assert (stale.code, stale.details) == ("PRIV_DOCUMENT_OUTDATED", {"current_version": "1.1"})
    for consent, version in AUTH_09:
        await env.service.change(env.adult, ConsentChange(consent, "grant", version, "AUTH-09"))
    await env.service.change(env.adult, ConsentChange("analytics", "grant", None, "AUTH-09"))
    async with env.db.transaction() as session:
        assert await env.service.has_required(session, env.adult)
        (row,) = (
            await session.execute(
                text("SELECT document_hash FROM user_consents WHERE consent_type = 'terms'")
            )
        ).all()
    assert row.document_hash == "hash-terms-(1, 1)"
    await env.service.change(env.adult, ConsentChange("terms", "withdraw", "0.9"))
    await env.service.change(env.adult, ConsentChange("analytics", "withdraw", "9.9"))
    async with env.db.transaction() as session:
        assert not await env.service.has_required(session, env.adult)
        latest = await env.service.latest(session, env.adult)
        (withdrawn,) = (
            await session.execute(
                text(
                    "SELECT document_version, document_hash FROM user_consents"
                    " WHERE consent_type = 'terms' AND action = 'withdraw'"
                )
            )
        ).all()
    # the server's current version is recorded, never the one the client sent
    assert tuple(withdrawn) == ("1.1", "hash-terms-(1, 1)")
    assert latest["analytics"].document_version is None


@pytest.mark.anyio
async def test_hm_priv_512_a_new_major_version_asks_again(env: SimpleNamespace) -> None:
    for consent, version in AUTH_09:
        await env.service.change(env.adult, ConsentChange(consent, "grant", version))
    await add_document(env.db, "privacy", (1, 1), T0 - timedelta(hours=1))  # wording only
    async with env.db.transaction() as session:
        assert await env.service.has_required(session, env.adult)
    later = ConsentService(env.db, FrozenClock(T0 + timedelta(days=8)))  # terms 2.0 in force
    async with env.db.transaction() as session:
        assert not await later.has_required(session, env.adult)
    await later.change(env.adult, ConsentChange("terms", "grant", "2.0", "LEGAL-03"))
    async with env.db.transaction() as session:
        assert await later.has_required(session, env.adult)


@pytest.mark.anyio
async def test_under_16_a_guardian_consents_instead(env: SimpleNamespace) -> None:
    for action, version in (("grant", "1.1"), ("withdraw", None)):
        change = ConsentChange("terms", action, version)
        error = await refused(env.service.change(env.child, change))
        assert (error.code, int(error.status)) == ("MINR_AGE_RESTRICTED", 403)
    unknown = await refused(
        env.service.change(env.adult, ConsentChange("marketing", "grant", None))
    )
    assert unknown.code == "NOT_FOUND"


@pytest.mark.anyio
async def test_a_published_text_never_changes(env: SimpleNamespace) -> None:
    with pytest.raises(DBAPIError, match="permission denied"):
        async with env.db.transaction() as session:
            await session.execute(text("SET LOCAL ROLE hangmu_app"))
            await session.execute(text("UPDATE legal_documents SET content_md = 'sửa lén'"))


@pytest.mark.anyio
async def test_the_consent_log_is_never_edited(env: SimpleNamespace) -> None:
    await env.service.change(env.adult, ConsentChange("analytics", "grant", None))
    with pytest.raises(DBAPIError, match="append-only"):
        async with env.db.transaction() as session:
            await session.execute(text("UPDATE user_consents SET action = 'withdraw'"))
