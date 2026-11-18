"""AUTH-10: the owner sees their own number and birth date, half hidden (10 §10.5, §10.6; ASM-397).

The number keeps its network prefix and last three digits (``+84 91* *** 678``); the birth date
keeps only the year (``**/**/1995``). Neither is ever shown to anyone else (HM-AUTH-010).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqlalchemy import text

from app.core.errors import AppError, CoreError

from .otp import AuthDeps

_ACCOUNT = text(
    "SELECT phone_e164, birth_date_enc, status, deletion_scheduled_for FROM users WHERE id = :id"
)


@dataclass(frozen=True, slots=True)
class Account:
    phone_masked: str | None
    birth_date_masked: str | None
    status: str
    deletion_scheduled_for: datetime | None


def mask_phone(e164: str) -> str:
    """``+84912345678`` → ``+84 91* *** 678``."""
    national = e164.removeprefix("+84")
    return f"+84 {national[:2]}* *** {national[-3:]}"


def mask_birth_date(born: date) -> str:
    return f"**/**/{born.year:04d}"


class AccountService:
    def __init__(self, deps: AuthDeps) -> None:
        self._deps = deps

    async def get(self, user_id: UUID) -> Account:
        async with self._deps.db.transaction() as session:
            row = (await session.execute(_ACCOUNT, {"id": user_id})).one_or_none()
        if row is None:
            raise AppError(CoreError.NOT_FOUND, "account not found")
        born = None
        if row.birth_date_enc is not None:
            sealed = self._deps.keys.fields.decrypt(
                row.birth_date_enc, context=f"users.birth_date:{user_id}"
            )
            born = date.fromisoformat(sealed)
        return Account(
            mask_phone(row.phone_e164) if row.phone_e164 else None,
            mask_birth_date(born) if born else None,
            row.status,
            row.deletion_scheduled_for,
        )
