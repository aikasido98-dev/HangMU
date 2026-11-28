"""Bootstrap, invites and activation (spec 19 S9, S13; HM-ADM-201, 502, 513; AC-ADM-03, AC-ADM-35;
TC-ADM-030; DEC-067 items 6, 14)."""

import asyncio
import hashlib
import sys
from collections.abc import AsyncIterator
from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4

import pytest

from app.modules.admin.invites import Invited

from .authenticator import SoftKey
from .staff import admin_world

ADMINS = [("an@hangmu.test", "An Thử"), ("binh@hangmu.test", "Bình Thử")]
GLASS = ("vault@hangmu.test", "Break-glass")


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


async def activate(
    w: SimpleNamespace, invited: Invited, key: SoftKey, code: str | None = None, **extra: Any
) -> Any:
    start = await w.client.post(
        "/admin/staff/activations/options", json={"token": invited.token}, headers=w.headers()
    )
    if start.status_code != 200:
        return start
    options = start.json()
    body = {
        "token": invited.token,
        "activation_code": code or invited.code,
        "challenge_id": options["challenge_id"],
        "attestation": key.attestation(options["public_key"]),
        **extra,
    }
    return await w.client.post("/admin/staff/activations", json=body, headers=w.headers())


async def sign_in(w: SimpleNamespace, key: SoftKey) -> Any:
    options = (await w.client.post("/admin/auth/webauthn/options", headers=w.headers())).json()
    credential = key.assertion(options["public_key"])
    body = {"challenge_id": options["challenge_id"], "credential": credential}
    return await w.client.post("/admin/auth/webauthn/verify", json=body, headers=w.headers())


@pytest.mark.anyio
async def test_s13_bootstrap_invites_two_super_admin_and_seals_the_vault_once(
    w: SimpleNamespace,
) -> None:
    made = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    assert [invited.email for invited in made] == [*(e for e, _ in ADMINS), GLASS[0]]
    assert all(len(invited.code) == 8 for invited in made)
    statuses = await w.sql("SELECT status, is_break_glass FROM staff_users ORDER BY created_at")
    assert sorted(tuple(row) for row in statuses) == [
        ("invited", False),
        ("invited", False),
        ("sealed", True),
    ]
    roles = await w.sql(
        "SELECT role_code, granted_by <> staff_id, scope->>'bootstrap' FROM staff_role_assignments"
    )
    assert sorted(tuple(row) for row in roles) == [("super_admin", True, "true")] * 3
    audited = await w.sql(
        "SELECT action, count(*) FROM audit_logs WHERE action LIKE 'staff.%' GROUP BY action"
    )
    assert dict(tuple(row) for row in audited) == {"staff.bootstrap": 1, "staff.role_granted": 3}
    named = await w.sql("SELECT changes FROM audit_logs WHERE action = 'staff.bootstrap'")
    assert named.scalar_one()["break_glass"] == str(made[2].staff_id)
    with pytest.raises(RuntimeError, match="already"):
        await w.app.state.invites.bootstrap(ADMINS, GLASS)


@pytest.mark.anyio
async def test_s13_two_bootstraps_at_once_make_one_set_of_staff(w: SimpleNamespace) -> None:
    other = [("chi@hangmu.test", "Chi Thử"), ("dung@hangmu.test", "Dũng Thử")]
    runs = await asyncio.gather(
        w.app.state.invites.bootstrap(ADMINS, GLASS),
        w.app.state.invites.bootstrap(other, ("vault2@hangmu.test", "Break-glass 2")),
        return_exceptions=True,
    )
    assert sorted(type(run).__name__ for run in runs) == ["RuntimeError", "list"]
    assert (await w.sql("SELECT count(*) FROM staff_users")).scalar_one() == 3


@pytest.mark.anyio
async def test_s9_the_code_is_kept_as_a_keyed_hash(w: SimpleNamespace) -> None:
    first, _, _ = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    stored = await w.sql(
        "SELECT activation_code_hash FROM staff_invites WHERE staff_id = :s", s=first.staff_id
    )
    assert bytes(stored.scalar_one()) != hashlib.sha256(first.code.encode()).digest()


@pytest.mark.anyio
async def test_ac_adm_03_link_code_and_key_activate_and_then_the_key_signs_in(
    w: SimpleNamespace,
) -> None:
    first, _, _ = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    key, declared = SoftKey(), uuid4()
    assert error(await w.client.get("/admin/me", headers=w.headers())) == (401, "AUTH_REQUIRED")
    done = await activate(w, first, key, declared_user_id=str(declared))
    assert done.status_code == 201 and done.json()["staff"]["status"] == "active"
    stored = await w.sql("SELECT declared_user_id FROM staff_users WHERE id = :i", i=first.staff_id)
    assert stored.scalar_one() == declared  # HM-ADM-513
    signed = await sign_in(w, key)
    assert signed.status_code == 200 and signed.json()["roles"] == ["super_admin"]
    again = await activate(w, first, SoftKey())
    assert error(again) == (422, "ADM_INVITE_INVALID")  # an invite serves once


@pytest.mark.anyio
async def test_ac_adm_35_five_wrong_codes_cancel_and_25_hours_expire(w: SimpleNamespace) -> None:
    first, second, _ = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    for _ in range(5):
        wrong = await activate(w, second, SoftKey(), code="AAAAAAAA")
        assert error(wrong) == (422, "ADM_INVITE_INVALID")
    assert error(await activate(w, second, SoftKey())) == (422, "ADM_INVITE_INVALID")
    status = await w.sql("SELECT status FROM staff_users WHERE id = :i", i=second.staff_id)
    assert status.scalar_one() == "expired"  # 19.4 invited -> expired
    w.clock.advance(timedelta(hours=25))
    assert error(await activate(w, first, SoftKey())) == (422, "ADM_INVITE_INVALID")


@pytest.mark.anyio
async def test_s2_a_synced_or_malformed_key_is_refused_and_the_invite_still_works(
    w: SimpleNamespace,
) -> None:
    first, _, _ = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    assert error(await activate(w, first, SoftKey(synced=True))) == (401, "ADM_WEBAUTHN_FAILED")
    start = await w.client.post(
        "/admin/staff/activations/options", json={"token": first.token}, headers=w.headers()
    )
    options = start.json()
    broken = SoftKey().attestation(options["public_key"])
    broken["response"]["attestationObject"] = "not-cbor"
    body = {
        "token": first.token,
        "activation_code": first.code,
        "challenge_id": options["challenge_id"],
        "attestation": broken,
    }
    sent = await w.client.post("/admin/staff/activations", json=body, headers=w.headers())
    assert error(sent) == (401, "ADM_WEBAUTHN_FAILED")
    spent = await w.sql("SELECT count(*) FROM staff_webauthn_challenges WHERE used_at IS NULL")
    assert spent.scalar_one() == 0  # every prompt was spent
    assert (await activate(w, first, SoftKey())).status_code == 201


@pytest.mark.anyio
async def test_s14_the_vault_key_is_registered_and_the_account_stays_sealed(
    w: SimpleNamespace,
) -> None:
    _, _, vault = await w.app.state.invites.bootstrap(ADMINS, GLASS)
    key = SoftKey()
    done = await activate(w, vault, key)
    assert done.status_code == 201 and done.json()["staff"]["status"] == "sealed"
    assert error(await sign_in(w, key)) == (401, "ADM_WEBAUTHN_FAILED")  # sealed until opened
