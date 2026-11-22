"""Following: ``PUT`` and ``DELETE /users/{id}/follow`` (spec 11 HM-PROF-201, 202, 204, §11.3
rules 5–6, §11.8; 22.5; DEC-064 item 4).

Every writer of ``follows`` keeps one protocol, so writes never deadlock, never exceed the limit and
never survive a block written at the same time: make sure both ``profile_counters`` rows exist, lock
them ``FOR UPDATE`` in ``user_id`` order, then check again with fresh statements (visibility, 22.5,
the existing row, the limit) and only then write the row, the counters and the event.

``PUT`` answers 204 whether or not the row was new (HM-PROF-201). A hidden profile or a pair that
22.5 forbids answers the profile's 404, so nothing tells an age. ``DELETE`` always answers 204, even
for a profile that is hidden now, and never tells whether a member exists.
"""

from __future__ import annotations

import logging
from http import HTTPStatus
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error
from app.core.outbox import NewEvent, OutboxWriter
from app.modules.auth.onboarding import VIETNAM

from .access import MINORS, VISIBLE, may_follow, may_open
from .views import missing

FOLLOW_LIMIT = register_error("PROF_FOLLOW_LIMIT", HTTPStatus.CONFLICT)
_log = logging.getLogger("hangmu.profile")

_ENSURE = text(
    "INSERT INTO profile_counters (user_id) SELECT id FROM users"
    " WHERE id = ANY(CAST(:ids AS uuid[])) ON CONFLICT DO NOTHING"
)
_LOCK = text(
    "SELECT user_id, following_count, followers_count FROM profile_counters"
    " WHERE user_id = ANY(CAST(:ids AS uuid[])) ORDER BY user_id FOR UPDATE"
)
_PAIR = text(
    f"SELECT f.age_band AS follower_band, u.age_band AS followee_band, ({VISIBLE}) AS visible"  # noqa: S608
    " FROM users f, users u JOIN user_profiles p ON p.user_id = u.id"
    " WHERE f.id = :viewer AND u.id = :owner"
)
_FOLLOWING = text("SELECT 1 FROM follows WHERE follower_id = :a AND followee_id = :b")
_INSERT = text("INSERT INTO follows (follower_id, followee_id, created_at) VALUES (:a, :b, :now)")
_DELETE = text(
    "DELETE FROM follows WHERE follower_id = :a AND followee_id = :b RETURNING created_at"
)
_ADD = text(
    "UPDATE profile_counters SET"
    " following_count = following_count + CASE WHEN user_id = :a THEN 1 ELSE 0 END,"
    " followers_count = followers_count + CASE WHEN user_id = :b THEN 1 ELSE 0 END"
    " WHERE user_id IN (:a, :b)"
)
_TAKE = text(
    "UPDATE profile_counters SET"
    " following_count = GREATEST(following_count - CASE WHEN user_id = :a THEN 1 ELSE 0 END, 0),"
    " followers_count = GREATEST(followers_count - CASE WHEN user_id = :b THEN 1 ELSE 0 END, 0)"
    " WHERE user_id IN (:a, :b)"
)


class Follows:
    def __init__(self, db: Database, config: ConfigService, clock: Clock) -> None:
        self._db, self._config, self._clock = db, config, clock
        self._outbox = OutboxWriter(clock)

    async def follow(self, follower: UUID, followee: UUID) -> None:
        if follower == followee:
            raise AppError(
                CoreError.VALIDATION_FAILED,
                "a member cannot follow themselves",
                details={"fields": [{"field": "user_id", "code": "SELF"}]},
            )
        async with self._db.transaction() as session:
            await self._allowed(session, follower, followee)  # cheap refusal before any lock
            limits = await self._lock(session, follower, followee)
            bands = await self._allowed(session, follower, followee)
            pair = {"a": follower, "b": followee}
            if (await session.execute(_FOLLOWING, pair)).first() is not None:
                return  # already following: nothing changes (HM-PROF-201)
            maximum = int(self._config.value("prof.follow.max_following"))
            if limits[follower][0] >= maximum:
                raise AppError(FOLLOW_LIMIT, "following limit reached", details={"max": maximum})
            now = self._clock.now()
            await session.execute(_INSERT, pair | {"now": now})
            await session.execute(_ADD, pair)
            day = now.astimezone(VIETNAM).strftime("%Y%m%d")
            payload = {
                "followee_id": followee,
                "actor_id": follower,
                # 17 shows no social.follow the followee could not open (DEC-064 item 4)
                "notify_followee": may_open(bands[1], bands[0]),
            }
            await self._outbox.add(
                session,
                NewEvent(
                    "follow.created",
                    "user",
                    followee,
                    payload,
                    f"follow.created:{followee}:{follower}:{day}",
                ),
            )

    async def unfollow(self, follower: UUID, followee: UUID) -> None:
        if follower == followee:
            return
        async with self._db.transaction() as session:
            counts = await self._lock(session, follower, followee)
            pair = {"a": follower, "b": followee}
            gone = (await session.execute(_DELETE, pair)).scalar_one_or_none()
            if gone is None:
                return
            # The locked counts are exact: a zero here means they had drifted (the nightly check
            # fixes them); GREATEST keeps the CHECK >= 0 from failing the unfollow.
            if counts.get(follower, (0, 0))[0] == 0 or counts.get(followee, (0, 0))[1] == 0:
                _log.warning("profile counters had drifted below the follows they count")
            await session.execute(_TAKE, pair)
            micros = int(gone.timestamp() * 1_000_000)
            await self._outbox.add(
                session,
                NewEvent(
                    "follow.deleted",
                    "user",
                    followee,
                    {"followee_id": followee, "actor_id": follower},
                    f"follow.deleted:{followee}:{follower}:{micros}",
                ),
            )

    async def _lock(self, session: AsyncSession, a: UUID, b: UUID) -> dict[UUID, tuple[int, int]]:
        """Both counters rows, created if missing and locked in ``user_id`` order: following and
        followers of each."""
        ids = sorted((a, b))
        await session.execute(_ENSURE, {"ids": ids})
        rows = (await session.execute(_LOCK, {"ids": ids})).all()
        return {row.user_id: (row.following_count, row.followers_count) for row in rows}

    async def _allowed(
        self, session: AsyncSession, follower: UUID, followee: UUID
    ) -> tuple[str, str]:
        """The two age bands, or the profile's 404 (DEC-064 items 2 and 4)."""
        band = (
            await session.execute(text("SELECT age_band FROM users WHERE id = :i"), {"i": follower})
        ).scalar_one()
        params = {"viewer": follower, "owner": followee, "sees_under_16": band in MINORS}
        row = (await session.execute(_PAIR, params)).first()
        if row is None or not row.visible or not may_follow(row.follower_band, row.followee_band):
            raise missing()
        return row.follower_band, row.followee_band
