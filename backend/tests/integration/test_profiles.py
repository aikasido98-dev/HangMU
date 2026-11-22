"""AUTH-03, nickname changes and the rest of the profile on PostgreSQL (spec 10 HM-AUTH-009,
§10.4; 11 HM-PROF-001…003, 105–107, 110, AC-PROF-13, AC-PROF-15, TC-PROF-006; DEC-061, DEC-064)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.errors import AppError
from app.core.settings import Settings
from app.modules.auth.otp import AuthDeps
from app.modules.privacy.consents import ConsentChange, ConsentService
from app.modules.profile.service import ProfileChange, ProfileService
from app.modules.profile.visibility import FIELDS, Level

from .conftest import alembic
from .test_consents import AUTH_09, add_document

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 17, 9, 0, tzinfo=UTC)


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db, clock = Database(fresh_database), FrozenClock(T0)
    source = MemoryConfigSource()
    config = ConfigService(REGISTRY, source, clock)
    await config.start()
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), config, clock)
    consents = ConsentService(db, clock)
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    await add_document(db, "terms", (1, 1), T0 - timedelta(days=1))

    async def account(band: str = "18_plus", *, consented: bool = True) -> UUID:
        """A pending account that finished AUTH-08 (and AUTH-09 when ``consented``)."""
        user = uuid7()
        async with db.transaction() as session:
            await session.execute(
                text(
                    "INSERT INTO users (id, age_band, birth_date_enc, created_at)"
                    " VALUES (:i, :b, 'sealed', :t)"
                ),
                {"i": user, "b": band, "t": T0},
            )
        for consent, version in AUTH_09 if consented else ():
            await consents.change(user, ConsentChange(consent, "grant", version))
        return user

    async def member(nickname: str) -> UUID:
        user = await account()
        await profiles.update(user, 0, ProfileChange(nickname))
        return user

    profiles = ProfileService(deps)
    yield SimpleNamespace(
        db=db,
        clock=clock,
        config=config,
        source=source,
        profiles=profiles,
        consents=consents,
        account=account,
        member=member,
    )
    await db.dispose()


async def refused(call: Any) -> AppError:
    with pytest.raises(AppError) as failed:
        await call
    return failed.value


@pytest.mark.anyio
async def test_hm_auth_009_the_nickname_ends_onboarding_and_activates(
    env: SimpleNamespace,
) -> None:
    early = await env.account(consented=False)
    assert (await env.profiles.me(early)).next_step == "consents"
    error = await refused(env.profiles.update(early, 0, ProfileChange("Quy.Do")))
    assert error.code == "STATE_TRANSITION_INVALID"
    child = await env.account("13_15", consented=False)
    assert (await env.profiles.me(child)).next_step == "guardian"
    assert (await refused(env.profiles.update(child, 0, ProfileChange("Be.Na")))).status == 409

    user = await env.account()
    before = await env.profiles.me(user)
    assert (before.status, before.version, before.next_step) == (
        "pending_verification",
        0,
        "nickname",
    )
    assert (await refused(env.profiles.update(user, 0, ProfileChange()))).details == {
        "fields": [{"field": "nickname", "code": "REQUIRED"}]
    }
    me = await env.profiles.update(user, 0, ProfileChange(" Quy\u200b.Do "))
    assert (me.status, me.nickname, me.version, me.next_step) == ("active", "Quy.Do", 1, "none")
    assert me.avatar_preset is not None and me.avatar_preset.startswith("avatar-")
    async with env.db.transaction() as session:
        audit = (await session.execute(text("SELECT action, actor_id FROM audit_logs"))).all()
        events = (
            await session.execute(text("SELECT event_type, dedupe_key FROM outbox_events"))
        ).all()
    assert [tuple(row) for row in audit] == [("auth.activated", user)]
    assert sorted(tuple(row) for row in events) == [
        ("profile.updated", f"profile.updated:{user}:1"),
        ("user.registered", f"user.registered:{user}"),
    ]
    stale = await refused(env.profiles.update(user, 0, ProfileChange(avatar_preset="avatar-02")))
    assert (stale.code, stale.details) == ("PRECONDITION_FAILED", {"current_version": 1})


@pytest.mark.anyio
async def test_ac_prof_13_names_clash_after_normalising(env: SimpleNamespace) -> None:
    await env.member("Quy.Do")
    other = await env.account()
    for clash in ("QUY.DO", "Quỷ.Đỏ", "Admin", "Báo.MU"):
        assert not await env.profiles.available(other, clash)
        error = await refused(env.profiles.update(other, 0, ProfileChange(clash)))
        assert (error.code, int(error.status)) == ("NICKNAME_UNAVAILABLE", 409)
    assert not await env.profiles.available(other, "ab")
    bad = await refused(env.profiles.update(other, 0, ProfileChange("quy do")))
    assert bad.details == {"fields": [{"field": "nickname", "code": "INVALID"}]}
    assert await env.profiles.available(other, "quy_do")
    assert (await env.profiles.update(other, 0, ProfileChange("quy_do"))).nickname == "quy_do"


@pytest.mark.anyio
async def test_ac_prof_15_hm_prof_107_one_change_a_month_and_the_old_name_is_held(
    env: SimpleNamespace,
) -> None:
    user = await env.member("Alpha.One")
    other = await env.account()
    changed = await env.profiles.update(user, 1, ProfileChange("Beta.Two"))  # first change
    assert (changed.nickname, changed.version) == ("Beta.Two", 2)
    assert not await env.profiles.available(other, "alpha.one")  # held for its owner
    env.clock.advance(timedelta(days=1))
    too_soon = await refused(env.profiles.update(user, 2, ProfileChange("Gamma.Three")))
    assert (too_soon.code, int(too_soon.status)) == ("NICKNAME_CHANGE_TOO_SOON", 429)
    assert too_soon.details == {"next_change_at": (T0 + timedelta(days=30)).isoformat()}
    assert too_soon.headers == {"Retry-After": str(29 * 24 * 3600)}
    avatar = await env.profiles.update(user, 2, ProfileChange(avatar_preset="avatar-07"))
    assert (avatar.nickname, avatar.avatar_preset, avatar.version) == ("Beta.Two", "avatar-07", 3)
    env.clock.advance(timedelta(days=29))
    back = await env.profiles.update(user, 3, ProfileChange("ALPHA.one"))  # the owner takes it back
    assert back.nickname == "ALPHA.one"
    assert not await env.profiles.available(other, "beta.two")
    env.clock.advance(timedelta(days=31))
    assert await env.profiles.available(other, "beta.two")  # the hold is over


@pytest.mark.anyio
async def test_hm_prof_001_003_optional_fields_are_plain_text_and_can_be_cleared(
    env: SimpleNamespace,
) -> None:
    user = await env.member("Quy.Do")
    sent = {
        "bio": " "
        + chr(0x202E)
        + "Fan"
        + chr(0x202C)
        + " từ\tthời ông nội\r\n\r\n\r\n\r\nVẫn vậy ",
        "favorite_player_text": "Số 7\như cấu",
        "fan_since_year": 1999,
    }
    me = await env.profiles.update(user, 1, ProfileChange(fields=sent))
    assert me.fields == {
        "bio": "Fan từ thời ông nội\n\nVẫn vậy",
        "favorite_player_text": "Số 7 hư cấu",
        "favorite_era_text": None,
        "favorite_topics_text": None,
        "fan_since_year": 1999,
    }
    kept = await env.profiles.update(user, 2, ProfileChange(fields={"bio": None}))
    assert kept.fields["bio"] is None and kept.fields["fan_since_year"] == 1999
    for name, value, code in (
        ("bio", "x" * 161, "TOO_LONG"),
        ("favorite_era_text", "x" * 51, "TOO_LONG"),
        ("fan_since_year", 1899, "OUT_OF_RANGE"),
        ("fan_since_year", 2027, "OUT_OF_RANGE"),  # the year after now in Vietnam
    ):
        error = await refused(env.profiles.update(user, 3, ProfileChange(fields={name: value})))
        assert error.details == {"fields": [{"field": name, "code": code}]}
    blank = await env.profiles.update(user, 3, ProfileChange(fields={"bio": "  \n "}))
    assert blank.fields["bio"] is None  # an empty value clears


@pytest.mark.anyio
async def test_hm_prof_110_new_profiles_start_at_the_defaults_of_their_age_band(
    env: SimpleNamespace,
) -> None:
    adult = await env.member("Adult.Fan")
    assert set((await env.profiles.me(adult)).visibility.values()) == {Level.PUBLIC}
    teen = await env.account("16_17")
    expected = dict.fromkeys(FIELDS, Level.FOLLOWERS) | {
        "follow_lists": Level.PUBLIC,  # one default for every age, so it never tells the age
        "prediction_stats": Level.PUBLIC,
    }
    assert (await env.profiles.me(teen)).visibility == expected
    me = await env.profiles.update(teen, 0, ProfileChange("Teen.Fan"))
    assert me.visibility == expected
    assert (me.followers, me.following, me.nickname_changeable_at) == (0, 0, None)


@pytest.mark.anyio
async def test_visibility_changes_are_audited_and_every_write_emits_an_event(
    env: SimpleNamespace,
) -> None:
    user = await env.member("Quy.Do")
    levels = {"bio": Level.PRIVATE, "follow_lists": Level.FOLLOWERS, "fan_since_year": Level.PUBLIC}
    me = await env.profiles.update(user, 1, ProfileChange(visibility=levels))
    assert me.visibility["bio"] == Level.PRIVATE and me.visibility["follow_lists"] == "followers"
    await env.profiles.update(user, 2, ProfileChange(fields={"bio": "Mới"}))
    async with env.db.transaction() as session:
        audit = (
            (
                await session.execute(
                    text(
                        "SELECT changes FROM audit_logs WHERE action = 'profile.visibility_changed'"
                    )
                )
            )
            .scalars()
            .all()
        )
        events = (
            (
                await session.execute(
                    text("SELECT payload FROM outbox_events WHERE event_type = 'profile.updated'")
                )
            )
            .scalars()
            .all()
        )
    assert audit == [
        {
            "bio": {"from": "public", "to": "private"},
            "follow_lists": {"from": "public", "to": "followers"},
        }
    ]
    assert sorted(event["version"] for event in events) == [1, 2, 3]


@pytest.mark.anyio
async def test_tc_prof_006_two_writes_on_the_same_version_one_wins(env: SimpleNamespace) -> None:
    user = await env.member("Quy.Do")
    results = await asyncio.gather(
        env.profiles.update(user, 1, ProfileChange(fields={"bio": "Một"})),
        env.profiles.update(user, 1, ProfileChange(fields={"bio": "Hai"})),
        return_exceptions=True,
    )
    errors = [r for r in results if isinstance(r, AppError)]
    assert len(errors) == 1 and errors[0].code == "PRECONDITION_FAILED"
    assert (await env.profiles.me(user)).version == 2


@pytest.mark.anyio
async def test_only_a_nickname_clash_reads_as_nickname_unavailable(env: SimpleNamespace) -> None:
    user = await env.member("Quy.Do")
    env.source.values["prof.bio.max_chars"] = 5000  # above the column's ceiling (DEC-064 item 6)
    await env.config.refresh()
    with pytest.raises(IntegrityError):  # a server fault, never a nickname message
        await env.profiles.update(user, 1, ProfileChange(fields={"bio": "x" * 1500}))


@pytest.mark.anyio
async def test_tc_prof_005_uploaded_avatars_wait_for_the_media_flag_and_age(
    env: SimpleNamespace,
) -> None:
    adult = await env.member("Adult.Fan")
    photo = uuid7()
    env.source.values["feature.comm.media_image.enabled"] = False
    await env.config.refresh()
    off = await refused(env.profiles.update(adult, 1, ProfileChange(avatar_media_id=photo)))
    assert (off.code, int(off.status)) == ("MEDIA_DISABLED", 403)
    preset = await env.profiles.update(adult, 1, ProfileChange(avatar_preset="avatar-05"))
    assert preset.avatar_preset == "avatar-05"  # presets keep working
    child = uuid7()
    async with env.db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO users (id, status, age_band, birth_date_enc, created_at)"
                " VALUES (:i, 'active', '13_15', 'sealed', :t)"
            ),
            {"i": child, "t": T0},
        )
    young = await refused(
        env.profiles.update(child, 0, ProfileChange("Be.Na", avatar_media_id=photo))
    )
    assert young.code == "MINR_AGE_RESTRICTED"  # the age comes before the flag (12 R39)
    env.source.values["feature.comm.media_image.enabled"] = True
    await env.config.refresh()
    on = await refused(env.profiles.update(adult, 2, ProfileChange(avatar_media_id=photo)))
    assert (on.code, int(on.status)) == ("NOT_FOUND", 404)  # no media belongs to anyone yet


@pytest.mark.anyio
async def test_a_retired_preset_never_blocks_other_edits(env: SimpleNamespace) -> None:
    user = await env.member("Quy.Do")
    await env.profiles.update(user, 1, ProfileChange(avatar_preset="avatar-07"))
    env.source.values["media.avatar.preset_ids"] = ["art-01", "art-02"]  # the designer's set
    await env.config.refresh()
    levels = {"bio": Level.PRIVATE}
    me = await env.profiles.update(user, 2, ProfileChange(visibility=levels))
    assert me.avatar_preset == "avatar-07" and me.visibility["bio"] == Level.PRIVATE
    refused = await refused_call(env, user, 3, ProfileChange(avatar_preset="avatar-08"))
    assert refused.details == {"fields": [{"field": "avatar_preset", "code": "INVALID"}]}


async def refused_call(env: SimpleNamespace, user: Any, version: int, change: ProfileChange) -> Any:
    return await refused(env.profiles.update(user, version, change))
