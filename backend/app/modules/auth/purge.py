"""Hourly housekeeping of chapter 10, run by the scheduler (10.3 mục 10, §10.7; ASM-396).

- An account still ``pending_verification`` ``auth.unverified_purge_hours`` after it was created
  is deleted for good with its refresh tokens, sessions and consents (TC-AUTH-012). Its rows in
  ``legal.login_events`` stay: the legal store outlives accounts on purpose (HM-DATA-209, 20.3.4).
  No audit row or event names the account, since nothing may point at it afterwards.
- OTP challenges are deleted 24 hours after they were created (§10.7, 20.3.4).

Accounts are taken in batches with ``FOR UPDATE SKIP LOCKED``, so one finishing onboarding at that
moment (which locks its row first) is either activated or purged, never half of each.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any, Protocol

from sqlalchemy import text

from app.core.clock import Clock
from app.core.db import Database
from app.modules.privacy.consents import erase_consents

OTP_KEPT = timedelta(hours=24)  # 10 §10.7 "Xóa sau 24 giờ"; the registry has no number for it
BATCH = 500  # technical: accounts per transaction, keeps locks short

_STALE = text(
    "SELECT id FROM users WHERE status = 'pending_verification' AND created_at < :before"
    " ORDER BY created_at LIMIT :batch FOR UPDATE SKIP LOCKED"
)
_TOKENS = text(
    "DELETE FROM refresh_tokens WHERE session_id IN"
    " (SELECT id FROM sessions WHERE user_id = ANY(:ids))"
)
_SESSIONS = text("DELETE FROM sessions WHERE user_id = ANY(:ids)")
_USERS = text("DELETE FROM users WHERE id = ANY(:ids)")
_OTP = text("DELETE FROM otp_challenges WHERE created_at < :before")
_VOLUME = text("DELETE FROM sms_hourly_volume WHERE hour_start < :before")
VOLUME_KEPT = timedelta(days=8)  # technical: the 7-day baseline of HM-AUTH-006 plus this day


class Values(Protocol):
    def value(self, key: str) -> Any: ...


class AccountPurge:
    def __init__(self, db: Database, clock: Clock, config: Values) -> None:
        self._db, self._clock, self._config = db, clock, config

    async def pending_accounts(self) -> int:
        hours = int(self._config.value("auth.unverified_purge_hours"))
        before, purged = self._clock.now() - timedelta(hours=hours), 0
        while True:
            async with self._db.transaction() as session:
                stale = {"before": before, "batch": BATCH}
                ids = list((await session.execute(_STALE, stale)).scalars())
                if ids:
                    await session.execute(_TOKENS, {"ids": ids})
                    await session.execute(_SESSIONS, {"ids": ids})
                    await erase_consents(session, ids)
                    await session.execute(_USERS, {"ids": ids})
            purged += len(ids)
            if len(ids) < BATCH:
                return purged

    async def sms_volume(self) -> int:
        async with self._db.transaction() as session:
            deleted = await session.execute(_VOLUME, {"before": self._clock.now() - VOLUME_KEPT})
        return int(getattr(deleted, "rowcount", 0))

    async def otp_challenges(self) -> int:
        async with self._db.transaction() as session:
            deleted = await session.execute(_OTP, {"before": self._clock.now() - OTP_KEPT})
        return int(getattr(deleted, "rowcount", 0))
