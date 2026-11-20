"""TC-PROF-001 over HTTP, the exit condition of slice 02 (spec 31 §31.6): every optional field at
every level for every relationship (self, follower, other), plus the follow lists (spec 11
HM-PROF-101, HM-PROF-203, §11.3 rule 1; DEC-064 items 1 and 3)."""

import asyncio
import itertools
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any

import pytest

from app.modules.profile.visibility import FIELDS, Level

from .people import world

VALUES: dict[str, Any] = {
    "bio": "Fan từ thời ông nội",
    "favorite_player_text": "Số 7 hư cấu",
    "favorite_era_text": "Những năm 90",
    "favorite_topics_text": "Chiến thuật",
    "fan_since_year": 1999,
}
SEES = {  # HM-PROF-101
    Level.PUBLIC: {"self", "follower", "other"},
    Level.FOLLOWERS: {"self", "follower"},
    Level.PRIVATE: {"self"},
}


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


@pytest.mark.anyio
@pytest.mark.parametrize("band", ["18_plus", "16_17"])
async def test_tc_prof_001_the_visibility_matrix_over_http(w: SimpleNamespace, band: str) -> None:
    other, follower = await w.member(band), await w.member(band)
    for level in Level:
        levels = dict.fromkeys(FIELDS, level) | {"follow_lists": level}
        owner = await w.member(band, levels=levels, **VALUES)
        await w.follow(follower, owner)
        viewers = {"self": owner, "follower": follower, "other": other}
        for relationship, viewer in viewers.items():
            auth = await w.bearer(viewer)
            body = (await w.client.get(f"/users/{owner}", headers=auth)).json()
            shown = {name for name in FIELDS if name in body}
            expected = set(FIELDS) if relationship in SEES[level] else set()
            assert shown == expected, (level, relationship)
            assert all(body[name] == VALUES[name] for name in shown)
            lists_open = relationship in SEES[level]
            assert body["follow_lists_visible"] is lists_open, (level, relationship)
            for kind in ("followers", "following"):
                answer = await w.client.get(f"/users/{owner}/{kind}", headers=auth)
                assert answer.status_code == (200 if lists_open else 404), (level, kind)


@pytest.mark.anyio
async def test_tc_prof_001_each_field_follows_its_own_level(w: SimpleNamespace) -> None:
    viewer = await w.member()
    for combination in itertools.islice(itertools.product(Level, repeat=len(FIELDS)), 0, None, 27):
        levels = dict(zip(FIELDS, combination, strict=True))
        owner = await w.member(levels=levels, **VALUES)
        body = (await w.client.get(f"/users/{owner}", headers=await w.bearer(viewer))).json()
        assert {name for name in FIELDS if name in body} == {
            name for name, level in levels.items() if level is Level.PUBLIC
        }
