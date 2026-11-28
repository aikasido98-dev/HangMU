"""Staff sessions and the guard of /api/v1/admin (spec 19 S1, S3, S4, S5, S8; HM-ADM-501, 502;
AC-ADM-04, AC-ADM-12; TC-ADM-004, TC-ADM-006; DEC-067 item 3)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any

import pytest
from fakeredis import FakeAsyncRedis, FakeServer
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


def _shown(response: Any) -> tuple[int, dict[str, Any], list[str]]:
    body = response.json()
    body["error"].pop("request_id", None)
    hidden = {"x-request-id", "content-length", "date", "traceparent"}
    return response.status_code, body, sorted(set(response.headers) - hidden)


@pytest.mark.anyio
async def test_s3_a_refused_admin_route_answers_like_a_path_that_does_not_exist(
    w: SimpleNamespace,
) -> None:
    unknown = _shown(await w.client.post("/zzz-nothing-here", json={}))
    old_app = {"X-Platform": "ios", "X-App-Version": "0.0.1"}  # 426 elsewhere (DEC-062)
    for path in ("/admin/auth/webauthn/verify", "/admin/staff/activations", "/admin/me"):
        refused = await w.client.post(path, json={}, headers=old_app)  # an invalid body too
        assert _shown(refused) == unknown, path
    assert "ratelimit-limit" not in (await w.client.get("/admin/me")).headers


async def _limited(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in admin_world(fresh_database, redis=FakeAsyncRedis(server=FakeServer())):
        await env.sql(
            "UPDATE config_entries SET value = '3' WHERE key = 'ratelimit.admin.per_minute'"
        )
        assert await env.app.state.config.refresh()
        yield env


@pytest.mark.anyio
async def test_19_6_the_adm_limit_counts_each_person_and_each_browser(fresh_database: str) -> None:
    async for w in _limited(fresh_database):
        options = "/admin/auth/webauthn/options"
        for _ in range(3):
            assert (await w.client.post(options, headers=w.headers(browser="a"))).status_code == 200
        assert error(await w.client.post(options, headers=w.headers(browser="a"))) == (
            429,
            "RATE_LIMITED",
        )
        assert (await w.client.post(options, headers=w.headers(browser="b"))).status_code == 200
        one, two = await w.staff("analyst"), await w.staff("analyst")
        mine, other = await w.session_of(one), await w.session_of(one)
        for token in (mine, other, mine):  # two sessions of one person share the person's count
            assert (await w.client.get("/admin/me", headers=w.headers(token))).status_code == 200
        assert error(await w.client.get("/admin/me", headers=w.headers(other))) == (
            429,
            "RATE_LIMITED",
        )
        theirs = w.headers(await w.session_of(two))
        assert (await w.client.get("/admin/me", headers=theirs)).status_code == 200


@pytest.mark.anyio
async def test_s5_an_ended_session_stays_ended(w: SimpleNamespace) -> None:
    token = await w.session_of(await w.staff("moderator"))
    w.clock.advance(timedelta(minutes=16))
    assert error(await w.client.get("/admin/me", headers=w.headers(token))) == (
        401,
        "ADM_SESSION_EXPIRED",
    )
    ended = await w.sql("SELECT revoke_reason FROM staff_sessions")
    assert ended.scalar_one() == "expired"  # written down before the refusal
    await w.sql(
        "UPDATE config_entries SET value = '30' WHERE key = 'adm.session.idle_timeout_minutes'"
    )
    assert await w.app.state.config.refresh()
    assert error(await w.client.get("/admin/me", headers=w.headers(token))) == (
        401,
        "ADM_SESSION_EXPIRED",
    )


@pytest.mark.anyio
async def test_s5_background_refreshes_do_not_keep_a_session_alive(w: SimpleNamespace) -> None:
    token = await w.session_of(await w.staff("analyst"))
    background = w.headers(token) | {"X-Hm-Background": "1"}
    for _ in range(3):  # a dashboard refreshing itself every 5 minutes, nobody at the desk
        w.clock.advance(timedelta(minutes=5))
        assert (await w.client.get("/admin/me", headers=background)).status_code == 200
    w.clock.advance(timedelta(seconds=1))  # 15 minutes and a second after the last real use
    assert error(await w.client.get("/admin/me", headers=background)) == (
        401,
        "ADM_SESSION_EXPIRED",
    )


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
