"""Visibility levels and the 22.5 age rules of profiles (spec 11 HM-PROF-101, 110, 202; 22.5;
DEC-064)."""

import itertools

import pytest

from app.modules.profile.access import may_follow, may_open
from app.modules.profile.visibility import (
    FIELDS,
    SWITCHES,
    Level,
    Relationship,
    defaults,
    loaded,
    project,
    sees,
    stored,
)

VALUES = {
    "bio": "Fan từ thời ông nội",
    "favorite_player_text": "Số 7 hư cấu",
    "favorite_era_text": "Những năm 90",
    "favorite_topics_text": "Chiến thuật",
    "fan_since_year": 1999,
}
EXPECTED = {  # who sees each level (HM-PROF-101)
    Level.PUBLIC: {Relationship.SELF, Relationship.FOLLOWER, Relationship.OTHER},
    Level.FOLLOWERS: {Relationship.SELF, Relationship.FOLLOWER},
    Level.PRIVATE: {Relationship.SELF},
}
BANDS = ("unknown", "under_13", "13_15", "16_17", "18_plus")


@pytest.mark.parametrize(
    ("field", "level", "relationship"), list(itertools.product(FIELDS, Level, Relationship))
)
def test_tc_prof_001_each_field_at_each_level_for_each_relationship(
    field: str, level: Level, relationship: Relationship
) -> None:
    others = [name for name in FIELDS if name != field]
    levels = {field: level} | dict.fromkeys(others, Level.PRIVATE)
    shown = project(VALUES, levels, relationship)
    if relationship in EXPECTED[level]:
        assert shown[field] == VALUES[field]
    else:
        assert field not in shown  # left out, never null (11 §11.3 rule 1)
    expected_others = set(others) if relationship is Relationship.SELF else set()
    assert set(shown) - {field} == expected_others


def test_tc_prof_001_switches_without_a_field_follow_the_same_levels() -> None:
    for level, relationship in itertools.product(Level, Relationship):
        assert sees(relationship, level) == (relationship in EXPECTED[level])


def test_hm_prof_110_members_under_18_start_at_followers_adults_at_public() -> None:
    assert defaults("18_plus") == dict.fromkeys(SWITCHES, Level.PUBLIC)
    lists_and_stats = {"follow_lists": Level.PUBLIC, "prediction_stats": Level.PUBLIC}
    for band in ("under_13", "13_15", "16_17", "unknown"):
        assert defaults(band) == dict.fromkeys(FIELDS, Level.FOLLOWERS) | lists_and_stats


def test_levels_round_trip_through_the_stored_form() -> None:
    levels = dict(zip(SWITCHES, itertools.cycle(Level), strict=False))
    row = stored(levels)
    assert row["v"] == 1 and set(row) == {"v", *FIELDS}
    assert loaded(row, levels["follow_lists"], levels["prediction_stats"]) == levels


def test_22_5_adults_never_open_or_follow_members_under_16() -> None:
    for viewer, owner in itertools.product(BANDS, BANDS):
        hidden = owner in ("under_13", "13_15") and viewer in ("18_plus", "unknown")
        assert may_open(viewer, owner) is not hidden
        assert not (hidden and may_follow(viewer, owner))


def test_22_5_members_under_13_follow_only_members_under_18() -> None:
    allowed = {band for band in BANDS if may_follow("under_13", band)}
    assert allowed == {"under_13", "13_15", "16_17"}
    for band in ("13_15", "16_17", "18_plus"):  # older members may follow anyone they can open
        assert may_follow(band, "18_plus") and may_follow(band, "16_17")
    assert may_follow("13_15", "under_13") and not may_follow("18_plus", "13_15")
