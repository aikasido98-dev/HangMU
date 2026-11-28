"""Bootstrap, invites and activation of staff (spec 19 S9, S13; HM-ADM-201, 502; DEC-067 items 4,
6, 13).

An invite is a one-time link (its token's SHA-256 is stored) and an 8-character code the inviter
reads to the new person (S9); both expire after ``adm.invite.ttl_hours``. The code is kept as an
HMAC with the server's pepper, so a copy of the table does not give it away. Activation takes link,
code and a FIDO2 key registered on the spot, and may declare the person's own app account
(HM-ADM-513). Five wrong codes cancel the invite and the person becomes ``expired`` (19.4). A
passkey that syncs between devices is not a security key (S2). There is no password, SMS or TOTP.

``bootstrap`` runs only while ``staff_users`` is empty, one run at a time (S13): it invites two
``super_admin`` (each granted the role by the other, since nobody grants a role to themselves; the
grants are marked and audited as the bootstrap's) and creates the sealed break-glass account, whose
key is registered with the same kind of invite and stays sealed.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import secrets
from dataclasses import dataclass
from datetime import timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from webauthn import generate_registration_options, options_to_json, verify_registration_response
from webauthn.helpers.structs import (
    AuthenticatorAttachment,
    AuthenticatorSelectionCriteria,
    CredentialDeviceType,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.core.audit import SYSTEM, Actor, AuditEntry, AuditWriter
from app.core.crypto import KeyedHash
from app.core.errors import AppError, register_error

from .security_keys import BAD_CREDENTIAL, CHALLENGE_TTL, WEBAUTHN_FAILED, StaffDeps

INVITE_INVALID = register_error("ADM_INVITE_INVALID", HTTPStatus.UNPROCESSABLE_ENTITY)

CODE_ALPHABET = "ABCDEFGHJKMNPQRSTVWXYZ23456789"  # no 0/O, 1/I/L, U: read aloud without doubt
CODE_LENGTH = 8  # S9
MAX_CODE_FAILURES = 5  # S9: "Sai mã 5 lần → lời mời bị hủy"
RP_NAME = "Hang MU Admin"
CODE_PURPOSE = "staff_invite_code"

_log = logging.getLogger("hangmu.admin.invites")
_ONE_BOOTSTRAP = text("SELECT pg_advisory_xact_lock(19013)")
_EMPTY = text("SELECT NOT EXISTS (SELECT 1 FROM staff_users)")
_STAFF = text(
    "INSERT INTO staff_users (id, email_normalized, display_name, status, is_break_glass,"
    " created_at) VALUES (:id, :email, :name, :status, :glass, :now)"
)
_ROLE = text(
    "INSERT INTO staff_role_assignments (id, staff_id, role_code, scope, granted_by,"
    " granted_at) VALUES (:id, :staff, :role, CAST(:scope AS jsonb), :by, :now)"
)
BOOTSTRAP_SCOPE = json.dumps({"bootstrap": True})  # marks the grants nobody decided
_INVITE = text(
    "INSERT INTO staff_invites (id, staff_id, token_hash, activation_code_hash, expires_at,"
    " approval_id) VALUES (:id, :staff, :token, :code, :until, :approval)"
)
_OPEN_INVITE = text(
    "SELECT i.id, i.staff_id, i.activation_code_hash, i.failed_attempts, u.email_normalized,"
    " u.display_name, u.is_break_glass FROM staff_invites i JOIN staff_users u ON u.id = i.staff_id"
    " WHERE i.token_hash = :token AND i.used_at IS NULL AND i.cancelled_at IS NULL"
    " AND i.expires_at > :now FOR UPDATE OF i"
)
_WRONG_CODE = text(
    "UPDATE staff_invites SET failed_attempts = failed_attempts + 1,"
    " cancelled_at = CASE WHEN failed_attempts + 1 >= :max THEN :now END WHERE id = :id"
    " RETURNING cancelled_at IS NOT NULL AS cancelled"
)
_EXPIRED = text(  # 19.4 invited -> expired; the break-glass account stays sealed
    "UPDATE staff_users SET status = 'expired', version = version + 1"
    " WHERE id = :id AND status = 'invited' AND NOT is_break_glass"
)
_CHALLENGE = text(
    "INSERT INTO staff_webauthn_challenges (id, purpose, staff_id, challenge, created_at,"
    " expires_at) VALUES (:id, 'register', :staff, :challenge, :now, :until)"
)
_TAKE = text(
    "UPDATE staff_webauthn_challenges SET used_at = :now WHERE id = :id AND purpose = 'register'"
    " AND staff_id = :staff AND used_at IS NULL AND expires_at > :now RETURNING challenge"
)
_KEY = text(
    "INSERT INTO staff_webauthn_credentials (id, staff_id, credential_id, public_key, sign_count,"
    " aaguid, label, created_at) VALUES (:id, :staff, :raw, :public, :count, :aaguid, :label, :now)"
)
_ACTIVE = text(
    "UPDATE staff_users SET status = CASE WHEN is_break_glass THEN 'sealed' ELSE 'active' END,"
    " mfa_enrolled_at = :now, declared_user_id = :declared, version = version + 1 WHERE id = :id"
)
_USED = text("UPDATE staff_invites SET used_at = :now WHERE id = :id")


def digest(value: str) -> bytes:
    return hashlib.sha256(value.encode()).digest()


def _ids(values: list[UUID]) -> list[str]:
    return [str(value) for value in values]


@dataclass(frozen=True, slots=True)
class Invited:
    staff_id: UUID
    email: str
    token: str
    code: str


class Invites:
    def __init__(self, deps: StaffDeps, relying_party: tuple[str, str], pepper: KeyedHash) -> None:
        self._db, self._config, self._clock = deps.db, deps.config, deps.clock
        self._rp_id, self._origin = relying_party
        self._pepper = pepper
        self._audit = AuditWriter(deps.clock)

    def _code(self, invite: UUID, code: str) -> bytes:
        return bytes.fromhex(self._pepper.digest(CODE_PURPOSE, f"{invite}|{code}"))

    async def invite(
        self, session: AsyncSession, staff: UUID, email: str, approval: UUID | None
    ) -> Invited:
        token = secrets.token_urlsafe(32)
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        until = self._clock.now() + timedelta(hours=int(self._config.value("adm.invite.ttl_hours")))
        invite = uuid7()
        params = {
            "id": invite,
            "staff": staff,
            "token": digest(token),
            "code": self._code(invite, code),
        }
        await session.execute(_INVITE, params | {"until": until, "approval": approval})
        return Invited(staff, email, token, code)

    async def bootstrap(
        self, admins: list[tuple[str, str]], glass: tuple[str, str]
    ) -> list[Invited]:
        """S13: two super_admin and the sealed break-glass account, only on an empty table."""
        if len(admins) != 2:
            raise ValueError("bootstrap invites exactly two super_admin")
        now, made = self._clock.now(), []
        async with self._db.transaction() as session:
            await session.execute(_ONE_BOOTSTRAP)  # two runs at once: the second sees the first
            if not (await session.execute(_EMPTY)).scalar_one():
                raise RuntimeError("staff already exist: bootstrap refuses to run")
            people = [(uuid7(), email.strip().lower(), name, False) for email, name in admins]
            people.append((uuid7(), glass[0].strip().lower(), glass[1], True))
            for staff, email, name, sealed in people:
                status = "sealed" if sealed else "invited"
                params = {"id": staff, "email": email, "name": name, "status": status}
                await session.execute(_STAFF, params | {"glass": sealed, "now": now})
            first, second, vault = (person[0] for person in people)
            for staff, by in ((first, second), (second, first), (vault, first)):
                params = {"id": uuid7(), "staff": staff, "role": "super_admin", "by": by}
                await session.execute(_ROLE, params | {"scope": BOOTSTRAP_SCOPE, "now": now})
                granted = AuditEntry(
                    "staff.role_granted",
                    SYSTEM,
                    target_type="staff",
                    target_id=str(staff),
                    changes={"role": "super_admin", "granted_by": str(by), "bootstrap": True},
                )
                await self._audit.record(session, granted)
            for staff, email, _, _ in people:
                made.append(await self.invite(session, staff, email, None))
            changes = {"super_admins": _ids([first, second]), "break_glass": str(vault)}
            entry = AuditEntry("staff.bootstrap", SYSTEM, changes=changes)
            await self._audit.record(session, entry)
        return made

    async def _open(self, session: AsyncSession, token: str) -> Any:
        params = {"token": digest(token), "now": self._clock.now()}
        found = (await session.execute(_OPEN_INVITE, params)).first()
        if found is None:
            raise AppError(INVITE_INVALID, "the invite is not valid")
        return found

    async def options(self, token: str) -> dict[str, Any]:
        """The registration prompt of the person a valid invite names (S2, S9)."""
        async with self._db.transaction() as session:
            found = await self._open(session, token)
            now, challenge_id, challenge = self._clock.now(), uuid7(), os.urandom(32)
            params = {"id": challenge_id, "staff": found.staff_id, "challenge": challenge}
            await session.execute(_CHALLENGE, params | {"now": now, "until": now + CHALLENGE_TTL})
        options = generate_registration_options(
            rp_id=self._rp_id,
            rp_name=RP_NAME,
            user_name=found.email_normalized,
            user_id=found.staff_id.bytes,
            user_display_name=found.display_name,
            challenge=challenge,
            timeout=int(CHALLENGE_TTL.total_seconds() * 1000),
            authenticator_selection=AuthenticatorSelectionCriteria(
                authenticator_attachment=AuthenticatorAttachment.CROSS_PLATFORM,
                resident_key=ResidentKeyRequirement.REQUIRED,
                user_verification=UserVerificationRequirement.REQUIRED,
            ),
        )
        return {"challenge_id": challenge_id, "public_key": json.loads(options_to_json(options))}

    async def activate(
        self,
        token: str,
        code: str,
        challenge_id: UUID,
        credential: dict[str, Any],
        declared_user_id: UUID | None,
    ) -> UUID:
        """A wrong code is counted, and a refused key spends its prompt, before the refusal (S9)."""
        async with self._db.transaction() as session:
            found = await self._open(session, token)
            expected = bytes(found.activation_code_hash)
            if secrets.compare_digest(self._code(found.id, code.strip().upper()), expected):
                refused = await self._register(
                    session, found, challenge_id, credential, declared_user_id
                )
                if refused is None:
                    staff: UUID = found.staff_id
                    return staff
            else:
                params = {"id": found.id, "max": MAX_CODE_FAILURES, "now": self._clock.now()}
                if (await session.execute(_WRONG_CODE, params)).scalar_one():
                    await session.execute(_EXPIRED, {"id": found.staff_id})
                refused = AppError(INVITE_INVALID, "the invite is not valid")
        raise refused

    async def _register(
        self,
        session: AsyncSession,
        found: Any,
        challenge_id: UUID,
        credential: dict[str, Any],
        declared_user_id: UUID | None,
    ) -> AppError | None:
        """None once the key is registered; the refusal otherwise, with the prompt spent."""
        now = self._clock.now()
        params = {"id": challenge_id, "staff": found.staff_id, "now": now}
        taken = (await session.execute(_TAKE, params)).first()
        if taken is None:
            return AppError(INVITE_INVALID, "the registration prompt expired")
        try:
            verified = verify_registration_response(
                credential=credential,
                expected_challenge=bytes(taken.challenge),
                expected_rp_id=self._rp_id,
                expected_origin=self._origin,
                require_user_verification=True,
            )
        except BAD_CREDENTIAL:
            return AppError(WEBAUTHN_FAILED, "the security key was not registered")
        if verified.credential_device_type == CredentialDeviceType.MULTI_DEVICE:
            _log.info("a synced passkey was offered at activation", extra={"staff": found.staff_id})
            return AppError(WEBAUTHN_FAILED, "a passkey that syncs is not a security key (S2)")
        aaguid = UUID(verified.aaguid) if verified.aaguid else None
        key = {"id": uuid7(), "staff": found.staff_id, "raw": verified.credential_id}
        key |= {"public": verified.credential_public_key, "count": verified.sign_count}
        await session.execute(_KEY, key | {"aaguid": aaguid, "label": "Khóa 1", "now": now})
        params = {"id": found.staff_id, "now": now, "declared": declared_user_id}
        await session.execute(_ACTIVE, params)
        await session.execute(_USED, {"id": found.id, "now": now})
        who = Actor("staff", found.staff_id)
        await self._audit.record(session, AuditEntry("staff.activated", who))
        await self._audit.record(session, AuditEntry("staff.credential_added", who))
        return None
