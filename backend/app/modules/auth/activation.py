"""Onboarding steps and the activation of a pending account (spec 10 HM-AUTH-009, §10.4).

The steps run in order: AUTH-08 identity (``dob``), the guardian flow under 16 (``guardian``,
22.3, slice 17), AUTH-09 consents (``consents``), AUTH-03 nickname (``nickname``). Choosing the
nickname ends onboarding: the account becomes ``active`` in that transaction, with the audit entry
``auth.activated`` and the event ``user.registered`` (10.4, P-G G.6). No API sets ``status``
directly (HM-AUTH-014).
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.outbox import NewEvent, OutboxWriter
from app.modules.privacy.consents import GUARDIAN_BANDS, ConsentService

from .otp import AuthDeps

_ACTIVATE = text(
    "UPDATE users SET status = 'active' WHERE id = :id AND status = 'pending_verification'"
    " RETURNING id"
)


class Activation:
    def __init__(self, deps: AuthDeps) -> None:
        self._consents = ConsentService(deps.db, deps.clock)
        self._audit, self._outbox = AuditWriter(deps.clock), OutboxWriter(deps.clock)

    async def next_step(self, session: AsyncSession, user: Any) -> str:
        """``next_step`` of a user row with ``id``, ``status``, ``age_band``, ``birth_date_enc``."""
        if user.status != "pending_verification":
            return "none"
        if user.birth_date_enc is None:
            return "dob"
        if user.age_band in GUARDIAN_BANDS:
            return "guardian"
        if not await self._consents.has_required(session, user.id):
            return "consents"
        return "nickname"

    async def activate(self, session: AsyncSession, user_id: UUID) -> bool:
        """End onboarding; ``False`` when the account was not pending."""
        if (await session.execute(_ACTIVATE, {"id": user_id})).first() is None:
            return False
        await self._audit.record(
            session,
            AuditEntry(
                "auth.activated", Actor("user", user_id), target_type="user", target_id=str(user_id)
            ),
        )
        await self._outbox.add(
            session,
            NewEvent(
                "user.registered",
                "user",
                user_id,
                {"user_id": user_id},
                f"user.registered:{user_id}",
            ),
        )
        return True
