"""The AUTH-13 answer: is the idle account behind this recycled number yours? (10.3 mục 8,
HM-AUTH-016, AC-AUTH-13; ASM-399, ASM-400)

Only a live session in ``pending.owner_check`` may answer, and only once. The reply is the next
step; the client then calls ``POST /auth/refresh`` with the refresh token it already holds, so no
token is ever kept in the idempotency store.

- ``mine``: the session takes the account's scope and the account counts as used again.
- ``not_mine``: in one transaction the old account loses the number and is suspended with reason
  ``owner_unverified``, every one of its sessions revoked with ``owner_rejected`` (recovery is
  19_ADM R1); a new ``pending_verification`` account gets the number; the device's refresh tokens
  move to a new session of that account, so its next refresh signs in there (next step ``dob``).
"""

from __future__ import annotations

from typing import Any, Literal
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.errors import AppError, CoreError
from app.core.outbox import NewEvent, OutboxWriter

from .activation import Activation
from .login import scope_of
from .otp import AuthDeps
from .sessions import Device, Login, SessionService
from .tokens import OWNER_CHECK

Decision = Literal["mine", "not_mine"]

_SESSION = text(
    "SELECT id, user_id, scope, installation_id, platform, device_model, os_version,"
    " app_version FROM sessions WHERE id = :id AND revoked_at IS NULL FOR UPDATE"
)
_USER = text(
    "SELECT id, phone_e164, status, age_band, birth_date_enc, deletion_scheduled_for,"
    " guardian_pending_lock FROM users WHERE id = :id FOR UPDATE"
)
_CONFIRMED = text("UPDATE sessions SET scope = :scope WHERE id = :id")
_SEEN = text("UPDATE users SET last_active_at = :now WHERE id = :id")
_UNVERIFIED = text(
    "UPDATE users SET phone_e164 = NULL, status = 'suspended', status_reason = 'owner_unverified'"
    " WHERE id = :id"
)
_NEW_USER = text(
    "INSERT INTO users (id, phone_e164, status, created_at, last_active_at)"
    " VALUES (:id, :phone, 'pending_verification', :now, :now)"
)
_LIVE = text("SELECT id FROM sessions WHERE user_id = :user AND revoked_at IS NULL")
_DROP_TOKENS = text("DELETE FROM refresh_tokens WHERE session_id = :session")
_MOVE_TOKENS = text("UPDATE refresh_tokens SET session_id = :to WHERE session_id = :from")


class OwnerConfirmation:
    def __init__(self, deps: AuthDeps) -> None:
        self._deps = deps
        self._sessions, self._activation = SessionService(deps), Activation(deps)
        self._audit, self._outbox = AuditWriter(deps.clock), OutboxWriter(deps.clock)

    async def answer(
        self,
        session: AsyncSession,
        caller: tuple[UUID, UUID],
        decision: Decision,
        ip: str | None,
    ) -> tuple[str, list[UUID]]:
        """The next step, and the sessions revoked (to drop from the guard cache)."""
        user_id, session_id = caller
        current = (await session.execute(_SESSION, {"id": session_id})).first()
        if current is None or current.scope != OWNER_CHECK or current.user_id != user_id:
            raise AppError(CoreError.STATE_TRANSITION_INVALID, "no ownership question is open")
        user = (await session.execute(_USER, {"id": user_id})).one()
        if decision == "mine":
            await session.execute(_CONFIRMED, {"id": session_id, "scope": scope_of(user)})
            await session.execute(_SEEN, {"id": user_id, "now": self._deps.clock.now()})
            await self._audit.record(
                session,
                AuditEntry(
                    "auth.owner_confirmed",
                    Actor("user", user_id),
                    target_type="session",
                    target_id=str(session_id),
                ),
            )
            return await self._activation.next_step(session, user), []
        return "dob", await self._not_mine(session, user, current, ip)

    async def _not_mine(
        self, session: AsyncSession, old: Any, current: Any, ip: str | None
    ) -> list[UUID]:
        live = list((await session.execute(_LIVE, {"user": old.id})).scalars())
        await session.execute(_UNVERIFIED, {"id": old.id})
        holder, now = uuid7(), self._deps.clock.now()
        await session.execute(_NEW_USER, {"id": holder, "phone": old.phone_e164, "now": now})
        device = Device(
            current.platform, current.app_version, current.device_model, current.os_version
        )
        login = Login(holder, "pending", current.installation_id, device, ip)
        issued = await self._sessions.create(session, login)
        await session.execute(_DROP_TOKENS, {"session": issued.session_id})
        await session.execute(_MOVE_TOKENS, {"to": issued.session_id, "from": current.id})
        await self._sessions.revoke(session, live, "owner_rejected")
        await self._audit.record(
            session,
            AuditEntry(
                "auth.owner_rejected",
                Actor("user", holder),
                target_type="user",
                target_id=str(old.id),
                reason_code="owner_unverified",
            ),
        )
        await self._outbox.add(
            session,
            NewEvent(
                "user.status_changed",
                "user",
                old.id,
                {"user_id": old.id, "status": "suspended", "reason": "owner_unverified"},
                f"user.status_changed:{old.id}:owner_unverified:{current.id}",
            ),
        )
        return live
