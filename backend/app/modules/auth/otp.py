"""OTP challenges: start and resend (spec 10 HM-AUTH-003…007, §10.3 mục 1, §10.4; DEC-001, DEC-060).

Start never looks the account up, so a number with an account and a number without one get the same
answer in the same time (HM-AUTH-003, TC-AUTH-002). An invite code is checked on its own (and the
beta capacity is global); requiring an invite from new accounts happens at verify, once the OTP has
proved the caller holds the number. Limits (HM-AUTH-005): per number ``auth.otp.max_sends_per_hour``
and ``auth.otp.max_sends_per_day``, per IP + installation ``ratelimit.auth.per_ip_device_per_hour``,
all in the ``otp`` class that fails closed without Redis; a new code for the same number needs
``auth.otp.resend_cooldown_seconds``. A new challenge supersedes the pending ones of the number.
Codes are kept as HMAC with the pepper, bound to the challenge (HM-AUTH-004, HM-SEC-503).
"""

from __future__ import annotations

import hmac
import logging
import math
import secrets
from dataclasses import dataclass
from datetime import timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from opentelemetry import metrics
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.crypto import KeyMaterial
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error
from app.core.ratelimit import Bucket, LimitClass, RateLimiter, Rule

from .sms import SentSms, SmsError, SmsSender

PHONE_INVALID = register_error("AUTH_PHONE_INVALID", HTTPStatus.UNPROCESSABLE_CONTENT)
INVITE_INVALID = register_error("AUTH_INVITE_INVALID", HTTPStatus.UNPROCESSABLE_CONTENT)
BETA_FULL = register_error("AUTH_BETA_FULL", HTTPStatus.FORBIDDEN)
OTP_INVALID = register_error("AUTH_OTP_INVALID", HTTPStatus.BAD_REQUEST)
OTP_LOCKED = register_error("AUTH_OTP_LOCKED", HTTPStatus.TOO_MANY_REQUESTS)
RESEND_TOO_SOON = register_error("AUTH_OTP_RESEND_TOO_SOON", HTTPStatus.TOO_MANY_REQUESTS)

# One unaccented GSM-7 segment, no personal data (HM-AUTH-007, 10 §10.10).
SMS_TEXT = (
    "Ma xac thuc Hang MU cua ban la {code}. Het han sau {minutes} phut. Khong chia se ma nay."
)
_log = logging.getLogger("hangmu.auth.otp")
_SURGE = metrics.get_meter("hangmu.auth").create_gauge(
    "hangmu.auth.sms_surge", unit="1", description="1 while SMS volume is above the alert line"
)
PER_HOUR = Rule("auth.otp.max_sends_per_hour", timedelta(hours=1))
PER_DAY = Rule("auth.otp.max_sends_per_day", timedelta(days=1))
PER_IP_DEVICE = Rule("ratelimit.auth.per_ip_device_per_hour", timedelta(hours=1))

_LAST_SENT = text(
    "SELECT max(created_at) FROM otp_challenges WHERE phone_hash = :phone AND purpose = :purpose"
)
_SUPERSEDE = text(
    "UPDATE otp_challenges SET status = 'superseded'"
    " WHERE phone_hash = :phone AND purpose = :purpose AND status = 'pending'"
)
_INSERT = text(
    "INSERT INTO otp_challenges (id, phone_hash, phone_enc, purpose, code_hmac, invite_id,"
    " installation_id, ip_hash, expires_at, created_at) VALUES (:id, :phone, :phone_enc,"
    " :purpose, :code, :invite, :installation, :ip, :expires, :now)"
)
_SENT = text(
    "UPDATE otp_challenges SET sent_via = :via, provider_message_id = :message WHERE id = :id"
)
_UNSENT = text("UPDATE otp_challenges SET status = 'expired' WHERE id = :id")
_RECENT = text(
    "SELECT count(*) AS sent, max(created_at) AS last FROM otp_challenges"
    " WHERE installation_id = :installation AND created_at > :since"
)
SLOWDOWN_WINDOW = SLOWDOWN_CAP = timedelta(hours=1)  # technical bounds of the surge slowdown
_COUNTED = text(
    "INSERT INTO sms_hourly_volume (hour_start, sent) VALUES (date_trunc('hour', :now), 1)"
    " ON CONFLICT (hour_start) DO UPDATE SET sent = sms_hourly_volume.sent + 1"
)
_VOLUME = text(  # this hour, and the same hour on each of the 7 days before (HM-AUTH-006)
    "SELECT coalesce(sum(sent) FILTER (WHERE hour_start = date_trunc('hour', :now)), 0) AS now,"
    " coalesce(sum(sent) FILTER (WHERE hour_start < date_trunc('hour', :now)), 0) / 7.0 AS usual"
    " FROM sms_hourly_volume WHERE hour_start IN (SELECT date_trunc('hour', CAST(:now AS"
    " timestamptz)) - make_interval(days => d) FROM generate_series(0, 7) AS d)"
)
_CHALLENGE = text(
    "SELECT id, phone_hash, phone_enc, purpose, invite_id, installation_id, sent_via,"
    " provider_message_id, status, created_at FROM otp_challenges WHERE id = :id"
)
_TO_CHECK = text(
    "SELECT id, phone_hash, phone_enc, purpose, code_hmac, attempts, status, invite_id,"
    " installation_id, expires_at, sent_via FROM otp_challenges WHERE id = :id"
)
_REVIEW = text(  # the static code of a store review account works for its own number only
    "SELECT r.code_hmac FROM review_accounts r JOIN users u ON u.id = r.user_id"
    " WHERE u.phone_e164 = :phone AND u.status <> 'deleted'"
)
REVIEW = "review_static"  # otp_challenges.sent_via of a review sign-in: no SMS (DEC-046)
_LOCK = text("SELECT status, attempts FROM otp_challenges WHERE id = :id FOR UPDATE")
_ATTEMPT = text("UPDATE otp_challenges SET attempts = :attempts, status = :status WHERE id = :id")
_VERIFIED = text("UPDATE otp_challenges SET status = 'verified', verified_at = :now WHERE id = :id")
_INVITE = text(
    "SELECT id FROM beta_invites WHERE code_hash = :code AND used_count < max_uses"
    " AND (expires_at IS NULL OR expires_at > :now)"
)
WAITLIST = text(  # AC-AUTH-14: who met a full beta, by number hash only (ASM-398)
    "INSERT INTO beta_waitlist (phone_hash, invite_id, created_at) VALUES (:phone, :invite, :now)"
    " ON CONFLICT (phone_hash) DO NOTHING"
)
ACTIVE_THIS_MONTH = text(  # the calendar month in Viet Nam
    "SELECT count(*) FROM users WHERE status IN ('active', 'restricted') AND last_active_at >="
    " date_trunc('month', CAST(:now AS timestamptz) AT TIME ZONE 'Asia/Ho_Chi_Minh')"
    " AT TIME ZONE 'Asia/Ho_Chi_Minh'"
)


@dataclass(frozen=True, slots=True)
class OtpRequest:
    phone_e164: str
    installation_id: UUID
    ip: str | None
    invite_code: str | None = None
    purpose: str = "login"


@dataclass(frozen=True, slots=True)
class StartedChallenge:
    challenge_id: UUID
    resend_after_seconds: int


@dataclass(frozen=True, slots=True)
class AuthDeps:
    """What the auth services share; ``sms`` and ``limiter`` may be absent in local runs."""

    db: Database
    keys: KeyMaterial
    config: ConfigService
    clock: Clock
    sms: SmsSender | None = None
    limiter: RateLimiter | None = None


class OtpService:
    def __init__(self, deps: AuthDeps) -> None:
        self._db, self._keys, self._sms = deps.db, deps.keys, deps.sms
        self._limiter, self._config, self._clock = deps.limiter, deps.config, deps.clock
        self._surging = False  # per process; the alert fires on the way up (ASM-403)

    def phone_hash(self, phone_e164: str) -> str:
        return self._keys.phone.digest("phone", phone_e164)

    async def start(self, request: OtpRequest) -> StartedChallenge:
        phone = self.phone_hash(request.phone_e164)
        await self._cooldown(phone, request.purpose)
        await self._limit(phone, request)
        await self._slow_down(request.installation_id)
        invite = await self._invite(request.invite_code, phone) if request.invite_code else None
        return await self._issue(request, phone, invite, previous=None)

    async def resend(
        self, challenge_id: UUID, installation_id: UUID, ip: str | None
    ) -> StartedChallenge:
        """New code for a challenge of this installation (the old code stops working)."""
        async with self._db.transaction() as session:
            old = (await session.execute(_CHALLENGE, {"id": challenge_id})).one_or_none()
        if old is None or old.installation_id != installation_id or old.status != "pending":
            raise AppError(CoreError.NOT_FOUND, "no pending challenge of this installation")
        phone_e164 = self.phone_of(challenge_id, old.phone_enc)
        await self._cooldown(old.phone_hash, old.purpose)
        request = OtpRequest(phone_e164, installation_id, ip, purpose=old.purpose)
        await self._limit(old.phone_hash, request)
        await self._slow_down(installation_id)
        previous = SentSms(old.sent_via, old.provider_message_id) if old.sent_via else None
        return await self._issue(request, old.phone_hash, old.invite_id, previous=previous)

    async def _cooldown(self, phone: str, purpose: str) -> None:
        cooldown = timedelta(seconds=int(self._config.value("auth.otp.resend_cooldown_seconds")))
        async with self._db.transaction() as session:
            last = (
                await session.execute(_LAST_SENT, {"phone": phone, "purpose": purpose})
            ).scalar()
        wait = (last + cooldown - self._clock.now()).total_seconds() if last else 0
        if wait > 0:
            raise AppError(
                RESEND_TOO_SOON,
                "a new code needs the cooldown",
                details={"retry_after_seconds": math.ceil(wait)},
                headers={"Retry-After": str(math.ceil(wait))},
            )

    async def _limit(self, phone: str, request: OtpRequest) -> None:
        if self._limiter is None:
            return
        device = self._keys.phone.digest("ip_device", f"{request.ip}|{request.installation_id}")
        installation = self._keys.phone.digest("installation", str(request.installation_id))
        await self._limiter.check(
            LimitClass.OTP,
            [
                Bucket(PER_HOUR, f"phone:{phone}"),
                Bucket(PER_DAY, f"phone:{phone}"),
                Bucket(PER_IP_DEVICE, f"otp-send:{device}"),
                Bucket(PER_IP_DEVICE, f"otp-install:{installation}"),  # TC-AUTH-010: any IP
            ],
        )

    async def _invite(self, code: str, phone: str) -> UUID:
        code_hash = self.invite_hash(code)
        now = self._clock.now()
        async with self._db.transaction() as session:
            invite = (await session.execute(_INVITE, {"code": code_hash, "now": now})).scalar()
            active = (await session.execute(ACTIVE_THIS_MONTH, {"now": now})).scalar_one()
            full = active >= int(self._config.value("beta.max_active_users"))
            if invite is not None and full:
                await session.execute(WAITLIST, {"phone": phone, "invite": invite, "now": now})
        if invite is None:
            raise AppError(INVITE_INVALID, "invite code is not valid")
        if full:
            raise AppError(BETA_FULL, "closed beta is full; the number is on the waitlist")
        return UUID(str(invite))

    async def _issue(
        self, request: OtpRequest, phone: str, invite: UUID | None, previous: SentSms | None
    ) -> StartedChallenge:
        length = int(self._config.value("auth.otp.length"))
        ttl = int(self._config.value("auth.otp.ttl_seconds"))
        code = f"{secrets.randbelow(10**length):0{length}d}"
        challenge_id, now = uuid7(), self._clock.now()
        async with self._db.transaction() as session:
            review = None
            if request.purpose == "login":
                params = {"phone": request.phone_e164}
                review = (await session.execute(_REVIEW, params)).scalar()
            if review is None and self._sms is None:
                raise AppError(CoreError.UPSTREAM_UNAVAILABLE, "no SMS provider configured")
            await session.execute(_SUPERSEDE, {"phone": phone, "purpose": request.purpose})
            await session.execute(
                _INSERT,
                {
                    "id": challenge_id,
                    "phone": phone,
                    "phone_enc": self._keys.fields.encrypt(
                        request.phone_e164, context=f"otp_challenges.phone:{challenge_id}"
                    ),
                    "purpose": request.purpose,
                    "code": review or self.code_hmac(challenge_id, code),
                    "invite": invite,
                    "installation": request.installation_id,
                    "ip": self._keys.phone.digest("ip", request.ip) if request.ip else None,
                    "expires": now + timedelta(seconds=ttl),
                    "now": now,
                },
            )
            if review is not None:  # HM-AUTH-507: never a real SMS
                await session.execute(_SENT, {"id": challenge_id, "via": REVIEW, "message": None})
        cooldown = int(self._config.value("auth.otp.resend_cooldown_seconds"))
        if review is not None or self._sms is None:
            return StartedChallenge(challenge_id, cooldown)
        text_ = SMS_TEXT.format(code=code, minutes=ttl // 60)
        try:
            sent = await self._sms.send(
                request.phone_e164, text_, str(challenge_id), previous=previous
            )
        except SmsError:
            async with self._db.transaction() as session:
                await session.execute(_UNSENT, {"id": challenge_id})
            raise AppError(CoreError.UPSTREAM_UNAVAILABLE, "SMS could not be sent") from None
        async with self._db.transaction() as session:
            await session.execute(
                _SENT, {"id": challenge_id, "via": sent.provider, "message": sent.message_id}
            )
            await session.execute(_COUNTED, {"now": now})
        await self._watch_volume()
        return StartedChallenge(challenge_id, cooldown)

    async def _slow_down(self, installation_id: UUID) -> None:
        """While SMS volume surges, each code an installation asks for within the hour waits twice
        as long as the one before it (HM-AUTH-006 "chậm lại tăng dần"; ASM-403)."""
        if not await self.sms_surge():
            return
        now = self._clock.now()
        params = {"installation": installation_id, "since": now - SLOWDOWN_WINDOW}
        async with self._db.transaction() as session:
            recent = (await session.execute(_RECENT, params)).one()
        if recent.sent == 0:
            return
        cooldown = int(self._config.value("auth.otp.resend_cooldown_seconds"))
        gap = min(timedelta(seconds=cooldown * 2 ** (recent.sent - 1)), SLOWDOWN_CAP)
        wait = math.ceil((recent.last + gap - now).total_seconds())
        if wait > 0:
            raise AppError(
                CoreError.RATE_LIMITED,
                "SMS volume is high; this device must wait before the next code",
                details={"retry_after_seconds": wait},
                headers={"Retry-After": str(wait)},
            )

    async def sms_surge(self) -> bool:
        """SMS this hour above ``auth.otp.sms_volume_alert_multiplier`` times the average of the
        same hour over the 7 days before, and at least ``…_min_per_hour`` (HM-AUTH-006, DEC-063)."""
        async with self._db.transaction() as session:
            volume = (await session.execute(_VOLUME, {"now": self._clock.now()})).one()
        multiplier = float(self._config.value("auth.otp.sms_volume_alert_multiplier"))
        floor = int(self._config.value("auth.otp.sms_volume_alert_min_per_hour"))
        return int(volume.now) >= floor and float(volume.now) > multiplier * float(volume.usual)

    async def _watch_volume(self) -> None:
        surge = await self.sms_surge()
        _SURGE.set(int(surge))
        if surge and not self._surging:
            _log.warning("SMS volume surge", extra={"alert": "sms_volume_surge"})
        elif self._surging and not surge:
            _log.info("SMS volume back to usual")
        self._surging = surge

    async def challenge(self, challenge_id: UUID) -> Any:
        """A challenge as ``check`` needs it, or None."""
        async with self._db.transaction() as session:
            return (await session.execute(_TO_CHECK, {"id": challenge_id})).first()

    async def check(
        self, session: AsyncSession, challenge: Any, code: str, purpose: str
    ) -> AppError | None:
        """None when the code is right (``use`` then spends the challenge); otherwise the error
        to raise once the attempt is committed. At ``auth.otp.max_attempts`` wrong codes the
        challenge locks; expired, used, superseded or other-purpose ones are AUTH_OTP_INVALID."""
        current = (await session.execute(_LOCK, {"id": challenge.id})).one()
        if current.status == "locked":
            return AppError(OTP_LOCKED, "too many wrong codes")
        if current.status != "pending" or challenge.purpose != purpose:
            return AppError(OTP_INVALID, "challenge is not pending")
        if self._clock.now() >= challenge.expires_at:
            await session.execute(
                _ATTEMPT, {"id": challenge.id, "attempts": current.attempts, "status": "expired"}
            )
            return AppError(OTP_INVALID, "challenge expired")
        static = challenge.sent_via == REVIEW
        given = self.review_hmac(code) if static else self.code_hmac(challenge.id, code)
        if hmac.compare_digest(given, challenge.code_hmac):
            return None
        attempts = current.attempts + 1
        limit = int(self._config.value("auth.otp.max_attempts"))
        status = "locked" if attempts >= limit else "pending"
        await session.execute(
            _ATTEMPT, {"id": challenge.id, "attempts": attempts, "status": status}
        )
        if status == "locked":
            return AppError(OTP_LOCKED, "too many wrong codes")
        return AppError(OTP_INVALID, "wrong code", details={"attempts_left": limit - attempts})

    async def use(self, session: AsyncSession, challenge_id: UUID) -> None:
        """A checked code works once (AC-AUTH-02)."""
        await session.execute(_VERIFIED, {"id": challenge_id, "now": self._clock.now()})

    def phone_of(self, challenge_id: UUID, phone_enc: str) -> str:
        """The number of a challenge (kept encrypted for its 24 hours, ASM-392)."""
        return self._keys.fields.decrypt(phone_enc, context=f"otp_challenges.phone:{challenge_id}")

    def invite_hash(self, code: str) -> str:
        """How a beta invite code is stored and looked up (case and spaces do not count)."""
        return self._keys.phone.digest("invite", code.strip().upper())

    def review_hmac(self, code: str) -> str:
        return self._keys.otp.digest("review_code", code)

    def code_hmac(self, challenge_id: UUID, code: str) -> str:
        return self._keys.otp.digest("otp", f"{challenge_id}:{code}")
