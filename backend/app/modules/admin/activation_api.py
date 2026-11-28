"""Activation of an invited person: link, code, a FIDO2 key (spec 19.6, S9; ADM-01; DEC-067 items
4, 14). Only the BFF calls these, from inside the allowlist (S3). An invite serves once, so a repeat
is refused like any spent invite and the BFF sends the person to sign in: natural idempotency."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.core.ratelimit import LimitClass, limit_class_of

from .gate import AdminRoute
from .invites import Invites
from .staff import StaffGuard

router = APIRouter(prefix="/api/v1/admin/staff", route_class=AdminRoute)
ADMIN = limit_class_of(LimitClass.ADMIN)


class ActivationStart(BaseModel):
    token: str = Field(min_length=20, max_length=200)


class Activation(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    activation_code: str = Field(min_length=8, max_length=8)
    challenge_id: UUID
    attestation: dict[str, Any] = Field(description="PublicKeyCredential as JSON (WebAuthn L3)")
    declared_user_id: UUID | None = None


def _invites(request: Request) -> Invites:
    guard: StaffGuard = request.app.state.staff_guard
    guard.client_ip(request)
    invites: Invites = request.app.state.invites
    return invites


@router.post("/activations/options", openapi_extra=ADMIN)
async def staff_activation_options(request: Request, body: ActivationStart) -> Any:
    return await _invites(request).options(body.token)


@router.post("/activations", status_code=201, openapi_extra=ADMIN)
async def activate_staff(request: Request, body: Activation) -> Any:
    invites = _invites(request)
    staff = await invites.activate(
        body.token, body.activation_code, body.challenge_id, body.attestation, body.declared_user_id
    )
    async with request.app.state.database.transaction() as session:
        guard: StaffGuard = request.app.state.staff_guard
        return {"staff": await guard.describe(session, staff)}
