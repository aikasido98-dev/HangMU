"""Anti-spam limits on posts and comments (spec 12 R4; DEC-065 item 4).

Posts count per calendar day in Vietnam, comments over the last sixty minutes, every state included
in both, so deleting and writing again does not get round the limit. A new account (younger than
``modr.premod.new_account_hours``, or aged 16–17) has the lower limit. The count runs in the writing
transaction after the writer's ``users`` row is locked (``gates.Writer``), so two requests at once
cannot both pass the last place. Over the limit: 429 ``RATE_LIMITED`` with ``Retry-After``: until
midnight for posts; for comments, until enough of them have left the hour to free one place.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.errors import AppError, CoreError
from app.modules.auth.onboarding import VIETNAM
from app.modules.moderation.premod import is_new_account

from .gates import Writer

_POSTS_TODAY = text("SELECT count(*) FROM posts WHERE author_id = :a AND created_at >= :since")
_COMMENTS_HOUR = text(
    "SELECT created_at FROM comments WHERE author_id = :a AND created_at > :since"
    " ORDER BY created_at"
)


class Limits:
    def __init__(self, config: ConfigService, clock: Clock) -> None:
        self._config, self._clock = config, clock

    def _limit(self, key: str, writer: Writer, now: datetime) -> int:
        young = is_new_account(self._config, now, writer.age_band, writer.created_at)
        return int(self._config.value(f"{key}.{'new_account' if young else 'default'}"))

    async def post(self, session: AsyncSession, writer: Writer) -> None:
        now = self._clock.now()
        local = now.astimezone(VIETNAM)
        midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
        made = (
            await session.execute(_POSTS_TODAY, {"a": writer.id, "since": midnight})
        ).scalar_one()
        if made >= self._limit("comm.post.max_per_day", writer, now):
            _refuse((midnight + timedelta(days=1)) - local)

    async def comment(self, session: AsyncSession, writer: Writer) -> None:
        now = self._clock.now()
        since = now - timedelta(hours=1)
        made = list(
            (await session.execute(_COMMENTS_HOUR, {"a": writer.id, "since": since})).scalars()
        )
        limit = self._limit("comm.comment.max_per_hour", writer, now)
        if len(made) >= limit:
            # One place frees when the (made - limit + 1)-th oldest leaves the hour.
            _refuse(made[len(made) - limit] + timedelta(hours=1) - now)


def _refuse(wait: timedelta) -> None:
    seconds = max(1, math.ceil(wait.total_seconds()))
    raise AppError(
        CoreError.RATE_LIMITED,
        "posting limit reached",
        details={"limit_class": "write", "retry_after_seconds": seconds},
        headers={"Retry-After": str(seconds)},
    )
