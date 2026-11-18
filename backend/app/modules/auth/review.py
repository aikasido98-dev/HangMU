"""The static code of a store review account (02 DEC-046, 10 HM-AUTH-507, 19 R5; ASM-402).

Apple and Google reviewers sign in to the business's own +84 number with a static code instead of
an SMS. Only its HMAC is kept; a new code is drawn before each store submission and shown once to
the staff member who rotated it (the admin endpoint of 19 calls ``rotate``). The account never
switches itself off (Google needs access at any time).
"""

from __future__ import annotations

import secrets
from uuid import UUID

from sqlalchemy import text

from app.core.audit import SYSTEM, Actor, AuditEntry, AuditWriter

from .otp import AuthDeps, OtpService

_ROTATE = text(
    "INSERT INTO review_accounts (user_id, code_hmac, rotated_at, rotated_by)"
    " VALUES (:user, :code, :now, :staff) ON CONFLICT (user_id) DO UPDATE"
    " SET code_hmac = EXCLUDED.code_hmac, rotated_at = EXCLUDED.rotated_at,"
    " rotated_by = EXCLUDED.rotated_by"
)


class ReviewAccounts:
    def __init__(self, deps: AuthDeps, otp: OtpService) -> None:
        self._deps, self._otp, self._audit = deps, otp, AuditWriter(deps.clock)

    async def rotate(self, user_id: UUID, staff_id: UUID | None = None) -> str:
        """A new static code for this account, to show once; the previous one stops working."""
        length = int(self._deps.config.value("auth.otp.length"))
        code = f"{secrets.randbelow(10**length):0{length}d}"
        params = {
            "user": user_id,
            "code": self._otp.review_hmac(code),
            "now": self._deps.clock.now(),
            "staff": staff_id,
        }
        actor = Actor("staff", staff_id) if staff_id else SYSTEM
        async with self._deps.db.transaction() as session:
            await session.execute(_ROTATE, params)
            await self._audit.record(
                session,
                AuditEntry(
                    "auth.review_code_rotated", actor, target_type="user", target_id=str(user_id)
                ),
            )
        return code
