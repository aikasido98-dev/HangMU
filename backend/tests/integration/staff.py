"""Staff written straight to PostgreSQL and a client that calls /api/v1/admin the way the BFF
does (slice 03 tests; spec 19 §19.3.1, DEC-067 item 3). Names are fictional."""

from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import httpx2
from pydantic import SecretStr
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.settings import Settings
from app.main import create_app

from .conftest import alembic

T0 = datetime(2026, 11, 27, 2, 0, tzinfo=UTC)  # 09:00 in Viet Nam
BFF_KEY = "bff-key-of-the-tests"
INSIDE = "127.0.0.1"  # adm.network.allowlist of ci


async def admin_world(database_url: str, redis: Any = None) -> AsyncIterator[SimpleNamespace]:
    alembic(database_url, "upgrade", "head")
    clock = FrozenClock(T0)
    settings = Settings(app_env="ci", database_url=database_url, admin_bff_key=SecretStr(BFF_KEY))
    app = create_app(settings, clock=clock, redis=redis)
    await app.state.config.start()
    db = app.state.database

    async def sql(statement: str, **params: Any) -> Any:
        async with db.transaction() as session:
            return await session.execute(text(statement), params)

    async def staff(*roles: str, status: str = "active") -> UUID:
        person = uuid4()
        await sql(
            "INSERT INTO staff_users (id, email_normalized, display_name, status, created_at)"
            " VALUES (:i, :e, :n, :s, :t)",
            i=person,
            e=f"{person.hex[:12]}@hangmu.test",
            n=f"Nhân sự {person.hex[:4]}",
            s=status,
            t=T0,
        )
        for role in roles:
            await grant(person, role)
        return person

    granter: list[UUID] = []  # the person who grants roles in tests, made on first use

    async def grant(person: UUID, role: str) -> UUID:
        if not granter:
            granter.append(uuid4())
            await sql(
                "INSERT INTO staff_users (id, email_normalized, display_name, status, created_at)"
                " VALUES (:i, 'granter@hangmu.test', 'Người cấp quyền', 'active', :t)",
                i=granter[0],
                t=T0,
            )
        assignment = uuid4()
        await sql(
            "INSERT INTO staff_role_assignments (id, staff_id, role_code, granted_by, granted_at)"
            " VALUES (:i, :s, :r, :g, :t)",
            i=assignment,
            s=person,
            r=role,
            g=granter[0],
            t=clock.now(),
        )
        return assignment

    async def session_of(person: UUID) -> str:
        async with db.transaction() as session:
            _, token, _ = await app.state.staff_sessions.open(session, person, INSIDE, "test")
        return token

    def headers(
        token: str | None = None, *, key: str = BFF_KEY, ip: str = INSIDE, browser: str = "b1"
    ) -> dict[str, str]:
        sent = {"X-Hm-Bff-Key": key, "X-Hm-Client-Ip": ip, "X-Hm-Client-Id": browser}
        if token is not None:
            sent["Authorization"] = f"Staff {token}"
        return sent

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test/api/v1") as client:
        yield SimpleNamespace(
            app=app,
            client=client,
            clock=clock,
            db=db,
            sql=sql,
            staff=staff,
            grant=grant,
            session_of=session_of,
            headers=headers,
        )
    await db.dispose()
