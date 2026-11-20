"""Followers and following lists: ``GET /users/{id}/followers`` and ``/following`` (spec 11
HM-PROF-203, §11.6, PROF-04; 18 §18.3.3; 22.5; DEC-064 items 3 and 9).

In this order:
1. the owner's profile must be visible to the viewer (``access.VISIBLE``), or 404 like the profile;
2. the owner's ``follow_lists`` level must let the viewer in, or 404;
3. each row must be visible to the viewer too, inside the keyset query before ``LIMIT n + 1``. The
   cursor holds only the sort keys of the last row returned, so it never names a hidden member.

One exception to step 3: in an adult's own followers list, children under 16 who follow them stay
as rows with nickname and avatar (their profile still answers 404), so the adult can block or report
them (HM-PROF-102, DEC-064 item 3). Newest first: (``created_at``, member id) descending, with
``created_at`` kept to the microsecond in the cursor. Each row says whether the viewer follows that
member, for the button of PROF-04.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import text

from app.core.config import ConfigService
from app.core.db import Database
from app.core.pagination import CursorCodec, Page, page_limit

from .access import MINORS, VIEWER_BAND, VISIBLE
from .views import missing
from .visibility import Level, Relationship, sees

KINDS = ("followers", "following")

_OWNER = text(
    f"SELECT ({VISIBLE}) AS visible, p.follow_lists_visibility AS level,"  # noqa: S608
    " EXISTS (SELECT 1 FROM follows f WHERE f.follower_id = :viewer AND f.followee_id = u.id)"
    "   AS following"
    " FROM users u JOIN user_profiles p ON p.user_id = u.id WHERE u.id = :owner"
)
# :member is the column of the other side: follower_id for followers, followee_id for following.
_ROWS = {
    kind: text(
        f"SELECT f.{member} AS id, f.created_at, p.nickname, p.avatar_preset,"  # noqa: S608
        " EXISTS (SELECT 1 FROM follows x WHERE x.follower_id = :viewer"
        f"   AND x.followee_id = f.{member}) AS following"
        f" FROM follows f JOIN users u ON u.id = f.{member}"
        " JOIN user_profiles p ON p.user_id = u.id"
        f" WHERE f.{owner} = :owner AND {VISIBLE}"
        f" AND (CAST(:after_at AS timestamptz) IS NULL OR (f.created_at, f.{member})"
        "   < (CAST(:after_at AS timestamptz), CAST(:after_id AS uuid)))"
        f" ORDER BY f.created_at DESC, f.{member} DESC LIMIT :n"
    )
    for kind, member, owner in (
        ("followers", "follower_id", "followee_id"),
        ("following", "followee_id", "follower_id"),
    )
}


@dataclass(frozen=True, slots=True)
class Member:
    id: UUID
    nickname: str
    avatar_preset: str
    following: bool  # the viewer follows this member

    def as_json(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "nickname": self.nickname,
            "avatar_preset": self.avatar_preset,
            "following": self.following,
        }


class FollowLists:
    def __init__(self, db: Database, config: ConfigService, cursors: CursorCodec) -> None:
        self._db, self._config, self._cursors = db, config, cursors

    async def page(
        self, viewer: UUID, owner: UUID, kind: str, cursor: str | None, limit: int | None
    ) -> Page:
        filters = {"owner": str(owner), "list": kind}
        after_at, after_id = None, None
        if cursor is not None:
            at, member = self._cursors.decode(cursor, filters=filters, subject=str(viewer))
            after_at, after_id = datetime.fromisoformat(at), UUID(member)
        size = page_limit(
            limit,
            int(self._config.value("api.page.default_limit")),
            int(self._config.value("api.page.max_size")),
        )
        async with self._db.transaction() as session:
            band = (await session.execute(text(VIEWER_BAND), {"viewer": viewer})).scalar_one()
            params = {"viewer": viewer, "owner": owner, "sees_under_16": band in MINORS}
            row = (await session.execute(_OWNER, params)).first()
            if row is None or not (row.visible or viewer == owner):
                raise missing()
            if viewer == owner:
                relationship = Relationship.SELF
            else:
                relationship = Relationship.FOLLOWER if row.following else Relationship.OTHER
            if not sees(relationship, Level(row.level)):
                raise missing()
            own_followers = viewer == owner and kind == "followers"
            rows = (
                await session.execute(
                    _ROWS[kind],
                    params
                    | {
                        "sees_under_16": params["sees_under_16"] or own_followers,
                        "after_at": after_at,
                        "after_id": after_id,
                        "n": size + 1,
                    },
                )
            ).all()
        shown = rows[:size]
        next_cursor = None
        if len(rows) > size:
            last = shown[-1]
            keys = [last.created_at.isoformat(timespec="microseconds"), str(last.id)]
            next_cursor = self._cursors.encode(keys, filters=filters, subject=str(viewer))
        members = [Member(r.id, r.nickname, r.avatar_preset, r.following) for r in shown]
        return Page([m.as_json() for m in members], next_cursor)
