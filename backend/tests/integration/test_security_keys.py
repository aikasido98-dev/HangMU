"""Sign-in and step-up with a FIDO2 key (spec 19 S2, S6, S7; HM-ADM-502; AC-ADM-03 at the API;
TC-ADM-007, TC-ADM-008; DEC-067 item 4)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest

from .authenticator import SoftKey
from .staff import admin_world


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in admin_world(fresh_database):
        yield env


async def enroll(w: SimpleNamespace, person: UUID, key: SoftKey) -> None:
    await w.sql(
        "INSERT INTO staff_webauthn_credentials (id, staff_id, credential_id, public_key,"
        " sign_count, created_at) VALUES (:i, :s, :c, :k, 0, :t)",
        i=uuid4(),
        s=person,
        c=key.raw_id,
        k=key.cose(),
        t=w.clock.now(),
    )


async def sign_in(w: SimpleNamespace, key: SoftKey, **touch: Any) -> Any:
    options = (await w.client.post("/admin/auth/webauthn/options", headers=w.headers())).json()
    body = {
        "challenge_id": options["challenge_id"],
        "credential": key.assertion(options["public_key"], **touch),
    }
    return await w.client.post("/admin/auth/webauthn/verify", json=body, headers=w.headers())


def error(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


async def audited(w: SimpleNamespace, action: str) -> int:
    rows = await w.sql("SELECT count(*) FROM audit_logs WHERE action = :a", a=action)
    return int(rows.scalar_one())


@pytest.mark.anyio
async def test_s2_a_key_that_verifies_the_user_opens_a_session(w: SimpleNamespace) -> None:
    person, key = await w.staff("safety_lead"), SoftKey()
    await enroll(w, person, key)
    signed = await sign_in(w, key)
    assert signed.status_code == 200
    body = signed.json()
    assert body["roles"] == ["safety_lead"] and body["staff"]["id"] == str(person)
    me = await w.client.get("/admin/me", headers=w.headers(body["session_token"]))
    assert me.status_code == 200
    assert await audited(w, "staff.login") == 1


@pytest.mark.anyio
async def test_s2_no_user_verification_no_known_key_no_second_use(w: SimpleNamespace) -> None:
    person, key = await w.staff("moderator"), SoftKey()
    await enroll(w, person, key)
    assert error(await sign_in(w, key, verified=False)) == (401, "ADM_WEBAUTHN_FAILED")
    assert error(await sign_in(w, SoftKey())) == (401, "ADM_WEBAUTHN_FAILED")  # unknown key
    assert error(await sign_in(w, key, origin="https://elsewhere.test")) == (
        401,
        "ADM_WEBAUTHN_FAILED",
    )
    options = (await w.client.post("/admin/auth/webauthn/options", headers=w.headers())).json()
    body = {
        "challenge_id": options["challenge_id"],
        "credential": key.assertion(options["public_key"]),
    }
    assert (
        await w.client.post("/admin/auth/webauthn/verify", json=body, headers=w.headers())
    ).status_code == 200
    again = {
        "challenge_id": options["challenge_id"],
        "credential": key.assertion(options["public_key"]),
    }
    replayed = await w.client.post("/admin/auth/webauthn/verify", json=again, headers=w.headers())
    assert error(replayed) == (401, "ADM_WEBAUTHN_FAILED")  # a challenge serves once


@pytest.mark.anyio
async def test_a_cloned_key_whose_counter_goes_back_is_refused(w: SimpleNamespace) -> None:
    person, key = await w.staff("tech_ops"), SoftKey()
    await enroll(w, person, key)
    await w.sql(
        "UPDATE staff_webauthn_credentials SET sign_count = 100 WHERE staff_id = :s", s=person
    )
    assert error(await sign_in(w, key)) == (401, "ADM_WEBAUTHN_FAILED")


@pytest.mark.anyio
async def test_tc_adm_008_five_failures_lock_the_key_and_address_for_15_minutes(
    w: SimpleNamespace,
) -> None:
    person, key = await w.staff("analyst"), SoftKey()
    await enroll(w, person, key)
    for _ in range(5):
        assert error(await sign_in(w, key, verified=False)) == (401, "ADM_WEBAUTHN_FAILED")
    locked = await sign_in(w, key)
    assert error(locked) == (429, "RATE_LIMITED") and int(locked.headers["Retry-After"]) > 0
    assert await audited(w, "staff.login_failed") == 5
    w.clock.advance(timedelta(minutes=15, seconds=1))
    assert (await sign_in(w, key)).status_code == 200


@pytest.mark.anyio
async def test_tc_adm_007_a_step_up_renews_the_last_check_with_ones_own_key(
    w: SimpleNamespace,
) -> None:
    person, key = await w.staff("compliance_officer"), SoftKey()
    other, theirs = await w.staff("compliance_officer"), SoftKey()
    await enroll(w, person, key)
    await enroll(w, other, theirs)
    token = (await sign_in(w, key)).json()["session_token"]
    w.clock.advance(timedelta(minutes=11))
    headers = w.headers(token)
    options = (await w.client.post("/admin/auth/step-up/options", headers=headers)).json()
    foreign = {
        "challenge_id": options["challenge_id"],
        "credential": theirs.assertion(options["public_key"]),
    }
    refused = await w.client.post("/admin/auth/step-up/verify", json=foreign, headers=headers)
    assert error(refused) == (401, "ADM_WEBAUTHN_FAILED")
    options = (await w.client.post("/admin/auth/step-up/options", headers=headers)).json()
    mine = {
        "challenge_id": options["challenge_id"],
        "credential": key.assertion(options["public_key"]),
    }
    done = await w.client.post("/admin/auth/step-up/verify", json=mine, headers=headers)
    assert done.status_code == 200
    assert done.json()["last_auth_at"].startswith(w.clock.now().strftime("%Y-%m-%dT%H:%M"))
    assert await audited(w, "staff.step_up") == 1
