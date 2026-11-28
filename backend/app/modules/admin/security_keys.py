"""Sign-in and step-up with a FIDO2 security key (spec 19 S2, S6, S7; HM-ADM-502; DEC-067 item 4).

Each WebAuthn prompt gets a one-time challenge kept on the server for ``CHALLENGE_TTL``. Keys are
discoverable (``residentKey = required``), bound to one device and must verify the user (PIN or
biometrics on the key): one such check is the MFA (S2). A passkey that syncs between devices is not
a security key and is refused. The key's public part and sign count live in
``staff_webauthn_credentials``; a clone (a counter that goes back) is refused.

S7: ``adm.login.max_failures`` failed checks within 15 minutes for one key and address lock that
pair for ``adm.login.lock_minutes``, counted from the lock. Attempts of one pair wait for each other
(an advisory lock), so parallel tries cannot pass the count. Each failure is audited
``staff.login_failed`` in the transaction that checks it, which is never rolled back; more than
three locks of one key in a day alert on-call. A step-up renews ``last_auth_at`` of the session
(S6) and needs a key of the person signed in.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7
from zoneinfo import ZoneInfo

from opentelemetry import metrics
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from webauthn import (
    generate_authentication_options,
    options_to_json,
    verify_authentication_response,
)
from webauthn.helpers import base64url_to_bytes
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import (
    CredentialDeviceType,
    PublicKeyCredentialDescriptor,
    UserVerificationRequirement,
)

from app.core.audit import SYSTEM, Actor, AuditEntry, AuditWriter
from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error

from .staff import Grants, StaffCaller, StaffPermissions, StaffSessions

WEBAUTHN_FAILED = register_error("ADM_WEBAUTHN_FAILED", HTTPStatus.UNAUTHORIZED)

CHALLENGE_TTL = timedelta(minutes=5)  # how long one prompt stays open; not a business parameter
FAILURE_WINDOW = timedelta(minutes=15)  # S7: "5 lần trong 15 phút"
ALERT_AFTER_LOCKS = 3  # S7: "vượt 3 lần khóa trong ngày thì cảnh báo on-call"
VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")
# What a malformed or forged credential raises while it is read and checked.
BAD_CREDENTIAL = (WebAuthnException, ValueError, KeyError, TypeError)

_log = logging.getLogger("hangmu.admin.security_keys")
_LOCK_BURSTS = metrics.get_meter("hangmu.admin").create_counter(
    "hangmu.admin.login_lock_bursts",
    unit="1",
    description="Keys locked more than three times in a day; each one alerts on-call (19 S7)",
)

_CHALLENGE = text(
    "INSERT INTO staff_webauthn_challenges (id, purpose, staff_id, session_id, challenge,"
    " created_at, expires_at) VALUES (:id, :purpose, :staff, :session, :challenge, :now, :until)"
)
_TAKE = text(
    "UPDATE staff_webauthn_challenges SET used_at = :now WHERE id = :id AND purpose = :purpose"
    " AND used_at IS NULL AND expires_at > :now RETURNING challenge, staff_id, session_id"
)
_KEY = text(
    "SELECT k.id, k.staff_id, k.public_key, k.sign_count, u.status"
    " FROM staff_webauthn_credentials k JOIN staff_users u ON u.id = k.staff_id"
    " WHERE k.credential_id = :raw AND k.revoked_at IS NULL"
)
_KEYS_OF = text(
    "SELECT credential_id FROM staff_webauthn_credentials WHERE staff_id = :staff"
    " AND revoked_at IS NULL"
)
_USED = text(
    "UPDATE staff_webauthn_credentials SET sign_count = :count, last_used_at = :now WHERE id = :id"
)
_SIGNED_IN = text("UPDATE staff_users SET last_login_at = :now WHERE id = :id")
_WAIT_FOR_PAIR = text("SELECT pg_advisory_xact_lock(hashtextextended(:pair, 19007))")
_LOCKED_UNTIL = text(
    "SELECT max(locked_until) FROM staff_login_locks"
    " WHERE ip = CAST(:ip AS inet) AND credential_id IS NOT DISTINCT FROM :raw"
)
_FAILURES = text(
    "SELECT count(*) FROM staff_login_failures"
    " WHERE ip = CAST(:ip AS inet) AND credential_id IS NOT DISTINCT FROM :raw"
    " AND failed_at > :since"
)
_FAILED = text(
    "INSERT INTO staff_login_failures (id, credential_id, ip, failed_at)"
    " VALUES (:id, :raw, CAST(:ip AS inet), :now)"
)
_LOCK = text(
    "INSERT INTO staff_login_locks (id, credential_id, ip, locked_at, locked_until)"
    " VALUES (:id, :raw, CAST(:ip AS inet), :now, :until)"
)
_LOCKS_TODAY = text(  # per key; per address when the key is unknown
    "SELECT count(*) FROM staff_login_locks WHERE locked_at >= :day"
    " AND CASE WHEN CAST(:raw AS bytea) IS NULL"
    " THEN ip = CAST(:ip AS inet) AND credential_id IS NULL ELSE credential_id = :raw END"
)
_AUTHENTICATED = text("UPDATE staff_sessions SET last_auth_at = :now WHERE id = :id")


@dataclass(frozen=True, slots=True)
class SignedIn:
    staff_id: UUID
    token: str
    expires_at: datetime
    grants: Grants


def _raw_id(credential: dict[str, Any]) -> bytes | None:
    try:
        return base64url_to_bytes(str(credential.get("rawId") or credential.get("id") or ""))
    except ValueError:
        return None


@dataclass(frozen=True, slots=True)
class _Attempt:
    """One sign-in try: the key it names, the address, and the end of the pair's last lock."""

    raw: bytes | None
    ip: str
    last_lock: datetime | None


@dataclass(frozen=True, slots=True)
class StaffDeps:
    db: Database
    config: ConfigService
    clock: Clock
    sessions: StaffSessions
    permissions: StaffPermissions


class SecurityKeys:
    def __init__(self, deps: StaffDeps, relying_party: tuple[str, str]) -> None:
        self._db, self._config, self._clock = deps.db, deps.config, deps.clock
        self._sessions, self._permissions = deps.sessions, deps.permissions
        self._rp_id, self._origin = relying_party
        self._audit = AuditWriter(deps.clock)

    async def _challenge(
        self,
        session: AsyncSession,
        purpose: str,
        staff: UUID | None = None,
        session_id: UUID | None = None,
        allowed: list[bytes] | None = None,
    ) -> dict[str, Any]:
        now, challenge_id, challenge = self._clock.now(), uuid7(), os.urandom(32)
        params = {"id": challenge_id, "purpose": purpose, "staff": staff, "session": session_id}
        until = now + CHALLENGE_TTL
        await session.execute(
            _CHALLENGE, params | {"challenge": challenge, "now": now, "until": until}
        )
        options = generate_authentication_options(
            rp_id=self._rp_id,
            challenge=challenge,
            timeout=int(CHALLENGE_TTL.total_seconds() * 1000),
            allow_credentials=[PublicKeyCredentialDescriptor(id=raw) for raw in allowed or []],
            user_verification=UserVerificationRequirement.REQUIRED,
        )
        return {"challenge_id": challenge_id, "public_key": json.loads(options_to_json(options))}

    async def sign_in_options(self) -> dict[str, Any]:
        async with self._db.transaction() as session:
            return await self._challenge(session, "sign_in")

    async def _locked_until(
        self, session: AsyncSession, raw: bytes | None, ip: str
    ) -> datetime | None:
        """Waits for the other attempts of this pair, then refuses while its lock lasts (S7)."""
        pair = f"{raw.hex() if raw else '-'}|{ip}"
        await session.execute(_WAIT_FOR_PAIR, {"pair": pair})
        until = (await session.execute(_LOCKED_UNTIL, {"ip": ip, "raw": raw})).scalar()
        now = self._clock.now()
        if until is not None and now < until:
            wait = int((until - now).total_seconds()) + 1
            raise AppError(
                CoreError.RATE_LIMITED,
                "too many failed sign-ins with this key",
                details={"retry_after_seconds": wait},
                headers={"Retry-After": str(wait)},
            )
        return until

    def _verify(self, credential: dict[str, Any], challenge: bytes, key: Any) -> int | None:
        """The new sign count, or None when the check fails or the key syncs between devices."""
        try:
            verified = verify_authentication_response(
                credential=credential,
                expected_challenge=challenge,
                expected_rp_id=self._rp_id,
                expected_origin=self._origin,
                credential_public_key=bytes(key.public_key),
                credential_current_sign_count=int(key.sign_count),
                require_user_verification=True,
            )
        except BAD_CREDENTIAL:
            return None
        if verified.credential_device_type == CredentialDeviceType.MULTI_DEVICE:
            return None  # S2: a security key, not a passkey kept in a cloud account
        return int(verified.new_sign_count)

    async def _failed(
        self, session: AsyncSession, attempt: _Attempt, key: Any, reason: str
    ) -> None:
        """Records and audits one failure; the one that reaches the limit locks the pair (S7)."""
        now, raw, ip = self._clock.now(), attempt.raw, attempt.ip
        await session.execute(_FAILED, {"id": uuid7(), "raw": raw, "ip": ip, "now": now})
        target = str(key.staff_id) if key is not None else None
        entry = AuditEntry(
            "staff.login_failed",
            SYSTEM,
            result="failed",
            target_type="staff",
            target_id=target,
            changes={"reason": reason, "credential": str(key.id) if key is not None else None},
        )
        await self._audit.record(session, entry)
        window = now - FAILURE_WINDOW
        counted = (
            await session.execute(
                _FAILURES, {"ip": ip, "raw": raw, "since": max(window, attempt.last_lock or window)}
            )
        ).scalar_one()
        if counted < int(self._config.value("adm.login.max_failures")):
            return
        until = now + timedelta(minutes=int(self._config.value("adm.login.lock_minutes")))
        await session.execute(
            _LOCK, {"id": uuid7(), "raw": raw, "ip": ip, "now": now, "until": until}
        )
        day = now.astimezone(VIETNAM).replace(hour=0, minute=0, second=0, microsecond=0)
        locks = (
            await session.execute(_LOCKS_TODAY, {"day": day, "raw": raw, "ip": ip})
        ).scalar_one()
        if locks > ALERT_AFTER_LOCKS:
            _LOCK_BURSTS.add(1)
            _log.warning(
                "a staff security key was locked again today",
                extra={"alert": "staff_login_lock_burst", "locks_today": locks, "target": target},
            )

    async def sign_in(
        self, challenge_id: UUID, credential: dict[str, Any], ip: str, user_agent: str | None
    ) -> SignedIn:
        raw = _raw_id(credential)
        async with self._db.transaction() as session:
            last_lock = await self._locked_until(session, raw, ip)
            now = self._clock.now()
            params = {"id": challenge_id, "purpose": "sign_in", "now": now}
            taken = (await session.execute(_TAKE, params)).first()
            key = (await session.execute(_KEY, {"raw": raw})).first() if raw else None
            if taken is None:
                reason = "unknown_challenge"
            elif key is None:
                reason = "unknown_key"
            elif key.status != "active":
                reason = "account_not_active"
            else:
                count = self._verify(credential, bytes(taken.challenge), key)
                if count is not None:
                    staff = key.staff_id
                    await session.execute(_USED, {"id": key.id, "count": count, "now": now})
                    await session.execute(_SIGNED_IN, {"id": staff, "now": now})
                    session_id, token, expires = await self._sessions.open(
                        session, staff, ip, user_agent
                    )
                    grants = await self._permissions.of(session, staff)
                    who = Actor("staff", staff, tuple(sorted(grants.roles)))
                    entry = AuditEntry("staff.login", who, session_id=session_id)
                    await self._audit.record(session, entry)
                    return SignedIn(staff, token, expires, grants)
                reason = "invalid_assertion"
            await self._failed(session, _Attempt(raw, ip, last_lock), key, reason)
        raise AppError(WEBAUTHN_FAILED, "the security key was not accepted")

    async def step_up_options(self, caller: StaffCaller) -> dict[str, Any]:
        async with self._db.transaction() as session:
            keys = [
                bytes(r)
                for r in (await session.execute(_KEYS_OF, {"staff": caller.staff_id})).scalars()
            ]
            return await self._challenge(
                session, "step_up", caller.staff_id, caller.session_id, allowed=keys
            )

    async def step_up(
        self, caller: StaffCaller, challenge_id: UUID, credential: dict[str, Any]
    ) -> datetime:
        """The challenge is spent whatever the outcome: a failed touch cannot be replayed."""
        raw = _raw_id(credential)
        async with self._db.transaction() as session:
            now = self._clock.now()
            params = {"id": challenge_id, "purpose": "step_up", "now": now}
            taken = (await session.execute(_TAKE, params)).first()
            key = (await session.execute(_KEY, {"raw": raw})).first() if raw else None
            if (
                taken is not None
                and key is not None
                and key.staff_id == caller.staff_id
                and taken.session_id == caller.session_id
            ):
                count = self._verify(credential, bytes(taken.challenge), key)
                if count is not None:
                    await session.execute(_USED, {"id": key.id, "count": count, "now": now})
                    await session.execute(_AUTHENTICATED, {"id": caller.session_id, "now": now})
                    who = Actor("staff", caller.staff_id, tuple(sorted(caller.grants.roles)))
                    entry = AuditEntry("staff.step_up", who, session_id=caller.session_id)
                    await self._audit.record(session, entry)
                    return now
        raise AppError(WEBAUTHN_FAILED, "the security key was not accepted")
