"""Checks before a member writes in the community (spec 12 R38, R39, R46, HM-COMM-123, HM-COMM-124;
22 §22.5; DEC-065 item 3).

In order, stopping at the first refusal:
1. the token scope is ``user`` (the route's guard; ``limited.*`` get 403 ``SCOPE_INSUFFICIENT``);
2. ``age_review_lock`` makes the account read-only: 403 ``MINR_AGE_RESTRICTED`` for every write but
   deleting one's own content;
3. a member under 13 neither posts, comments, edits nor asks for mention candidates; likes are fine;
4. images: under 16 → 403 ``MINR_AGE_RESTRICTED``; otherwise 403 ``FEATURE_DISABLED``, since the
   CsamGate of 12 R20 (flag, kill switch and a verified hash source) stays closed until slice 06;
5. the current terms must be accepted: 403 ``CONSENT_REQUIRED``.
The age band always comes from ``users``, never from the token (R38).

``Writer.minor`` is the side that protects other members (R43, R44): a writer of unknown age or
under age review counts as an adult there, so finds no member aged 13–15 (DEC-065 item 5).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.modules.privacy.consents import AGE_RESTRICTED, ConsentService

UNDER_16 = frozenset({"under_13", "13_15", "unknown"})
MINORS = frozenset({"under_13", "13_15", "16_17"})
_WRITER = text(
    "SELECT id, age_band, created_at, age_review_lock FROM users WHERE id = :id FOR NO KEY UPDATE"
)


class Write(StrEnum):
    TEXT = "text"  # create or edit a post or comment, ask for mention candidates
    LIKE = "like"
    DELETE = "delete"


@dataclass(frozen=True, slots=True)
class Writer:
    id: UUID
    age_band: str
    created_at: datetime
    age_review_lock: bool

    @property
    def minor(self) -> bool:
        return self.age_band in MINORS


class Gates:
    def __init__(self, consents: ConsentService) -> None:
        self._consents = consents

    async def writer(
        self, session: AsyncSession, user_id: UUID, write: Write, *, images: bool = False
    ) -> Writer:
        """The writer, locked against concurrent writes of the same member (R4), or a refusal."""
        row = (await session.execute(_WRITER, {"id": user_id})).one()
        writer = Writer(row.id, row.age_band, row.created_at, row.age_review_lock)
        if writer.age_review_lock and write is not Write.DELETE:
            raise AppError(AGE_RESTRICTED, "the account is read-only while its age is reviewed")
        if write is Write.TEXT and writer.age_band == "under_13":
            raise AppError(AGE_RESTRICTED, "members under 13 do not post or comment")
        if images:
            if writer.age_band in UNDER_16:
                raise AppError(AGE_RESTRICTED, "members under 16 do not attach images")
            raise AppError(CoreError.FEATURE_DISABLED, "images are not open yet")
        if write is not Write.DELETE and not await self._consents.has_required(session, user_id):
            raise AppError(CoreError.CONSENT_REQUIRED, "the current terms are not accepted")
        return writer
