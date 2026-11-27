"""Nightly check of the follower, following and post counters (spec 11 §11.3 rule 5, §11.6;
DEC-064 item 11, DEC-066 item 12).

The scheduler calls this every hour; it works once per Vietnam day, from 02:00, and records a
successful run in ``maintenance_runs`` (a failed run tries again the next hour). Members whose
counters disagree with ``follows``, or who have no counters row, are found without locks; each is
then fixed in its own short transaction that locks their row first. Every writer of ``follows``
takes that lock too (DEC-064 item 4), so the recount sees no follow in flight. A post that comes
into or leaves ``published`` moves ``posts_count`` in its own transaction, after its row; the
recount counts only committed posts under the lock, so a change in flight is counted once, by its
writer. Two runs at once are harmless.
"""

from __future__ import annotations

import logging
from datetime import timedelta
from uuid import UUID

from sqlalchemy import text

from app.core.clock import Clock
from app.core.db import Database
from app.modules.auth.onboarding import VIETNAM

JOB = "profile_counters"
START_HOUR = 2  # Vietnam time; "hằng đêm" (11 §11.3 rule 5)
_log = logging.getLogger("hangmu.profile")

_DONE = text("SELECT 1 FROM maintenance_runs WHERE job = :job AND local_date = :day")
_DRIFTED = text(
    "SELECT p.user_id FROM user_profiles p LEFT JOIN profile_counters c ON c.user_id = p.user_id"
    " WHERE c.user_id IS NULL"
    " OR c.followers_count <> (SELECT count(*) FROM follows f WHERE f.followee_id = p.user_id)"
    " OR c.following_count <> (SELECT count(*) FROM follows f WHERE f.follower_id = p.user_id)"
    " OR c.posts_count <> (SELECT count(*) FROM posts q"
    " WHERE q.author_id = p.user_id AND q.status = 'published')"
)
_ENSURE = text("INSERT INTO profile_counters (user_id) VALUES (:u) ON CONFLICT DO NOTHING")
_LOCK = text("SELECT 1 FROM profile_counters WHERE user_id = :u FOR UPDATE")
_FIX = text(
    "UPDATE profile_counters SET"
    " followers_count = (SELECT count(*) FROM follows WHERE followee_id = :u),"
    " following_count = (SELECT count(*) FROM follows WHERE follower_id = :u),"
    " posts_count = (SELECT count(*) FROM posts WHERE author_id = :u AND status = 'published')"
    " WHERE user_id = :u"
)
_RECORD = text(
    "INSERT INTO maintenance_runs (job, local_date, finished_at) VALUES (:job, :day, :now)"
    " ON CONFLICT DO NOTHING"
)
_PRUNE = text("DELETE FROM maintenance_runs WHERE job = :job AND local_date < :oldest")


class CounterReconciliation:
    def __init__(self, db: Database, clock: Clock) -> None:
        self._db, self._clock = db, clock

    async def run(self) -> int:
        """Counters fixed today; 0 before 02:00 or once today's run is done."""
        local = self._clock.now().astimezone(VIETNAM)
        if local.hour < START_HOUR:
            return 0
        day = local.date()
        async with self._db.transaction() as session:
            if (await session.execute(_DONE, {"job": JOB, "day": day})).first() is not None:
                return 0
            drifted: list[UUID] = list((await session.execute(_DRIFTED)).scalars())
        for user in drifted:
            async with self._db.transaction() as session:
                await session.execute(_ENSURE, {"u": user})
                await session.execute(_LOCK, {"u": user})
                await session.execute(_FIX, {"u": user})
        async with self._db.transaction() as session:
            params = {"job": JOB, "day": day, "now": self._clock.now()}
            await session.execute(_RECORD, params)
            await session.execute(_PRUNE, {"job": JOB, "oldest": day - timedelta(days=366)})
        if drifted:
            _log.warning("profile counters fixed: %d", len(drifted))
        return len(drifted)
