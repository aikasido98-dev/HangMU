"""``/admin/me`` and ``/admin/auth/logout`` (spec 19.6; ADM-01). Every admin route answers only
through the BFF and inside the allowlist (19 S3, DEC-067 item 3)."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.ratelimit import LimitClass, limit_class_of

from .gate import AdminRoute
from .staff import StaffCaller, any_staff

router = APIRouter(prefix="/api/v1/admin", route_class=AdminRoute)
Staff = Annotated[StaffCaller, Depends(any_staff)]

_ME = text("SELECT id, display_name, status, declared_user_id FROM staff_users WHERE id = :id")


def actor(caller: StaffCaller) -> Actor:
    return Actor("staff", caller.staff_id, tuple(sorted(caller.grants.roles)))


@router.get("/me", openapi_extra=limit_class_of(LimitClass.ADMIN))
async def read_staff_me(request: Request, caller: Staff) -> Any:
    """Who is signed in, with roles and permissions so the portal hides what they may not do
    (HM-ADM-514); the server still checks every request."""
    async with request.app.state.database.transaction() as session:
        staff = (await session.execute(_ME, {"id": caller.staff_id})).one()
    idle = int(request.app.state.config.value("adm.session.idle_timeout_minutes"))
    return {
        "staff": {"id": staff.id, "display_name": staff.display_name, "status": staff.status},
        "roles": sorted(caller.grants.roles),
        "permissions": sorted(caller.grants.permissions),
        "declared_user_id": staff.declared_user_id,
        "session_expires_at": caller.expires_at,
        "session_idle_seconds": idle * 60,  # the session clock of every screen (19.5)
    }


@router.post("/auth/logout", status_code=204, openapi_extra=limit_class_of(LimitClass.ADMIN))
async def staff_logout(request: Request, caller: Staff) -> Response:
    """Ends this session; once ended, the next call is refused like any ended session (19.6)."""
    state = request.app.state
    async with state.database.transaction() as session:
        await state.staff_sessions.end(session, caller.session_id, "logout")
        entry = AuditEntry("staff.logout", actor(caller), session_id=caller.session_id)
        await AuditWriter(state.clock).record(session, entry)
    return Response(status_code=204)
