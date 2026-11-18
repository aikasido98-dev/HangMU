"""OTP verify: find or create the account, open a session, sign the tokens (spec 10 §10.3 mục 1,
HM-AUTH-001, 004, 005, 009, 013, 016, 204, 508; ASM-392, ASM-393).

A wrong code counts an attempt; at ``auth.otp.max_attempts`` the challenge locks. Expired, used,
superseded or foreign challenges all answer ``AUTH_OTP_INVALID`` (AC-AUTH-02). A new number
becomes a ``pending_verification`` account; during the closed beta it needs the challenge's invite
and a free place (HM-AUTH-508). The scope follows the account (10.3 mục 6). A number whose account
has been idle ``auth.recycled_number.inactive_days`` and never used this installation answers
``confirm_owner`` (HM-AUTH-016). State changes are committed before an error is raised.
"""

from __future__ import annotations

import hmac
from dataclasses import dataclass
from datetime import timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, register_error
from app.core.ratelimit import Bucket, LimitClass, Rule

from .activation import Activation
from .otp import ACTIVE_THIS_MONTH, BETA_FULL, INVITE_INVALID, WAITLIST, AuthDeps, OtpService
from .sessions import Device, Login, SessionService
from .tokens import OWNER_CHECK, TokenSigner

OTP_INVALID = register_error("AUTH_OTP_INVALID", HTTPStatus.BAD_REQUEST)
OTP_LOCKED = register_error("AUTH_OTP_LOCKED", HTTPStatus.TOO_MANY_REQUESTS)

PER_IDENTIFIER = Rule("ratelimit.auth.per_identifier_per_hour", timedelta(hours=1))
PER_IP_DEVICE = Rule("ratelimit.auth.per_ip_device_per_hour", timedelta(hours=1))

_CHALLENGE = text(
    "SELECT id, phone_hash, phone_enc, purpose, code_hmac, attempts, status, invite_id,"
    " installation_id, expires_at FROM otp_challenges WHERE id = :id"
)
_LOCK = text("SELECT status, attempts FROM otp_challenges WHERE id = :id FOR UPDATE")
_ATTEMPT = text("UPDATE otp_challenges SET attempts = :attempts, status = :status WHERE id = :id")
_VERIFIED = text("UPDATE otp_challenges SET status = 'verified', verified_at = :now WHERE id = :id")
_USER = text(
    "SELECT id, status, age_band, birth_date_enc, deletion_scheduled_for, guardian_pending_lock,"
    " last_active_at FROM users WHERE phone_e164 = :phone AND status <> 'deleted' FOR UPDATE"
)
_USED_HERE = text(  # a session that never got past AUTH-13 does not count (ASM-399)
    "SELECT EXISTS (SELECT 1 FROM sessions WHERE user_id = :user AND installation_id = :inst"
    " AND scope <> 'pending.owner_check')"
)
_NEW_USER = text(
    "INSERT INTO users (id, phone_e164, status, created_at, last_active_at)"
    " VALUES (:id, :phone, 'pending_verification', :now, :now)"
)
_SEEN = text("UPDATE users SET last_active_at = :now WHERE id = :id")
_OFF_WAITLIST = text("DELETE FROM beta_waitlist WHERE phone_hash = :phone")
_USE_INVITE = text(
    "UPDATE beta_invites SET used_count = used_count + 1 WHERE id = :id AND used_count < max_uses"
    " AND (expires_at IS NULL OR expires_at > :now) RETURNING id"
)


@dataclass(frozen=True, slots=True)
class VerifyRequest:
    challenge_id: UUID
    code: str
    installation_id: UUID
    device: Device
    ip: str | None


@dataclass(frozen=True, slots=True)
class LoggedIn:
    access_token: str
    refresh_token: str
    expires_in: int
    next_step: str  # dob | guardian | consents | nickname | confirm_owner | none
    user_id: UUID
    status: str


def scope_of(user: Any) -> str:
    if user.status == "suspended":
        return "limited.suspended"
    if user.deletion_scheduled_for is not None:
        return "limited.deletion"
    if user.status == "pending_verification" or user.guardian_pending_lock:
        return "pending"
    return "user"


class LoginService:
    def __init__(self, deps: AuthDeps, otp: OtpService, tokens: TokenSigner) -> None:
        self._deps, self._otp, self._tokens = deps, otp, tokens
        self._sessions, self._activation = SessionService(deps), Activation(deps)

    async def verify(self, request: VerifyRequest) -> LoggedIn:
        deps = self._deps
        async with deps.db.transaction() as session:
            challenge = (await session.execute(_CHALLENGE, {"id": request.challenge_id})).first()
        if challenge is None or challenge.installation_id != request.installation_id:
            raise AppError(OTP_INVALID, "no such challenge for this installation")
        await self._limit(challenge.phone_hash, request)
        async with deps.db.transaction() as session:  # committed even when the code is wrong
            refused = await self._check(session, challenge, request.code)
            outcome = refused or await self._login(session, challenge, request)
        if isinstance(outcome, AppError):
            raise outcome
        return outcome

    async def _limit(self, phone_hash: str, request: VerifyRequest) -> None:
        if self._deps.limiter is None:
            return
        device = self._deps.keys.phone.digest(
            "ip_device", f"{request.ip}|{request.installation_id}"
        )
        await self._deps.limiter.check(
            LimitClass.AUTH,
            [
                Bucket(PER_IDENTIFIER, f"phone:{phone_hash}"),
                Bucket(PER_IP_DEVICE, f"auth:{device}"),
            ],
        )

    async def _check(self, session: AsyncSession, challenge: Any, code: str) -> AppError | None:
        """None when the code is right; the error to raise after commit otherwise."""
        current = (await session.execute(_LOCK, {"id": challenge.id})).one()
        if current.status == "locked":
            return AppError(OTP_LOCKED, "too many wrong codes")
        if current.status != "pending" or challenge.purpose != "login":
            return AppError(OTP_INVALID, "challenge is not pending")
        if self._deps.clock.now() >= challenge.expires_at:
            await session.execute(
                _ATTEMPT, {"id": challenge.id, "attempts": current.attempts, "status": "expired"}
            )
            return AppError(OTP_INVALID, "challenge expired")
        expected = self._otp.code_hmac(challenge.id, code)
        if hmac.compare_digest(expected, challenge.code_hmac):
            return None
        attempts, limit = (
            current.attempts + 1,
            int(self._deps.config.value("auth.otp.max_attempts")),
        )
        status = "locked" if attempts >= limit else "pending"
        await session.execute(
            _ATTEMPT, {"id": challenge.id, "attempts": attempts, "status": status}
        )
        if status == "locked":
            return AppError(OTP_LOCKED, "too many wrong codes")
        return AppError(OTP_INVALID, "wrong code", details={"attempts_left": limit - attempts})

    async def _login(
        self, session: AsyncSession, challenge: Any, request: VerifyRequest
    ) -> AppError | LoggedIn:
        now = self._deps.clock.now()
        await session.execute(_VERIFIED, {"id": challenge.id, "now": now})
        phone = self._otp.phone_of(challenge.id, challenge.phone_enc)
        user = (await session.execute(_USER, {"phone": phone})).first()
        next_step = "none"
        if user is None:
            refused = await self._admit(session, challenge)
            if refused is not None:
                return refused
            user_id = uuid7()
            await session.execute(_NEW_USER, {"id": user_id, "phone": phone, "now": now})
            await session.execute(_OFF_WAITLIST, {"phone": challenge.phone_hash})
            user = (await session.execute(_USER, {"phone": phone})).one()
        elif await self._recycled(session, user, request.installation_id):
            next_step = "confirm_owner"
        if next_step == "confirm_owner":  # the account stays idle until its owner answers
            scope = OWNER_CHECK
        else:
            await session.execute(_SEEN, {"id": user.id, "now": now})
            scope = scope_of(user)
        if next_step == "none":
            next_step = await self._activation.next_step(session, user)
        login = Login(user.id, scope, request.installation_id, request.device, request.ip)
        issued = await self._sessions.create(session, login)
        token, expires_at = self._tokens.issue(user.id, issued.session_id, scope, user.age_band)
        expires_in = int((expires_at - now).total_seconds())
        return LoggedIn(token, issued.refresh_token, expires_in, next_step, user.id, user.status)

    async def _admit(self, session: AsyncSession, challenge: Any) -> AppError | None:
        """Closed beta: a new account needs the challenge's invite and a free place (AC-AUTH-14);
        a number that meets a full beta goes on the waitlist."""
        config, now, invite_id = self._deps.config, self._deps.clock.now(), challenge.invite_id
        if not config.value("beta.invite_only"):
            return None
        active = (await session.execute(ACTIVE_THIS_MONTH, {"now": now})).scalar_one()
        if active >= int(config.value("beta.max_active_users")):
            waiting = {"phone": challenge.phone_hash, "invite": invite_id, "now": now}
            await session.execute(WAITLIST, waiting)
            return AppError(BETA_FULL, "closed beta is full; the number is on the waitlist")
        used = (await session.execute(_USE_INVITE, {"id": invite_id, "now": now})).first()
        if invite_id is None or used is None:
            return AppError(INVITE_INVALID, "a new account needs a valid invite code")
        return None

    async def _recycled(self, session: AsyncSession, user: Any, installation: UUID) -> bool:
        idle = timedelta(days=int(self._deps.config.value("auth.recycled_number.inactive_days")))
        last = user.last_active_at
        if last is None or self._deps.clock.now() - last < idle:
            return False
        params = {"user": user.id, "inst": installation}
        return not bool((await session.execute(_USED_HERE, params)).scalar_one())
