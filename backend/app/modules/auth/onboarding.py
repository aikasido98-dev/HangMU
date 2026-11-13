"""Onboarding step AUTH-08: legal name and birth date (spec 10 HM-AUTH-009, 010, 501–503; 22.2).

The name (1–100 Unicode characters, kept as typed) and the birth date are stored encrypted at field
level and never shown to anyone else. The server derives ``age_band`` in Vietnam time with the
thresholds ``minr.age.*``; someone born on 29 February has a birthday on 1 March in common years
(HM-AUTH-502, TC-AUTH-007). Under ``minr.age.self_registration_min_years`` the next step is the
guardian flow of 22.3 and the account stays ``pending_verification`` (HM-AUTH-503, AC-AUTH-11).
The step is done once: the birth date is never changed by the user (HM-AUTH-505).
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import Any
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import text

from app.core.config import ConfigService
from app.core.errors import AppError, CoreError

from .otp import AuthDeps

VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")

_USER = text(
    "SELECT status, birth_date_enc FROM users WHERE id = :id AND status <> 'deleted' FOR UPDATE"
)
_SAVE = text(
    "UPDATE users SET full_name_enc = :name, birth_date_enc = :birth, age_band = :band,"
    " age_band_source = 'self_declared' WHERE id = :id"
)


def age_on(birth: date, today: date) -> int:
    """Completed years; a 29 February birthday falls on 1 March in common years."""
    month, day = birth.month, birth.day
    if (month, day) == (2, 29) and not calendar.isleap(today.year):
        month, day = 3, 1
    return today.year - birth.year - ((today.month, today.day) < (month, day))


def age_band(birth: date, today: date, config: ConfigService) -> str:
    age = age_on(birth, today)
    if age < int(config.value("minr.age.teen_min_years")):
        return "under_13"
    if age < int(config.value("minr.age.self_registration_min_years")):
        return "13_15"
    if age < int(config.value("minr.age.adult_years")):
        return "16_17"
    return "18_plus"


@dataclass(frozen=True, slots=True)
class IdentityDone:
    age_band: str
    next_step: str  # guardian | consents


class OnboardingService:
    def __init__(self, deps: AuthDeps) -> None:
        self._deps = deps

    def today(self) -> date:
        return self._deps.clock.now().astimezone(VIETNAM).date()

    async def identity(self, user_id: UUID, full_name: str, birth_date: date) -> IdentityDone:
        if birth_date > self.today() or birth_date.year < 1900:
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "birth date out of range",
                details={"fields": [{"field": "birth_date", "code": "INVALID"}]},
            )
        band = age_band(birth_date, self.today(), self._deps.config)
        fields = self._deps.keys.fields
        async with self._deps.db.transaction() as session:
            user: Any = (await session.execute(_USER, {"id": user_id})).first()
            if user is None or user.status != "pending_verification" or user.birth_date_enc:
                raise AppError(CoreError.STATE_TRANSITION_INVALID, "identity is already set")
            await session.execute(
                _SAVE,
                {
                    "id": user_id,
                    "name": fields.encrypt(full_name, context=f"users.full_name:{user_id}"),
                    "birth": fields.encrypt(
                        birth_date.isoformat(), context=f"users.birth_date:{user_id}"
                    ),
                    "band": band,
                },
            )
        guardian = band in ("under_13", "13_15")
        return IdentityDone(band, "guardian" if guardian else "consents")
