"""Age rules of the 22.5 matrix for opening a profile and following (spec 22 §22.5, 11 HM-PROF-110,
HM-PROF-202; DEC-064 items 2 and 4).

Adults never open the profile of a member under 16 (the leaderboard row of 22.5, applied to every
way in) and never follow one; a member under 13 follows only members under 18. A refusal because of
the other member's age looks exactly like a missing profile (404), so it never tells their age
(22.5). An unknown band counts as an adult on the other side, which is the safer reading.
"""

from __future__ import annotations

MINORS = frozenset({"under_13", "13_15", "16_17"})
UNDER_16 = frozenset({"under_13", "13_15"})


def may_open(viewer_band: str, owner_band: str) -> bool:
    return owner_band not in UNDER_16 or viewer_band in MINORS


def may_follow(follower_band: str, followee_band: str) -> bool:
    if follower_band == "under_13" and followee_band not in MINORS:
        return False
    return may_open(follower_band, followee_band)
