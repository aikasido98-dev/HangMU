"""Staff sessions and the guard of /api/v1/admin (spec 19 S1, S3, S4, S5, S8; HM-ADM-501, 502;
AC-ADM-04, AC-ADM-12; TC-ADM-004, TC-ADM-006; DEC-067 item 3)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any

import pytest
from sqlalchemy import text

from .staff import admin_world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in admin_world(fresh_database):
        yield env


def error(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


@pytest.mark.anyio
async def test_ac_adm_12_idle_15_minutes_or_8_hours_end_the_session(w: SimpleNamespace) -> None:
    person = await w.staff("moderator")
    token = await w.session_of(person)
    w.clock.advance(timedelta(minutes=14, seconds=59))
    assert (await w.client.get("/admin/me", headers=w.headers(token))).status_code == 200
    w.clock.advance(timedelta(minutes=15, seconds=1))  # idle since the last call
    assert error(await w.client.get("/admin/me", headers=w.headers(token))) == (
        401,
        "ADM_SESSION_EXPIRED",
    )
    busy = await w.session_of(person)
    for _ in range(47):  # a call every 10 minutes for 7 h 50 min
        w.clock.advance(timedelta(minutes=10))
        assert (await w.client.get("/admin/me", headers=w.headers(busy))).status_code == 200
    w.clock.advance(timedelta(minutes=10))  # 8 hours after it began, used or not
    assert error(await w.client.get("/admin/me", headers=w.headers(busy))) == (
        401,
        "ADM_SESSION_EXPIRED",
    )


@pytest.mark.anyio
async def test_ac_adm_04_app_tokens_and_staff_sessions_never_cross(w: SimpleNamespace) -> None:
    token = await w.session_of(await w.staff("super_admin"))
    app_token = w.headers() | {"Authorization": "Bearer an.app.token"}
    assert error(await w.client.get("/admin/me", headers=app_token)) == (401, "AUTH_REQUIRED")
    staff_on_app = await w.client.get("/me", headers={"Authorization": f"Staff {token}"})
    assert error(staff_on_app) == (401, "AUTH_REQUIRED")


@pytest.mark.anyio
async def test_s3_without_the_bff_key_or_outside_the_allowlist_the_portal_is_not_there(
    w: SimpleNamespace,
) -> None:
    token = await w.session_of(await w.staff("tech_ops"))
    for headers in (
        {"Authorization": f"Staff {token}"},
        w.headers(token, key="a-guess"),
        w.headers(token, ip="203.0.113.9"),
        w.headers(token, ip="not-an-address"),
    ):
        assert error(await w.client.get("/admin/me", headers=headers)) == (404, "NOT_FOUND")
    assert (await w.client.get("/admin/me", headers=w.headers(token))).status_code == 200


@pytest.mark.anyio
async def test_s8_permissions_are_those_of_the_active_roles(w: SimpleNamespace) -> None:
    person = await w.staff("analyst")
    revoked = await w.grant(person, "moderator")
    await w.sql(
        "UPDATE staff_role_assignments SET revoked_at = :t WHERE id = :i",
        t=w.clock.now(),
        i=revoked,
    )
    me = (await w.client.get("/admin/me", headers=w.headers(await w.session_of(person)))).json()
    assert me["roles"] == ["analyst"]
    assert "modr.case.read" not in me["permissions"] and "dashboard.view" in me["permissions"]
    assert me["staff"]["status"] == "active" and me["declared_user_id"] is None
    idle = w.app.state.config.value("adm.session.idle_timeout_minutes")
    assert me["session_idle_seconds"] == int(idle) * 60  # the session clock (19.5)


@pytest.mark.anyio
async def test_logout_ends_the_session_and_leaves_an_audit_row(w: SimpleNamespace) -> None:
    person = await w.staff("compliance_officer")
    token = await w.session_of(person)
    assert (await w.client.post("/admin/auth/logout", headers=w.headers(token))).status_code == 204
    assert error(await w.client.get("/admin/me", headers=w.headers(token))) == (
        401,
        "ADM_SESSION_EXPIRED",
    )
    async with w.db.transaction() as session:
        row = (
            await session.execute(
                text("SELECT actor_type, actor_roles FROM audit_logs WHERE action = 'staff.logout'")
            )
        ).one()
    assert (row.actor_type, row.actor_roles) == ("staff", ["compliance_officer"])
