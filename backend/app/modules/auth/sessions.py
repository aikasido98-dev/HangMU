"""Sessions and refresh tokens (spec 10 §10.3 mục 2, 4, 7; §10.4; HM-AUTH-011, HM-SEC-505).

A session is one signed-in installation. Creating one stores a refresh token (SHA-256 only), writes
the login to the legal store (``legal.login_events``, chapter 20) and emits ``session.created`` with
``new_installation`` for the security notice of 17_NOTI. Above ``auth.session.max_active`` active
sessions the least recently used one is revoked with ``session_limit`` (TC-AUTH-009). A refresh
token lives ``auth.refresh_token.ttl_days`` but never past the session's
``auth.session.absolute_ttl_days``. Revoking writes ``auth.session_revoked`` to the audit log and
``session.revoked`` to the outbox in the caller's transaction.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import SYSTEM, AuditEntry, AuditWriter
from app.core.outbox import NewEvent, OutboxWriter

from .otp import AuthDeps
from .tokens import new_refresh_token

_SEEN_BEFORE = text(
    "SELECT EXISTS (SELECT 1 FROM sessions WHERE user_id = :user AND installation_id = :inst)"
)
_INSERT_SESSION = text(
    "INSERT INTO sessions (id, user_id, installation_id, platform, device_model, os_version,"
    " app_version, scope, created_at, last_seen_at, absolute_expires_at) VALUES (:id, :user,"
    " :inst, :platform, :model, :os, :app, :scope, :now, :now, :absolute)"
)
_INSERT_REFRESH = text(
    "INSERT INTO refresh_tokens (id, session_id, token_hash, family_id, expires_at, created_at)"
    " VALUES (:id, :session, :hash, :family, :expires, :now)"
)
_LOGIN_EVENT = text(
    "INSERT INTO legal.login_events (id, user_id, session_id, event, ip, occurred_at)"
    " VALUES (:id, :user, :session, :event, CAST(:ip AS inet), :now)"
)
_OVER_LIMIT = text(
    "SELECT id FROM sessions WHERE user_id = :user AND revoked_at IS NULL"
    " ORDER BY last_seen_at DESC, id DESC OFFSET :keep FOR UPDATE"
)
_ACTIVE_OF = text(
    "SELECT id, platform, device_model, app_version, created_at, last_seen_at FROM sessions"
    " WHERE user_id = :user AND revoked_at IS NULL AND absolute_expires_at > :now"
    " ORDER BY last_seen_at DESC, id DESC"
)
_REVOKE = text(
    "UPDATE sessions SET revoked_at = :now, revoke_reason = :reason"
    " WHERE id = ANY(:ids) AND revoked_at IS NULL RETURNING id, user_id"
)


@dataclass(frozen=True, slots=True)
class Device:
    platform: str  # ios | android
    app_version: str
    model: str | None = None
    os_version: str | None = None


@dataclass(frozen=True, slots=True)
class Login:
    user_id: UUID
    scope: str
    installation_id: UUID
    device: Device
    ip: str | None


@dataclass(frozen=True, slots=True)
class IssuedSession:
    session_id: UUID
    refresh_token: str
    refresh_expires_at: datetime
    new_installation: bool


class SessionService:
    def __init__(self, deps: AuthDeps) -> None:
        self._config, self._clock = deps.config, deps.clock
        self._audit, self._outbox = AuditWriter(deps.clock), OutboxWriter(deps.clock)

    async def create(self, session: AsyncSession, login: Login) -> IssuedSession:
        now, user_id, device = self._clock.now(), login.user_id, login.device
        params = {"user": user_id, "inst": login.installation_id}
        seen = bool((await session.execute(_SEEN_BEFORE, params)).scalar_one())
        session_id = uuid7()
        absolute = now + timedelta(days=int(self._config.value("auth.session.absolute_ttl_days")))
        await session.execute(
            _INSERT_SESSION,
            {
                **params,
                "id": session_id,
                "platform": device.platform,
                "model": device.model,
                "os": device.os_version,
                "app": device.app_version,
                "scope": login.scope,
                "now": now,
                "absolute": absolute,
            },
        )
        token, token_hash = new_refresh_token()
        refresh_ttl = timedelta(days=int(self._config.value("auth.refresh_token.ttl_days")))
        expires = min(now + refresh_ttl, absolute)
        await session.execute(
            _INSERT_REFRESH,
            {
                "id": uuid7(),
                "session": session_id,
                "hash": token_hash,
                "family": uuid7(),
                "expires": expires,
                "now": now,
            },
        )
        await self.log(session, user_id, session_id, "login", login.ip)
        keep = int(self._config.value("auth.session.max_active"))
        over = (await session.execute(_OVER_LIMIT, {"user": user_id, "keep": keep})).scalars()
        await self.revoke(session, list(over), "session_limit")
        payload = {"session_id": session_id, "user_id": user_id, "new_installation": not seen}
        await self._outbox.add(
            session,
            NewEvent("session.created", "session", session_id, payload, f"session:{session_id}"),
        )
        return IssuedSession(session_id, token, expires, not seen)

    async def active(self, session: AsyncSession, user_id: UUID) -> list[Any]:
        """Active sessions of a user, most recently used first (AUTH-11)."""
        params = {"user": user_id, "now": self._clock.now()}
        return list((await session.execute(_ACTIVE_OF, params)).all())

    async def revoke(self, session: AsyncSession, session_ids: Sequence[UUID], reason: str) -> int:
        """Revoke active sessions; already revoked ones are left as they are."""
        if not session_ids:
            return 0
        now = self._clock.now()
        params = {"ids": list(session_ids), "reason": reason, "now": now}
        revoked = (await session.execute(_REVOKE, params)).all()
        for row in revoked:
            await self._audit.record(
                session,
                AuditEntry(
                    "auth.session_revoked",
                    SYSTEM,
                    target_type="session",
                    target_id=str(row.id),
                    reason_code=reason,
                ),
            )
            await self._outbox.add(
                session,
                NewEvent(
                    "session.revoked",
                    "session",
                    row.id,
                    {"session_id": row.id, "user_id": row.user_id, "reason": reason},
                    f"session:{row.id}:revoked",
                ),
            )
        return len(revoked)

    async def log(
        self, session: AsyncSession, user_id: UUID, session_id: UUID, event: str, ip: str | None
    ) -> None:
        """One row of the login log kept in the legal store (20 §20.3.4)."""
        params = {
            "id": uuid7(),
            "user": user_id,
            "session": session_id,
            "event": event,
            "ip": ip,
            "now": self._clock.now(),
        }
        await session.execute(_LOGIN_EVENT, params)
