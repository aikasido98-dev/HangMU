"""The pre-moderation hook of spec 18 §18.3.4 (DEC-020, HM-MODR-509…511, HM-MODR-528; DEC-065
item 2).

``evaluate`` takes what 18 names (surface, author, normalised text, link, images, minor context),
reads the author's age band itself and answers ``allow``, ``mask``, ``hold`` or ``reject`` with a
reason code, the audience label and, for ``mask``, the masked text to show: the original is kept
(row 7, "lưu bản gốc, hiển thị bản che"). Rows are tried in the order of 18 §18.3.4 and the first
``hold`` or ``reject`` wins. Slice 04 has the rows that need nothing from later slices:

- row 2: an author aged 13–15 on a post or comment → ``hold`` (``minor_premod``);
- row 3: a new account (``is_new_account``) posting a link or an image → ``hold``
  (``new_account_media_link``);
- row 9: otherwise ``allow``.

Keyword lists (rows 1, 1a, 4, 7, 8), strikes (row 5) and images (row 6) join with slices 05 and 06.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.config import ConfigService

CONTENT_SURFACES = frozenset({"post", "comment"})
_AUTHOR = text("SELECT age_band, created_at FROM users WHERE id = :id")


def is_new_account(config: ConfigService, now: datetime, age_band: str, created: datetime) -> bool:
    """Younger than ``modr.premod.new_account_hours``, or aged 16–17: 22.5 gives them the rules of
    a new adult account (DEC-065 item 4). Shared by row 3, the limits of 12 R4 and the R7 cap."""
    hours = timedelta(hours=int(config.value("modr.premod.new_account_hours")))
    return age_band == "16_17" or now - created < hours


class Decision(StrEnum):
    ALLOW = "allow"
    MASK = "mask"  # store and show the masked text (18 §18.3.4 row 7)
    HOLD = "hold"  # pending_moderation until a moderator decides (ADM-16, slice 05)
    REJECT = "reject"  # nothing is stored; the author sees the reason


@dataclass(frozen=True, slots=True)
class Submission:
    surface: str  # post | comment | profile | message | room_message | group_*
    author_id: UUID
    text: str  # normalised by the content module
    has_link: bool = False
    image_count: int = 0
    minor_context: bool = False  # a conversation with a member under 18 (13_CHAT)


@dataclass(frozen=True, slots=True)
class Verdict:
    decision: Decision
    reason_code: str | None = None
    show_support: bool = False
    audience_restriction: str = "all"  # all | adults_only (22 §22.7)
    masked: str | None = None  # with ``mask``: what readers see; the submission is stored as is


class PremodPolicy(Protocol):
    async def evaluate(self, session: AsyncSession, submission: Submission) -> Verdict: ...


class RulePolicy:
    """The rows of 18 §18.3.4 available before the keyword lists exist."""

    def __init__(self, config: ConfigService, clock: Clock) -> None:
        self._config, self._clock = config, clock

    async def evaluate(self, session: AsyncSession, submission: Submission) -> Verdict:
        author = (await session.execute(_AUTHOR, {"id": submission.author_id})).one()
        if submission.surface in CONTENT_SURFACES and author.age_band == "13_15":
            return Verdict(Decision.HOLD, "minor_premod")
        media = submission.has_link or submission.image_count > 0
        new = is_new_account(self._config, self._clock.now(), author.age_band, author.created_at)
        if submission.surface == "post" and media and new:
            return Verdict(Decision.HOLD, "new_account_media_link")
        return Verdict(Decision.ALLOW)
