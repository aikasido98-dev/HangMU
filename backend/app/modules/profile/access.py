"""Who may open whose profile and who may follow whom (spec 11 HM-PROF-110, HM-PROF-202,
HM-PROF-205, §11.3 rule 2; 18 §18.3.3; 22 §22.5; DEC-064 items 2 and 4).

A profile is hidden from a viewer when its owner is not ``active`` or ``restricted``, is in the
deletion grace period or the guardian lock (HM-AUTH-505), stands in a block with the viewer either
way, or is under 16 while the viewer is an adult (the leaderboard row of 22.5, applied to every way
in). Profiles, follow lists and follows use this one predicate (``VISIBLE``, on the user aliased
``u``), and every reason gives the same 404, so nothing tells which one applied or the other
member's age (22.5). Both age bands are read from ``users`` on each request, never from a token;
an unknown band counts as an adult on the other side, which is the safer reading.

Following also obeys 22.5: a member under 13 follows only members under 18, and members under 16
are followed only by members under 18.
"""

from __future__ import annotations

MINORS = frozenset({"under_13", "13_15", "16_17"})
UNDER_16 = frozenset({"under_13", "13_15"})

# Parameters: :viewer (uuid); :sees_under_16 (bool): ``viewer_band in MINORS``, or true for an
# adult's own followers list (DEC-064 item 3).
VISIBLE = (
    "u.status IN ('active', 'restricted') AND u.deletion_scheduled_for IS NULL"
    " AND NOT u.guardian_pending_lock"
    " AND NOT EXISTS (SELECT 1 FROM user_blocks b WHERE b.removed_at IS NULL"
    "   AND ((b.blocker_id = :viewer AND b.blocked_id = u.id)"
    "     OR (b.blocker_id = u.id AND b.blocked_id = :viewer)))"
    " AND (u.age_band NOT IN ('under_13', '13_15') OR :sees_under_16)"
)
VIEWER_BAND = "SELECT age_band FROM users WHERE id = :viewer"


def may_open(viewer_band: str, owner_band: str) -> bool:
    return owner_band not in UNDER_16 or viewer_band in MINORS


def may_follow(follower_band: str, followee_band: str) -> bool:
    if follower_band == "under_13" and followee_band not in MINORS:
        return False
    return may_open(follower_band, followee_band)
