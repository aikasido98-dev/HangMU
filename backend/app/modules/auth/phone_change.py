"""AUTH-14: change the number while signed in (10 HM-AUTH-015, §10.6, TC-AUTH-011; ASM-401).

``start`` sends one code to the new number and one to the current number, both bound to the
caller's installation, and answers their ids. ``verify`` needs both codes; a wrong one spends
neither. Whether the new number already belongs to another account is looked at only once both
codes are right, and then answers the same ``AUTH_PHONE_INVALID`` as any unusable number, with
nothing changed. On success the number changes, every other session is revoked (``phone_changed``),
with audit ``auth.phone_changed`` and event ``user.phone_changed`` (the security notice of 17_NOTI
goes to every device). Someone who no longer receives codes on the old number goes through support
(19_ADM HM-ADM-512).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy import text

from app.core.errors import AppError, CoreError

from .otp import PHONE_INVALID, AuthDeps, OtpRequest, OtpService

_WHO = text(
    "SELECT u.phone_e164, s.installation_id FROM users u JOIN sessions s ON s.user_id = u.id"
    " WHERE u.id = :user AND s.id = :session"
)


@dataclass(frozen=True, slots=True)
class PhoneChallenges:
    new: UUID
    old: UUID
    resend_after_seconds: int


class PhoneChange:
    def __init__(self, deps: AuthDeps, otp: OtpService) -> None:
        self._deps, self._otp = deps, otp

    async def _who(self, user_id: UUID, session_id: UUID) -> Any:
        async with self._deps.db.transaction() as session:
            who = (await session.execute(_WHO, {"user": user_id, "session": session_id})).one()
        if who.phone_e164 is None:
            raise AppError(CoreError.STATE_TRANSITION_INVALID, "the account has no number")
        return who

    async def start(
        self, caller: tuple[UUID, UUID], new_phone: str, ip: str | None
    ) -> PhoneChallenges:
        who = await self._who(*caller)
        if new_phone == who.phone_e164:
            raise AppError(PHONE_INVALID, "that is already the account's number")
        to_new = OtpRequest(new_phone, who.installation_id, ip, purpose="phone_change_new")
        to_old = OtpRequest(who.phone_e164, who.installation_id, ip, purpose="phone_change_old")
        new, old = await self._otp.start(to_new), await self._otp.start(to_old)
        return PhoneChallenges(new.challenge_id, old.challenge_id, new.resend_after_seconds)
