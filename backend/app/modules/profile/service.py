"""The caller's profile: ``GET /me`` and ``PATCH /me`` (spec 11 §11.6, 10 AUTH-03; DEC-061,
DEC-064).

Writes carry If-Match (HM-API-213); version 0 means there is no profile yet. While the account
is pending, writing the profile is the AUTH-03 step: it needs the earlier steps done
(HM-AUTH-009) and activates the account in the same transaction. Afterwards a nickname change
waits ``prof.nickname.change_per_days`` after the previous change, the first choice not counting,
and holds the old name ``prof.nickname.release_days`` for its owner (HM-PROF-107).

Optional fields follow JSON Merge Patch: absent keeps, ``null`` clears (HM-API-202). A new profile
starts at the visibility defaults of its age band (DEC-064 item 1); changing a level is audited as
``profile.visibility_changed`` (P-G G.7). Every write raises the version and emits
``profile.updated``. Availability answers only yes or no, never why (11 §11.3 rule 4).
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import Actor, AuditEntry, AuditWriter
from app.core.concurrency import stale_version
from app.core.errors import AppError, CoreError, register_error
from app.core.outbox import NewEvent, OutboxWriter
from app.modules.auth.activation import Activation
from app.modules.auth.onboarding import VIETNAM
from app.modules.auth.otp import AuthDeps
from app.modules.privacy.consents import AGE_RESTRICTED

from .fields import MULTILINE, TEXT_LIMITS, clean
from .nickname import display_form, has_press_word, is_reserved, normal_form, problem_of
from .visibility import FIELDS, Level, defaults, loaded, stored

UNAVAILABLE = register_error("NICKNAME_UNAVAILABLE", HTTPStatus.CONFLICT)
CHANGE_TOO_SOON = register_error("NICKNAME_CHANGE_TOO_SOON", HTTPStatus.TOO_MANY_REQUESTS)
MEDIA_DISABLED = register_error("MEDIA_DISABLED", HTTPStatus.FORBIDDEN)

_USER = "SELECT id, status, age_band, birth_date_enc FROM users WHERE id = :id"
_PROFILE = "SELECT * FROM user_profiles WHERE user_id = :id"
_COUNTS = text(
    "SELECT followers_count, following_count, posts_count FROM profile_counters WHERE user_id = :id"
)
_FREE = text(
    "SELECT NOT EXISTS (SELECT 1 FROM user_profiles WHERE nickname_normalized = :n"
    " AND user_id <> :id) AND NOT EXISTS (SELECT 1 FROM nickname_reservations"
    " WHERE nickname_normalized = :n AND (reason = 'reserved_list'"
    " OR (held_until > :now AND released_by <> :id)))"
)
_CREATE = text(
    "INSERT INTO user_profiles (user_id, nickname, nickname_normalized, avatar_preset, bio,"
    " favorite_player_text, favorite_era_text, favorite_topics_text, fan_since_year,"
    " field_visibility, follow_lists_visibility, pred_stats_visibility, version, created_at,"
    " updated_at) VALUES (:id, :nickname, :normal, :avatar, :bio, :favorite_player_text,"
    " :favorite_era_text, :favorite_topics_text, :fan_since_year,"
    " CAST(:field_visibility AS jsonb), :follow_lists, :prediction_stats, 1, :now, :now)"
)
_COUNTERS = text("INSERT INTO profile_counters (user_id) VALUES (:id) ON CONFLICT DO NOTHING")
_UPDATE = text(
    "UPDATE user_profiles SET nickname = :nickname, nickname_normalized = :normal,"
    " avatar_preset = :avatar, bio = :bio, favorite_player_text = :favorite_player_text,"
    " favorite_era_text = :favorite_era_text, favorite_topics_text = :favorite_topics_text,"
    " fan_since_year = :fan_since_year, field_visibility = CAST(:field_visibility AS jsonb),"
    " follow_lists_visibility = :follow_lists, pred_stats_visibility = :prediction_stats,"
    " nickname_changed_at = :changed, version = version + 1, updated_at = :now"
    " WHERE user_id = :id"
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
    fields: Mapping[str, Any] = field(default_factory=dict)  # keys sent; None clears
    visibility: Mapping[str, Level] = field(default_factory=dict)  # switches sent
    avatar_media_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class Me:
    user_id: UUID
    status: str
    nickname: str | None
    avatar_preset: str | None
    version: int  # 0 until the profile exists
    next_step: str
    fields: dict[str, Any]
    visibility: dict[str, Level]
    followers: int = 0
    following: int = 0
    nickname_changeable_at: datetime | None = None
    posts: int = 0  # published posts (DEC-066 item 12)


def _constraint(error: IntegrityError) -> str | None:
    """Name of the violated constraint, from the driver's diagnostics."""
    diag = getattr(error.orig, "diag", None)
    return getattr(diag, "constraint_name", None)


def _field(name: str, code: str) -> AppError:
    return AppError(
        CoreError.VALIDATION_FAILED,
        "profile field refused",
        details={"fields": [{"field": name, "code": code}]},
    )


class ProfileService:
    def __init__(self, deps: AuthDeps) -> None:
        self._deps, self._activation = deps, Activation(deps)
        self._audit, self._outbox = AuditWriter(deps.clock), OutboxWriter(deps.clock)

    def _int(self, key: str) -> int:
        return int(self._deps.config.value(key))

    async def me(self, user_id: UUID) -> Me:
        async with self._deps.db.transaction() as session:
            return await self._me(session, user_id)

    async def _me(self, session: AsyncSession, user_id: UUID) -> Me:
        user = (await session.execute(text(_USER), {"id": user_id})).one()
        profile = (await session.execute(text(_PROFILE), {"id": user_id})).first()
        step = await self._activation.next_step(session, user)
        if profile is None:
            empty = dict.fromkeys(FIELDS)
            return Me(user_id, user.status, None, None, 0, step, empty, defaults(user.age_band))
        counts = (await session.execute(_COUNTS, {"id": user_id})).first()
        return Me(
            user_id,
            user.status,
            profile.nickname,
            profile.avatar_preset,
            profile.version,
            step,
            {name: getattr(profile, name) for name in FIELDS},
            loaded(
                profile.field_visibility,
                profile.follow_lists_visibility,
                profile.pred_stats_visibility,
            ),
            counts.followers_count if counts else 0,
            counts.following_count if counts else 0,
            self._changeable_at(profile.nickname_changed_at),
            counts.posts_count if counts else 0,
        )

    def _changeable_at(self, changed_at: datetime | None) -> datetime | None:
        if changed_at is None:  # the first choice does not count (DEC-061 item 4)
            return None
        at = changed_at + timedelta(days=self._int("prof.nickname.change_per_days"))
        return at if at > self._deps.clock.now() else None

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
        except IntegrityError as clash:
            if _constraint(clash) != "uq_user_profiles_nickname":
                raise
            # someone else took the name since the check
            raise AppError(UNAVAILABLE, "nickname not available") from clash

    async def _update(
        self, session: AsyncSession, user_id: UUID, expected: int, change: ProfileChange
    ) -> Me:
        now = self._deps.clock.now()
        # FOR NO KEY UPDATE lets a follow written meanwhile take its FK lock (DEC-064 item 4)
        locked = text(_USER + " FOR NO KEY UPDATE")
        user = (await session.execute(locked, {"id": user_id})).one()
        onboarding = user.status == "pending_verification"
        if onboarding and await self._activation.next_step(session, user) != "nickname":
            raise AppError(CoreError.STATE_TRANSITION_INVALID, "earlier onboarding steps first")
        profile = (await session.execute(text(_PROFILE + " FOR UPDATE"), {"id": user_id})).first()
        current = profile.version if profile else 0
        if expected != current:
            raise stale_version(current)
        if change.avatar_media_id is not None:
            self._uploaded_avatar(user.age_band)
        if change.nickname is not None:
            nickname, normal, changed = await self._nickname(session, user_id, profile, change, now)
        elif profile is not None:
            nickname, normal, changed = profile.nickname, profile.nickname_normalized, None
        else:
            raise _field("nickname", "REQUIRED")
        # Only a preset sent now must be on the current list: a stored one stays valid when admins
        # change the list, so editing anything else never asks for a new avatar.
        presets = list(self._deps.config.value("media.avatar.preset_ids"))
        if change.avatar_preset is not None and change.avatar_preset not in presets:
            raise _field("avatar_preset", "INVALID")
        avatar = change.avatar_preset or (profile.avatar_preset if profile else None)
        avatar = avatar or presets[user_id.int % len(presets)]
        values = {name: getattr(profile, name) for name in FIELDS} if profile else {}
        values |= self._fields(change.fields, now)
        before = (
            loaded(
                profile.field_visibility,
                profile.follow_lists_visibility,
                profile.pred_stats_visibility,
            )
            if profile
            else defaults(user.age_band)
        )
        levels = before | dict(change.visibility)
        params = {
            "id": user_id,
            "nickname": nickname,
            "normal": normal,
            "avatar": avatar,
            "now": now,
            "field_visibility": json.dumps(stored(levels)),
            "follow_lists": levels["follow_lists"].value,
            "prediction_stats": levels["prediction_stats"].value,
        } | {name: values.get(name) for name in FIELDS}
        if profile is None:
            await session.execute(_CREATE, params)
            await session.execute(_COUNTERS, {"id": user_id})
        else:
            changed = changed or profile.nickname_changed_at
            await session.execute(_UPDATE, params | {"changed": changed})
        await self._record(session, user_id, current + 1, before, levels)
        if onboarding:
            await self._activation.activate(session, user_id)
        return await self._me(session, user_id)

    def _uploaded_avatar(self, age_band: str) -> None:
        """An uploaded avatar (HM-PROF-109, DEC-064 item 7): the age first (12 R39), then the media
        flag (TC-PROF-005); until slice 06 no media belongs to the caller, so 404 (12 R29)."""
        if age_band not in ("16_17", "18_plus"):
            raise AppError(AGE_RESTRICTED, "members under 16 choose a preset avatar")
        if not self._deps.config.enabled("feature.comm.media_image.enabled"):
            raise AppError(MEDIA_DISABLED, "uploaded avatars are off")
        raise AppError(CoreError.NOT_FOUND, "media not found")

    def _fields(self, sent: Mapping[str, Any], now: datetime) -> dict[str, Any]:
        """Checked values of the optional fields in the request (DEC-064 item 6)."""
        values: dict[str, Any] = {}
        for name, raw in sent.items():
            if name == "fan_since_year":
                first, last = self._int("prof.fan_since.min_year"), now.astimezone(VIETNAM).year
                if raw is not None and not first <= raw <= last:
                    raise _field(name, "OUT_OF_RANGE")
                values[name] = raw
                continue
            value = None if raw is None else clean(raw, multiline=name in MULTILINE)
            if value is not None and len(value) > self._int(TEXT_LIMITS[name]):
                raise _field(name, "TOO_LONG")
            values[name] = value
        return values

    async def _record(
        self,
        session: AsyncSession,
        user_id: UUID,
        version: int,
        before: Mapping[str, Level],
        after: Mapping[str, Level],
    ) -> None:
        moved = {
            key: {"from": before[key], "to": after[key]}
            for key in after
            if before[key] != after[key]
        }
        if moved:
            entry = AuditEntry(
                "profile.visibility_changed",
                Actor("user", user_id),
                target_type="user",
                target_id=str(user_id),
                changes=moved,
            )
            await self._audit.record(session, entry)
        payload = {"user_id": user_id, "version": version}
        dedupe = f"profile.updated:{user_id}:{version}"
        await self._outbox.add(
            session, NewEvent("profile.updated", "user", user_id, payload, dedupe)
        )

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
