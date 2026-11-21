"""GET /users/{id}: visibility by relationship, hidden profiles, cache and anti-scraping limits
(spec 11 §11.3, AC-AUTH-05, AC-PROF-11, AC-PROF-12, TC-PROF-002, TC-PROF-008; 22.5; DEC-064)."""

import asyncio
import sys
from collections.abc import AsyncIterator, Sequence
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest

from app.core.ratelimit import Bucket, LimitClass
from app.modules.profile.views import ProfileViews, PublicCards
from app.modules.profile.visibility import Level

from .people import world

PERSONAL = {"phone", "phone_e164", "birth_date", "full_name", "age", "age_band", "status"}
SHAPE = {"id", "nickname", "avatar_preset", "follow_lists_visible", "counts", "relationship"}


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def w(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    async for env in world(fresh_database):
        yield env


async def look(w: SimpleNamespace, viewer: UUID, owner: UUID) -> Any:
    return await w.client.get(f"/users/{owner}", headers=await w.bearer(viewer))


@pytest.mark.anyio
async def test_ac_auth_05_ac_prof_11_each_viewer_gets_what_its_relationship_allows(
    w: SimpleNamespace,
) -> None:
    owner = await w.member(
        bio="Fan từ thời ông nội",
        favorite_player_text="Số 7 hư cấu",
        favorite_era_text="Những năm 90",
        levels={"favorite_player_text": Level.FOLLOWERS, "favorite_era_text": Level.PRIVATE},
    )
    viewer = await w.member()
    other = (await look(w, viewer, owner)).json()
    assert other["bio"] == "Fan từ thời ông nội"
    assert "favorite_player_text" not in other and "favorite_era_text" not in other
    assert other["relationship"] == {"following": False, "followed_by": False}
    await w.follow(viewer, owner)
    follower = (await look(w, viewer, owner)).json()  # at once: the follower view is not cached
    assert follower["favorite_player_text"] == "Số 7 hư cấu" and "favorite_era_text" not in follower
    assert follower["relationship"] == {"following": True, "followed_by": False}
    assert follower["counts"] == {"followers": 1, "following": 0}
    own = (await look(w, owner, owner)).json()
    assert own["favorite_era_text"] == "Những năm 90"
    assert own["relationship"] == {"following": False, "followed_by": False}


@pytest.mark.anyio
async def test_tc_prof_002_no_personal_data_and_nothing_that_tells_an_age(
    w: SimpleNamespace,
) -> None:
    viewer = await w.member()
    adult, teen = await w.member(), await w.member("16_17")
    shapes = []
    for owner in (adult, teen):
        body = (await look(w, viewer, owner)).json()
        assert not PERSONAL & set(body) and "field_visibility" not in body
        shapes.append(set(body))
    # empty fields are left out like hidden ones, so a new teen profile looks like a new adult one
    assert shapes == [SHAPE, SHAPE]
    filled = await w.member("16_17", bio="Mới vào hội")
    assert "bio" not in (await look(w, viewer, filled)).json()  # followers-only below 18


@pytest.mark.anyio
async def test_ac_prof_12_a_block_either_way_looks_like_a_missing_profile(
    w: SimpleNamespace,
) -> None:
    blocker, blocked = await w.member(), await w.member()
    await w.block(blocker, blocked)
    unknown = await look(w, blocked, uuid7())
    for viewer, owner in ((blocked, blocker), (blocker, blocked)):
        answer = await look(w, viewer, owner)
        assert answer.status_code == 404
        assert answer.json()["error"]["code"] == unknown.json()["error"]["code"] == "NOT_FOUND"
        assert answer.json()["error"]["message"] == unknown.json()["error"]["message"]


@pytest.mark.anyio
async def test_tc_prof_008_hm_prof_205_hidden_owners_look_missing(w: SimpleNamespace) -> None:
    viewer = await w.member()
    suspended = await w.member(status="suspended")
    hidden = [
        suspended,
        await w.member(status="pending_verification"),
        await w.member(status="deleted"),
    ]
    leaving, locked = await w.member(), await w.member("16_17")
    await w.sql("UPDATE users SET deletion_scheduled_for = now() WHERE id = :i", i=leaving)
    await w.sql("UPDATE users SET guardian_pending_lock = true WHERE id = :i", i=locked)
    for owner in [*hidden, leaving, locked]:
        assert (await look(w, viewer, owner)).status_code == 404
    restricted = await w.member(status="restricted")
    assert (await look(w, viewer, restricted)).status_code == 200
    own = await w.client.get("/me", headers=await w.bearer(suspended, "limited.suspended"))
    assert own.status_code == 200  # the owner still reads it with the limited token
    other = await w.client.get(
        f"/users/{viewer}", headers=await w.bearer(suspended, "limited.suspended")
    )
    assert other.json()["error"]["code"] == "SCOPE_INSUFFICIENT"


@pytest.mark.anyio
async def test_22_5_adults_never_open_profiles_of_members_under_16(w: SimpleNamespace) -> None:
    adult, child, teen = await w.member(), await w.member("13_15"), await w.member("16_17")
    assert (await look(w, adult, child)).status_code == 404
    assert (await look(w, teen, child)).status_code == 200
    assert (await look(w, child, adult)).status_code == 200


class FakeRedis:
    def __init__(self) -> None:
        self.store: dict[str, str] = {}

    async def get(self, key: str) -> str | None:
        return self.store.get(key)

    async def set(self, key: str, value: str, ex: int) -> None:
        self.store[key] = value


@pytest.mark.anyio
async def test_only_the_view_of_others_is_cached_and_a_new_version_changes_the_key(
    w: SimpleNamespace,
) -> None:
    redis = FakeRedis()
    w.app.state.views = ProfileViews(w.db, PublicCards(redis, w.app.state.config))  # type: ignore[arg-type]
    owner = await w.member(bio="Một", levels={"fan_since_year": Level.FOLLOWERS})
    viewer, fan = await w.member(), await w.member()
    await w.follow(fan, owner)
    await look(w, fan, owner)  # follower view: never cached
    assert redis.store == {}
    await look(w, viewer, owner)
    assert list(redis.store) == [f"user:pub:{owner}:v1"]
    await w.sql("UPDATE user_profiles SET bio = 'Hai', version = 2 WHERE user_id = :i", i=owner)
    assert (await look(w, viewer, owner)).json()["bio"] == "Hai"
    assert f"user:pub:{owner}:v2" in redis.store


class RecordingLimiter:
    def __init__(self) -> None:
        self.calls: list[tuple[LimitClass, list[str]]] = []

    async def check(self, limit_class: LimitClass, buckets: Sequence[Bucket], **_: Any) -> None:
        self.calls.append((limit_class, [bucket.rule.limit_key for bucket in buckets]))


@pytest.mark.anyio
async def test_profile_views_count_against_reads_and_the_hourly_view_limit(
    w: SimpleNamespace,
) -> None:
    limiter = RecordingLimiter()
    w.app.state.rate_limiter = limiter
    viewer, owner = await w.member(), await w.member()
    await look(w, viewer, owner)
    await look(w, viewer, uuid7())  # a missing profile counts too
    expected = ["ratelimit.read.per_minute", "sec.abuse.profile_views_per_hour"]
    assert limiter.calls == [(LimitClass.PROFILE_VIEW, expected)] * 2


@pytest.mark.anyio
async def test_counts_shown_to_others_match_the_lists_they_can_read(w: SimpleNamespace) -> None:
    adult, teen, child = await w.member(), await w.member("16_17"), await w.member("13_15")
    fan, blocker = await w.member(), await w.member()
    await w.follow(teen, child)  # hidden from adults: the count must not tell
    await w.follow(fan, teen)
    await w.follow(blocker, teen)
    await w.block(blocker, adult)  # hidden from the adult: the count must not tell either
    auth = await w.bearer(adult)
    counts = (await look(w, adult, teen)).json()["counts"]
    lists = {
        kind: (await w.client.get(f"/users/{teen}/{kind}", headers=auth)).json()["data"]
        for kind in ("followers", "following")
    }
    assert counts == {kind: len(rows) for kind, rows in lists.items()}
    assert counts == {"followers": 1, "following": 0}
    own = (await look(w, teen, teen)).json()["counts"]
    assert own == {"followers": 2, "following": 1}  # the owner sees the stored counters
