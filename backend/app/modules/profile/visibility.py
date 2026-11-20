"""Who sees which profile field (spec 11 HM-PROF-101…104, 110, §11.3 rule 1; DEC-005; DEC-064).

Seven switches, each at one of three levels: ``public`` (every signed-in member), ``followers``
(members who follow the owner) and ``private`` (the owner only). There is no public web surface, so
``public`` never reaches anyone signed out. A viewer stands to an owner as ``self``, ``follower``
or ``other``; a field the viewer may not see is left out of the response, never sent as ``null``
(11 §11.3 rule 1, HM-API-202), and the filtering happens here on the server (11 §11.10).

Nickname and avatar are always shown (HM-PROF-102). Full name, birth date, phone number, age and
age band are never part of another member's profile (HM-PROF-002, HM-PROF-104).
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from typing import Any


class Level(StrEnum):
    PUBLIC = "public"
    FOLLOWERS = "followers"
    PRIVATE = "private"


class Relationship(StrEnum):
    SELF = "self"
    FOLLOWER = "follower"  # the viewer follows the owner
    OTHER = "other"


TEXT_FIELDS = ("bio", "favorite_player_text", "favorite_era_text", "favorite_topics_text")
FIELDS = (*TEXT_FIELDS, "fan_since_year")  # kept in user_profiles.field_visibility
SWITCHES = (*FIELDS, "follow_lists", "prediction_stats")  # DEC-064 item 1
SCHEMA_VERSION = 1

_SEES: Mapping[Relationship, frozenset[Level]] = {
    Relationship.SELF: frozenset(Level),
    Relationship.FOLLOWER: frozenset({Level.PUBLIC, Level.FOLLOWERS}),
    Relationship.OTHER: frozenset({Level.PUBLIC}),
}


def sees(relationship: Relationship, level: Level) -> bool:
    return level in _SEES[relationship]


def defaults(age_band: str) -> dict[str, Level]:
    """Levels of a new profile (DEC-064 item 1): the five optional fields start ``public`` from 18
    and ``followers`` below 18 or when the band is unknown (DEC-005, HM-PROF-110, 22.5); follow
    lists and prediction stats start ``public`` for everyone (HM-PROF-203, HM-PROF-103), since a
    default that depended on age would show through whether the list opens. Written once; a
    birthday never relaxes them (HM-MINR-002)."""
    level = Level.PUBLIC if age_band == "18_plus" else Level.FOLLOWERS
    return dict.fromkeys(FIELDS, level) | {
        "follow_lists": Level.PUBLIC,
        "prediction_stats": Level.PUBLIC,
    }


def project(
    values: Mapping[str, Any], levels: Mapping[str, Level], relationship: Relationship
) -> dict[str, Any]:
    """The optional fields of ``values`` this viewer may see (11 §11.3 rule 1)."""
    return {name: value for name, value in values.items() if sees(relationship, levels[name])}


def stored(levels: Mapping[str, Level]) -> dict[str, Any]:
    """``user_profiles.field_visibility``: the five field levels under a schema version."""
    return {"v": SCHEMA_VERSION} | {name: levels[name].value for name in FIELDS}


def loaded(
    field_visibility: Mapping[str, Any], follow_lists: str, prediction_stats: str
) -> dict[str, Level]:
    """The seven levels of a stored profile."""
    levels = {name: Level(field_visibility[name]) for name in FIELDS}
    return levels | {
        "follow_lists": Level(follow_lists),
        "prediction_stats": Level(prediction_stats),
    }
