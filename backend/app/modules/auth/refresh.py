"""Refresh rotation (spec 10 §10.3 mục 2, §10.4; AC-AUTH-12; HM-AUTH-011; HM-SEC-505).

Each refresh token works once. Using it locks its row, stores a new token (same family, sliding
``auth.refresh_token.ttl_days`` within the session's absolute lifetime) and signs an access token
for the account as it is now (scope and age band). The new pair is kept encrypted on the old row:
a second request with the same token within ``auth.refresh.grace_seconds`` waits on the row lock
and gets the same pair (single-flight). Any later use is a reuse: every session of the user is
revoked (``refresh_reuse``), the reuse is audited and logged in the legal store, and the caller gets
``AUTH_REFRESH_REUSED``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import timedelta
from typing import Any
from uuid import uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.errors import AppError, CoreError

from .guard import Guard
from .login import scope_of
from .otp import AuthDeps
from .sessions import SessionService
from .tokens import OWNER_CHECK, TokenSigner, new_refresh_token, refresh_token_hash

_TOKEN = text(
    "SELECT t.id, t.session_id, t.family_id, t.used_at, t.expires_at, t.grace_enc, s.user_id,"
    " s.scope, s.revoked_at, s.absolute_expires_at FROM refresh_tokens t JOIN sessions s"
    " ON s.id = t.session_id WHERE t.token_hash = :hash FOR UPDATE OF t"
)
_USER = text(
    "SELECT id, status, age_band, deletion_scheduled_for, guardian_pending_lock"
    " FROM users WHERE id = :id"
)
_NEW = text(
    "INSERT INTO refresh_tokens (id, session_id, token_hash, family_id, expires_at, created_at)"
    " VALUES (:id, :session, :hash, :family, :expires, :now)"
)
_USED = text(
    "UPDATE refresh_tokens SET used_at = :now, replaced_by = :new, grace_enc = :grace"
    " WHERE id = :id"
)
_FORGET_GRACE = text("UPDATE refresh_tokens SET grace_enc = NULL WHERE replaced_by = :id")
_TOUCH = text("UPDATE sessions SET last_seen_at = :now, scope = :scope WHERE id = :id")
_LIVE = text("SELECT id FROM sessions WHERE user_id = :user AND revoked_at IS NULL")


@dataclass(frozen=True, slots=True)
class Refreshed:
    access_token: str
    refresh_token: str
    expires_in: int

    def as_json(self) -> dict[str, Any]:
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_in": self.expires_in,
        }


class RefreshService:
    def __init__(self, deps: AuthDeps, tokens: TokenSigner, guard: Guard) -> None:
        self._deps, self._tokens, self._guard = deps, tokens, guard
        self._sessions = SessionService(deps)
        self._audit = AuditWriter(deps.clock)

    async def refresh(self, token: str, ip: str | None) -> Refreshed:
        revoked: list[Any] = []
        async with self._deps.db.transaction() as session:
            row = (await session.execute(_TOKEN, {"hash": refresh_token_hash(token)})).first()
            outcome = await self._outcome(session, row, ip, revoked)
        await self._guard.forget(revoked)
        if isinstance(outcome, AppError):
            raise outcome
        return outcome

    async def _outcome(
        self, session: AsyncSession, row: Any, ip: str | None, revoked: list[Any]
    ) -> AppError | Refreshed:
        now = self._deps.clock.now()
        if row is None:
            return AppError(CoreError.AUTH_REFRESH_INVALID, "unknown refresh token")
        if row.revoked_at is not None or row.absolute_expires_at <= now:
            return AppError(CoreError.AUTH_SESSION_REVOKED, "session is no longer active")
        if row.used_at is not None:
            grace = timedelta(seconds=int(self._deps.config.value("auth.refresh.grace_seconds")))
            if row.grace_enc is not None and now < row.used_at + grace:
                pair = self._deps.keys.fields.decrypt(row.grace_enc, context=_grace(row.id))
                return Refreshed(**json.loads(pair))
            revoked += await self._reuse(session, row, ip)
            return AppError(CoreError.AUTH_REFRESH_REUSED, "refresh token used twice")
        if row.expires_at <= now:
            return AppError(CoreError.AUTH_REFRESH_INVALID, "refresh token expired")
        return await self._rotate(session, row)

    async def _rotate(self, session: AsyncSession, row: Any) -> Refreshed:
        now = self._deps.clock.now()
        user = (await session.execute(_USER, {"id": row.user_id})).one()
        scope = OWNER_CHECK if row.scope == OWNER_CHECK else scope_of(user)  # ASM-399
        new_id, (token, token_hash) = uuid7(), new_refresh_token()
        ttl = timedelta(days=int(self._deps.config.value("auth.refresh_token.ttl_days")))
        await session.execute(
            _NEW,
            {
                "id": new_id,
                "session": row.session_id,
                "hash": token_hash,
                "family": row.family_id,
                "expires": min(now + ttl, row.absolute_expires_at),
                "now": now,
            },
        )
        access, expires_at = self._tokens.issue(user.id, row.session_id, scope, user.age_band)
        pair = Refreshed(access, token, int((expires_at - now).total_seconds()))
        grace = self._deps.keys.fields.encrypt(json.dumps(pair.as_json()), context=_grace(row.id))
        await session.execute(_USED, {"id": row.id, "now": now, "new": new_id, "grace": grace})
        await session.execute(_FORGET_GRACE, {"id": row.id})  # the pair before this one is dead
        await session.execute(_TOUCH, {"id": row.session_id, "now": now, "scope": scope})
        return pair

    async def _reuse(self, session: AsyncSession, row: Any, ip: str | None) -> list[Any]:
        """A used token came back after the grace window: treat the family as stolen."""
        live = list((await session.execute(_LIVE, {"user": row.user_id})).scalars())
        await self._sessions.revoke(session, live, "refresh_reuse")
        await self._sessions.log(session, row.user_id, row.session_id, "refresh_reuse", ip)
        await self._audit.record(
            session,
            AuditEntry(
                "auth.refresh_reuse_detected",
                Actor("user", row.user_id),
                result="denied",
                target_type="session",
                target_id=str(row.session_id),
            ),
        )
        return live


def _grace(token_id: Any) -> str:
    return f"refresh_tokens.grace:{token_id}"
