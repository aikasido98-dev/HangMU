"""The caller's profile for AUTH-03 and later edits: nickname and preset avatar (spec 11, DEC-061).

Writes carry If-Match (HM-API-213); version 0 means there is no profile yet. While the account
is pending, writing the profile is the AUTH-03 step: it needs the earlier steps done
(HM-AUTH-009) and activates the account in the same transaction. Afterwards a nickname change
waits ``prof.nickname.change_per_days`` after the previous change, the first choice not counting,
and holds the old name ``prof.nickname.release_days`` for its owner (HM-PROF-107).
Availability answers only yes or no, never why (11 §11.3 rule 4).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import stale_version
from app.core.errors import AppError, CoreError, register_error
from app.modules.auth.activation import Activation
from app.modules.auth.otp import AuthDeps

from .nickname import display_form, has_press_word, is_reserved, normal_form, problem_of

UNAVAILABLE = register_error("NICKNAME_UNAVAILABLE", HTTPStatus.CONFLICT)
CHANGE_TOO_SOON = register_error("NICKNAME_CHANGE_TOO_SOON", HTTPStatus.TOO_MANY_REQUESTS)

_USER = "SELECT id, status, age_band, birth_date_enc FROM users WHERE id = :id"
_PROFILE = "SELECT * FROM user_profiles WHERE user_id = :id"
_FREE = text(
    "SELECT NOT EXISTS (SELECT 1 FROM user_profiles WHERE nickname_normalized = :n"
    " AND user_id <> :id) AND NOT EXISTS (SELECT 1 FROM nickname_reservations"
    " WHERE nickname_normalized = :n AND (reason = 'reserved_list'"
    " OR (held_until > :now AND released_by <> :id)))"
)
_CREATE = text(
    "INSERT INTO user_profiles (user_id, nickname, nickname_normalized, avatar_preset, version,"
    " created_at, updated_at) VALUES (:id, :nickname, :normal, :avatar, 1, :now, :now)"
)
_UPDATE = text(
    "UPDATE user_profiles SET nickname = :nickname, nickname_normalized = :normal,"
    " avatar_preset = :avatar, nickname_changed_at = :changed, version = version + 1,"
    " updated_at = :now WHERE user_id = :id"
)
_HOLD = text(
    "INSERT INTO nickname_reservations (nickname_normalized, reason, held_until, released_by)"
    " VALUES (:n, 'released_hold', :until, :id) ON CONFLICT (nickname_normalized) DO UPDATE"
    " SET held_until = EXCLUDED.held_until, released_by = EXCLUDED.released_by"
    " WHERE nickname_reservations.reason = 'released_hold'"
)
_RECLAIM = text(
    "DELETE FROM nickname_reservations WHERE nickname_normalized = :n AND released_by = :id"
)


@dataclass(frozen=True, slots=True)
class ProfileChange:
    nickname: str | None = None
    avatar_preset: str | None = None


@dataclass(frozen=True, slots=True)
class Me:
    user_id: UUID
    status: str
    nickname: str | None
    avatar_preset: str | None
    version: int  # 0 until the profile exists
    next_step: str


def _field(field: str, code: str) -> AppError:
    return AppError(
        CoreError.VALIDATION_FAILED,
        "profile field refused",
        details={"fields": [{"field": field, "code": code}]},
    )


class ProfileService:
    def __init__(self, deps: AuthDeps) -> None:
        self._deps, self._activation = deps, Activation(deps)

    def _int(self, key: str) -> int:
        return int(self._deps.config.value(key))

    async def me(self, user_id: UUID) -> Me:
        async with self._deps.db.transaction() as session:
            return await self._me(session, user_id)

    async def _me(self, session: AsyncSession, user_id: UUID) -> Me:
        user = (await session.execute(text(_USER), {"id": user_id})).one()
        profile = (await session.execute(text(_PROFILE), {"id": user_id})).first()
        return Me(
            user_id,
            user.status,
            profile.nickname if profile else None,
            profile.avatar_preset if profile else None,
            profile.version if profile else 0,
            await self._activation.next_step(session, user),
        )

    async def available(self, user_id: UUID, raw: str) -> bool:
        nickname = display_form(raw)
        if self._refusal(nickname) is not None:
            return False
        async with self._deps.db.transaction() as session:
            return await self._free(session, user_id, normal_form(nickname))

    def _refusal(self, nickname: str) -> AppError | None:
        config = self._deps.config
        problem = problem_of(
            nickname, self._int("prof.nickname.min_chars"), self._int("prof.nickname.max_chars")
        )
        if problem is not None:
            return _field("nickname", problem.code)
        if is_reserved(nickname, config.value("prof.nickname.reserved")) or has_press_word(
            nickname, config.value("legal.name_denylist.press_terms")
        ):
            return AppError(UNAVAILABLE, "nickname not available")
        return None

    async def _free(self, session: AsyncSession, user_id: UUID, normal: str) -> bool:
        params = {"n": normal, "id": user_id, "now": self._deps.clock.now()}
        return bool((await session.execute(_FREE, params)).scalar_one())

    async def update(self, user_id: UUID, expected_version: int, change: ProfileChange) -> Me:
        try:
            async with self._deps.db.transaction() as session:
                return await self._update(session, user_id, expected_version, change)
        except IntegrityError as clash:  # someone else took the name since the check
            raise AppError(UNAVAILABLE, "nickname not available") from clash

    async def _update(
        self, session: AsyncSession, user_id: UUID, expected: int, change: ProfileChange
    ) -> Me:
        now = self._deps.clock.now()
        user = (await session.execute(text(_USER + " FOR UPDATE"), {"id": user_id})).one()
        onboarding = user.status == "pending_verification"
        if onboarding and await self._activation.next_step(session, user) != "nickname":
            raise AppError(CoreError.STATE_TRANSITION_INVALID, "earlier onboarding steps first")
        profile = (await session.execute(text(_PROFILE + " FOR UPDATE"), {"id": user_id})).first()
        current = profile.version if profile else 0
        if expected != current:
            raise stale_version(current)
        if change.nickname is not None:
            nickname, normal, changed = await self._nickname(session, user_id, profile, change, now)
        elif profile is not None:
            nickname, normal, changed = profile.nickname, profile.nickname_normalized, None
        else:
            raise _field("nickname", "REQUIRED")
        presets = list(self._deps.config.value("media.avatar.preset_ids"))
        avatar = change.avatar_preset or (profile.avatar_preset if profile else None)
        avatar = avatar or presets[user_id.int % len(presets)]
        if avatar not in presets:
            raise _field("avatar_preset", "INVALID")
        params = {
            "id": user_id,
            "nickname": nickname,
            "normal": normal,
            "avatar": avatar,
            "now": now,
        }
        if profile is None:
            await session.execute(_CREATE, params)
        else:
            changed = changed or profile.nickname_changed_at
            await session.execute(_UPDATE, params | {"changed": changed})
        if onboarding:
            await self._activation.activate(session, user_id)
        return await self._me(session, user_id)

    async def _nickname(
        self,
        session: AsyncSession,
        user_id: UUID,
        profile: Any,
        change: ProfileChange,
        now: datetime,
    ) -> tuple[str, str, datetime | None]:
        """The new nickname, its normal form and the change time (None: not a change)."""
        nickname = display_form(change.nickname or "")
        if profile is not None and nickname == profile.nickname:
            return nickname, profile.nickname_normalized, None
        if profile is not None and profile.nickname_changed_at is not None:
            wait = timedelta(days=self._int("prof.nickname.change_per_days"))
            next_change = profile.nickname_changed_at + wait
            if now < next_change:
                raise AppError(
                    CHANGE_TOO_SOON,
                    "nickname changed recently",
                    details={"next_change_at": next_change.isoformat()},
                    headers={"Retry-After": str(math.ceil((next_change - now).total_seconds()))},
                )
        refusal = self._refusal(nickname)
        if refusal is not None:
            raise refusal
        normal = normal_form(nickname)
        if not await self._free(session, user_id, normal):
            raise AppError(UNAVAILABLE, "nickname not available")
        if profile is None:
            return nickname, normal, None
        if normal != profile.nickname_normalized:
            until = now + timedelta(days=self._int("prof.nickname.release_days"))
            hold = {"n": profile.nickname_normalized, "until": until, "id": user_id}
            await session.execute(_HOLD, hold)
        await session.execute(_RECLAIM, {"n": normal, "id": user_id})
        return nickname, normal, now
