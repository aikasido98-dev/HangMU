"""Staff sessions, permissions and the guard of ``/api/v1/admin`` (spec 19 S1, S3–S6, S8;
HM-ADM-501, 502; DEC-067 items 3, 5).

A staff session is a random token the BFF keeps in the ``__Host-hm_adm`` cookie; the database holds
only its SHA-256. Every request is checked: idle longer than ``adm.session.idle_timeout_minutes``,
or older than ``adm.session.max_hours``, ends the session with ``401 ADM_SESSION_EXPIRED``.
Sensitive commands also need the last WebAuthn check within ``adm.stepup.max_age_minutes``
(``401 ADM_STEP_UP_REQUIRED``).

Only the BFF reaches these routes: a request without the BFF key, or from an address outside
``adm.network.allowlist``, gets the router's own 404 (S3, gate.py), so nothing reveals the portal.
An ended session is written down before the refusal, so it never comes back. Background refreshes
(``X-Hm-Background: 1``) do not count as activity, so an unattended screen still goes idle (S5).
App tokens never open an admin session (S1). Permissions are the union of the active roles' rows of
``role_permissions``, read from the database and cached ``cache.staff_permissions.ttl_seconds``;
revoking a role also revokes the person's sessions (S8), so the cache never outlives a revocation.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import secrets
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error

SESSION_EXPIRED = register_error("ADM_SESSION_EXPIRED", HTTPStatus.UNAUTHORIZED)
STEP_UP_REQUIRED = register_error("ADM_STEP_UP_REQUIRED", HTTPStatus.UNAUTHORIZED)

SCHEME = "staff"
BFF_KEY_HEADER = "x-hm-bff-key"
CLIENT_IP_HEADER = "x-hm-client-ip"
CLIENT_ID_HEADER = "x-hm-client-id"  # the browser before sign-in: a hash the BFF makes
BACKGROUND_HEADER = "x-hm-background"  # "1": a refresh nobody asked for (S5)

_OPEN = text(
    "INSERT INTO staff_sessions (id, staff_id, token_hash, created_at, last_activity_at,"
    " last_auth_at, expires_at, ip, user_agent_hash) VALUES (:id, :staff, :hash, :now, :now, :now,"
    " :expires, CAST(:ip AS inet), :agent)"
)
_FIND = text(
    "SELECT s.id, s.staff_id, s.last_activity_at, s.last_auth_at, s.expires_at, s.revoked_at,"
    " u.status FROM staff_sessions s JOIN staff_users u ON u.id = s.staff_id"
    " WHERE s.token_hash = :hash FOR UPDATE OF s"
)
_TOUCH = text("UPDATE staff_sessions SET last_activity_at = :now WHERE id = :id")
_END = text(
    "UPDATE staff_sessions SET revoked_at = :now, revoke_reason = :reason"
    " WHERE id = :id AND revoked_at IS NULL"
)
_END_ALL = text(
    "UPDATE staff_sessions SET revoked_at = :now, revoke_reason = :reason"
    " WHERE staff_id = :staff AND revoked_at IS NULL"
)
_DESCRIBE = text("SELECT id, display_name, status FROM staff_users WHERE id = :id")
_OWNER = text("SELECT staff_id FROM staff_sessions WHERE token_hash = :hash AND revoked_at IS NULL")
_GRANTED = text(
    "SELECT a.role_code, p.permission, p.condition FROM staff_role_assignments a"
    " JOIN role_permissions p ON p.role_code = a.role_code"
    " WHERE a.staff_id = :staff AND a.revoked_at IS NULL"
)


def token_hash(token: str) -> bytes:
    return hashlib.sha256(token.encode()).digest()


@dataclass(frozen=True, slots=True)
class Grants:
    roles: frozenset[str]
    # permission -> the conditions of every role granting it; None is a plain tick (19.3.2)
    permissions: Mapping[str, tuple[dict[str, Any] | None, ...]]


@dataclass(frozen=True, slots=True)
class StaffCaller:
    staff_id: UUID
    session_id: UUID
    grants: Grants
    last_auth_at: datetime
    expires_at: datetime

    def may(self, permission: str) -> bool:
        return permission in self.grants.permissions


class StaffPermissions:
    """The union of a person's active roles; a short cache keeps the matrix off every request."""

    def __init__(self, config: ConfigService, clock: Clock) -> None:
        self._config, self._clock = config, clock
        self._cached: dict[UUID, tuple[datetime, Grants]] = {}

    async def of(self, session: AsyncSession, staff: UUID) -> Grants:
        now = self._clock.now()
        known = self._cached.get(staff)
        if known is not None and known[0] > now:
            return known[1]
        roles: set[str] = set()
        permissions: dict[str, list[dict[str, Any] | None]] = {}
        for row in await session.execute(_GRANTED, {"staff": staff}):
            roles.add(row.role_code)
            permissions.setdefault(row.permission, []).append(row.condition)
        grants = Grants(frozenset(roles), {k: tuple(v) for k, v in permissions.items()})
        ttl = timedelta(seconds=int(self._config.value("cache.staff_permissions.ttl_seconds")))
        self._cached[staff] = (now + ttl, grants)
        return grants

    def forget(self, staff: UUID) -> None:
        """After a change of roles (S8); other processes follow within the cache time."""
        self._cached.pop(staff, None)


class StaffSessions:
    def __init__(self, db: Database, config: ConfigService, clock: Clock) -> None:
        self._db, self._config, self._clock = db, config, clock

    def _minutes(self, key: str) -> timedelta:
        return timedelta(minutes=int(self._config.value(key)))

    async def open(
        self, session: AsyncSession, staff: UUID, ip: str, user_agent: str | None
    ) -> tuple[UUID, str, datetime]:
        """A new session right after a WebAuthn check; returns its id, token and end."""
        now, session_id, token = self._clock.now(), uuid7(), secrets.token_urlsafe(32)
        expires = now + timedelta(hours=int(self._config.value("adm.session.max_hours")))
        agent = hashlib.sha256(user_agent.encode()).digest() if user_agent else None
        params = {"id": session_id, "staff": staff, "hash": token_hash(token), "now": now}
        await session.execute(_OPEN, params | {"expires": expires, "ip": ip, "agent": agent})
        return session_id, token, expires

    async def check(self, session: AsyncSession, token: str, *, touch: bool = True) -> Any:
        """The live session of ``token``, touched unless ``touch`` is false; None when there is
        none. An idle or worn-out one ends here (S5): the caller commits that, then refuses."""
        row = (await session.execute(_FIND, {"hash": token_hash(token)})).first()
        if row is None or row.revoked_at is not None or row.status != "active":
            return None
        now = self._clock.now()
        idle = now - row.last_activity_at > self._minutes("adm.session.idle_timeout_minutes")
        if idle or now >= row.expires_at:
            await session.execute(_END, {"id": row.id, "now": now, "reason": "expired"})
            return None
        if touch:
            await session.execute(_TOUCH, {"id": row.id, "now": now})
        return row

    async def end(self, session: AsyncSession, session_id: UUID, reason: str) -> None:
        await session.execute(_END, {"id": session_id, "now": self._clock.now(), "reason": reason})

    async def end_all(self, session: AsyncSession, staff: UUID, reason: str) -> None:
        params = {"staff": staff, "now": self._clock.now(), "reason": reason}
        await session.execute(_END_ALL, params)

    def require_recent_auth(self, caller: StaffCaller) -> None:
        """Step-up (S6): the last WebAuthn check is recent enough for a sensitive command."""
        if self._clock.now() - caller.last_auth_at > self._minutes("adm.stepup.max_age_minutes"):
            raise AppError(STEP_UP_REQUIRED, "touch the security key again")


class StaffGuard:
    def __init__(
        self,
        db: Database,
        sessions: StaffSessions,
        permissions: StaffPermissions,
        config: ConfigService,
        bff_key: bytes,
    ) -> None:
        self._db, self._sessions, self._permissions = db, sessions, permissions
        self._config, self._bff_key = config, bff_key

    def admit(self, request: Request) -> bool:
        """The BFF's key, and the browser's address it passes on inside the allowlist (S3)."""
        sent = request.headers.get(BFF_KEY_HEADER, "").encode()
        if not sent or not hmac.compare_digest(sent, self._bff_key):
            return False
        try:
            address = ipaddress.ip_address(request.headers.get(CLIENT_IP_HEADER, "").strip())
        except ValueError:
            return False
        allowed = self._config.value("adm.network.allowlist")
        if not any(address in ipaddress.ip_network(block) for block in allowed):
            return False
        request.state.admin_ip = str(address)
        return True

    def client_ip(self, request: Request) -> str:
        """The address the gate admitted (gate.py runs before every admin route)."""
        if getattr(request.state, "admin_ip", None) is None and not self.admit(request):
            raise AppError(CoreError.NOT_FOUND, "not found")
        return str(request.state.admin_ip)

    @staticmethod
    def _token(request: Request) -> str | None:
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        return token.strip() if scheme.lower() == SCHEME and token.strip() else None

    async def subject(self, request: Request) -> str:
        """Whom the rate limit counts: the staff member, or before a session the browser and its
        address (19.6; P-F F.4 counts an app before login the same way)."""
        token = self._token(request)
        if token is not None:
            async with self._db.transaction() as session:
                owner = (await session.execute(_OWNER, {"hash": token_hash(token)})).scalar()
            if owner is not None:
                return f"staff:{owner}"
        browser = request.headers.get(CLIENT_ID_HEADER, "-")
        seen = f"{self.client_ip(request)}|{browser}".encode()
        return "adm:" + hashlib.sha256(seen).hexdigest()

    async def describe(self, session: AsyncSession, staff: UUID) -> dict[str, Any]:
        row = (await session.execute(_DESCRIBE, {"id": staff})).one()
        return {"id": row.id, "display_name": row.display_name, "status": row.status}

    async def caller(self, request: Request) -> StaffCaller:
        self.client_ip(request)
        token = self._token(request)
        if token is None:
            raise AppError(CoreError.AUTH_REQUIRED, "a staff session is required")
        touch = request.headers.get(BACKGROUND_HEADER) != "1"
        async with self._db.transaction() as session:
            row = await self._sessions.check(session, token, touch=touch)
            grants = await self._permissions.of(session, row.staff_id) if row else None
        if row is None or grants is None:  # an ended session is committed as ended first
            raise AppError(SESSION_EXPIRED, "the session ended")
        request.state.staff_id = row.staff_id
        return StaffCaller(row.staff_id, row.id, grants, row.last_auth_at, row.expires_at)


def require(permission: str) -> Callable[[Request], Awaitable[StaffCaller]]:
    """Route dependency: a live staff session holding ``permission`` (HM-ADM-501)."""

    async def dependency(request: Request) -> StaffCaller:
        guard: StaffGuard = request.app.state.staff_guard
        caller = await guard.caller(request)
        if not caller.may(permission):
            raise AppError(CoreError.FORBIDDEN, "this role may not do that")
        return caller

    return dependency


async def any_staff(request: Request) -> StaffCaller:
    """Route dependency: a live staff session, whatever the roles (``GET /admin/me``, logout)."""
    guard: StaffGuard = request.app.state.staff_guard
    return await guard.caller(request)
