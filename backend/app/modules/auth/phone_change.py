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
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.errors import AppError, CoreError
from app.core.outbox import NewEvent, OutboxWriter

from .otp import OTP_INVALID, PHONE_INVALID, AuthDeps, OtpRequest, OtpService
from .sessions import SessionService

_WHO = text(
    "SELECT u.phone_e164, s.installation_id FROM users u JOIN sessions s ON s.user_id = u.id"
    " WHERE u.id = :user AND s.id = :session"
)
_TAKEN = text(
    "SELECT EXISTS (SELECT 1 FROM users WHERE phone_e164 = :phone AND status <> 'deleted'"
    " AND id <> :user)"
)
_CHANGE = text("UPDATE users SET phone_e164 = :phone WHERE id = :user")
_OTHERS = text(
    "SELECT id FROM sessions WHERE user_id = :user AND id <> :current AND revoked_at IS NULL"
)


@dataclass(frozen=True, slots=True)
class PhoneChallenges:
    new: UUID
    old: UUID
    resend_after_seconds: int


class PhoneChange:
    def __init__(self, deps: AuthDeps, otp: OtpService) -> None:
        self._deps, self._otp, self._sessions = deps, otp, SessionService(deps)
        self._audit, self._outbox = AuditWriter(deps.clock), OutboxWriter(deps.clock)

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

    async def verify(
        self, caller: tuple[UUID, UUID], challenges: tuple[UUID, UUID], codes: tuple[str, str]
    ) -> list[UUID]:
        """The other sessions revoked (to drop from the guard cache)."""
        who = await self._who(*caller)
        new, old = [await self._otp.challenge(challenge) for challenge in challenges]
        owned = old is not None and old.phone_hash == self._otp.phone_hash(who.phone_e164)
        here = {getattr(c, "installation_id", None) for c in (new, old)} == {who.installation_id}
        if new is None or not owned or not here:
            raise AppError(OTP_INVALID, "no such challenges for this installation")
        try:
            async with self._deps.db.transaction() as session:  # attempts stay even when wrong
                refused = await self._otp.check(
                    session, new, codes[0], "phone_change_new"
                ) or await self._otp.check(session, old, codes[1], "phone_change_old")
                outcome = refused or await self._change(session, caller, (new, old))
        except IntegrityError:  # the number was taken in between
            raise AppError(PHONE_INVALID, "this number cannot be used") from None
        if isinstance(outcome, AppError):
            raise outcome
        return outcome

    async def _change(
        self, session: AsyncSession, caller: tuple[UUID, UUID], challenges: tuple[Any, Any]
    ) -> AppError | list[UUID]:
        (user_id, session_id), (new, old) = caller, challenges
        await self._otp.use(session, new.id)
        await self._otp.use(session, old.id)
        phone = self._otp.phone_of(new.id, new.phone_enc)
        if (await session.execute(_TAKEN, {"phone": phone, "user": user_id})).scalar_one():
            return AppError(PHONE_INVALID, "this number cannot be used")  # TC-AUTH-011
        await session.execute(_CHANGE, {"phone": phone, "user": user_id})
        others = list(
            (await session.execute(_OTHERS, {"user": user_id, "current": session_id})).scalars()
        )
        await self._sessions.revoke(session, others, "phone_changed")
        await self._audit.record(
            session,
            AuditEntry(
                "auth.phone_changed",
                Actor("user", user_id),
                target_type="user",
                target_id=str(user_id),
            ),
        )
        await self._outbox.add(
            session,
            NewEvent(
                "user.phone_changed",
                "user",
                user_id,
                {"user_id": user_id, "sessions_revoked": len(others)},
                f"user.phone_changed:{user_id}:{new.id}",
            ),
        )
        return others
