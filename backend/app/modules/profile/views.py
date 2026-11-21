"""Another member's profile: ``GET /users/{id}`` (spec 11 §11.3 rules 1–3, §11.6, HM-PROF-102,
HM-PROF-104, HM-PROF-205; 22.5; DEC-064 items 2, 3 and 8).

A hidden profile (``access.VISIBLE``) answers 404 with one message through one code path. Otherwise
the viewer gets the nickname, the avatar, the counts, ``relationship`` and the optional fields its
relationship may see **and that hold a value**: a hidden field and an empty one are both left out,
so the answer never shows a visibility level or, through the defaults, an age band (DEC-064 item
3, a deliberate deviation from P-F HM-API-202). Full name, birth date, phone number and age never
leave the server (HM-PROF-104).

Visibility is decided on live data first; only then is the part an ``other`` viewer sees read from
``user:pub:{id}:v{version}`` (``cache.profile.ttl_seconds``). A profile write raises the version,
so the key changes; counts and ``relationship`` are read on every request and never cached (another
member's counts are counted as their lists would show them, ``visible_counts``); the
follower and own views are never cached, so following someone shows their ``followers`` fields at
once (AC-PROF-11). Redis errors fall back to the database.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import ConfigService
from app.core.db import Database
from app.core.errors import AppError, CoreError

from .access import MINORS, VIEWER_BAND, VISIBLE
from .visibility import FIELDS, Relationship, loaded, project, sees

_log = logging.getLogger("hangmu.profile")

_SUBJECT = text(
    f"SELECT p.version, ({VISIBLE}) AS visible,"  # noqa: S608 (constant fragment)
    " coalesce(c.followers_count, 0) AS followers,"
    " coalesce(c.following_count, 0) AS following_count,"
    " EXISTS (SELECT 1 FROM follows f WHERE f.follower_id = :viewer AND f.followee_id = u.id)"
    "   AS following,"
    " EXISTS (SELECT 1 FROM follows f WHERE f.follower_id = u.id AND f.followee_id = :viewer)"
    "   AS followed_by"
    " FROM users u JOIN user_profiles p ON p.user_id = u.id"
    " LEFT JOIN profile_counters c ON c.user_id = u.id WHERE u.id = :owner"
)
_CARD = text(
    "SELECT nickname, avatar_preset, bio, favorite_player_text, favorite_era_text,"
    " favorite_topics_text, fan_since_year, field_visibility, follow_lists_visibility,"
    " pred_stats_visibility FROM user_profiles WHERE user_id = :owner"
)

# What another member sees as a count is the number of rows their lists would show, so a count
# never gives away a hidden follower: a block, or a member under 16 hidden from an adult, which
# would tell the owner is a minor (DEC-064 item 3). The owner sees the stored counters.
_COUNTS = text(
    "SELECT (SELECT count(*) FROM follows f JOIN users u ON u.id = f.follower_id"  # noqa: S608
    f" JOIN user_profiles p ON p.user_id = u.id WHERE f.followee_id = :owner AND {VISIBLE})"
    " AS followers,"
    " (SELECT count(*) FROM follows f JOIN users u ON u.id = f.followee_id"
    f" JOIN user_profiles p ON p.user_id = u.id WHERE f.follower_id = :owner AND {VISIBLE})"
    " AS following"
)


async def visible_counts(
    session: AsyncSession, viewer: UUID, owner: UUID, *, sees_under_16: bool
) -> tuple[int, int]:
    """Followers and following of ``owner`` as ``viewer``'s lists would count them."""
    params = {"viewer": viewer, "owner": owner, "sees_under_16": sees_under_16}
    row = (await session.execute(_COUNTS, params)).one()
    return int(row.followers), int(row.following)


def missing() -> AppError:
    """The one answer for a profile the viewer may not open (03 §3.2.1: no 403, no reason)."""
    return AppError(CoreError.NOT_FOUND, "profile not found")


@dataclass(frozen=True, slots=True)
class View:
    owner: UUID
    card: dict[str, Any]  # nickname, avatar_preset, shown fields, follow_lists_visible
    followers: int
    following: int
    relationship: Relationship
    follows_owner: bool
    followed_by_owner: bool


class PublicCards:
    """The ``other`` view of a profile in Redis (P-G G.8)."""

    def __init__(self, redis: Redis | None, config: ConfigService) -> None:
        self._redis, self._config = redis, config

    @staticmethod
    def key(owner: UUID, version: int) -> str:
        return f"user:pub:{owner}:v{version}"

    async def get(self, owner: UUID, version: int) -> dict[str, Any] | None:
        if self._redis is None:
            return None
        try:
            raw = await self._redis.get(self.key(owner, version))
        except RedisError as exc:
            _log.warning("profile cache unavailable: %s", type(exc).__name__)
            return None
        return None if raw is None else dict(json.loads(raw))

    async def put(self, owner: UUID, version: int, card: dict[str, Any]) -> None:
        if self._redis is None:
            return
        ttl = int(self._config.value("cache.profile.ttl_seconds"))
        try:
            await self._redis.set(self.key(owner, version), json.dumps(card), ex=ttl)
        except RedisError as exc:
            _log.warning("profile cache unavailable: %s", type(exc).__name__)


class ProfileViews:
    def __init__(self, db: Database, cards: PublicCards) -> None:
        self._db, self._cards = db, cards

    async def view(self, viewer: UUID, owner: UUID) -> View:
        async with self._db.transaction() as session:
            band = (await session.execute(text(VIEWER_BAND), {"viewer": viewer})).scalar_one()
            params = {"viewer": viewer, "owner": owner, "sees_under_16": band in MINORS}
            row = (await session.execute(_SUBJECT, params)).first()
            if row is None or not (row.visible or viewer == owner):
                raise missing()
            if viewer == owner:
                relationship = Relationship.SELF
            else:
                relationship = Relationship.FOLLOWER if row.following else Relationship.OTHER
            card = None
            if relationship is Relationship.OTHER:
                card = await self._cards.get(owner, row.version)
            if card is None:
                stored = (await session.execute(_CARD, {"owner": owner})).one()
                card = _card(stored, relationship)
                if relationship is Relationship.OTHER:
                    await self._cards.put(owner, row.version, card)
            followers, following = row.followers, row.following_count
            if viewer != owner:
                followers, following = await visible_counts(
                    session, viewer, owner, sees_under_16=band in MINORS
                )
        mutual = viewer != owner
        return View(
            owner,
            card,
            followers,
            following,
            relationship,
            mutual and row.following,
            mutual and row.followed_by,
        )


def _card(row: Any, relationship: Relationship) -> dict[str, Any]:
    levels = loaded(row.field_visibility, row.follow_lists_visibility, row.pred_stats_visibility)
    values = {name: getattr(row, name) for name in FIELDS}
    shown = project(values, levels, relationship)
    return {
        "nickname": row.nickname,
        "avatar_preset": row.avatar_preset,
        **{name: value for name, value in shown.items() if value is not None},
        "follow_lists_visible": sees(relationship, levels["follow_lists"]),
    }
