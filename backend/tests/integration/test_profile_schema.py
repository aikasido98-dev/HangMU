"""Profile, follow and block tables of migration 0012 (spec 11 §11.7, 18 §18.7, DEC-064)."""

import json
from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import UUID, uuid7

import pytest
from sqlalchemy import Connection, create_engine, text

from .conftest import alembic
from .test_auth_schema import fails

AT = datetime(2026, 11, 20, tzinfo=UTC)
LEVELS = ("bio", "favorite_player_text", "favorite_era_text", "favorite_topics_text")


def add_member(conn: Connection, band: str = "18_plus", nickname: str | None = None) -> UUID:
    user = uuid7()
    conn.execute(
        text("INSERT INTO users (id, status, age_band, created_at) VALUES (:i, 'active', :b, :t)"),
        {"i": user, "b": band, "t": AT},
    )
    name = nickname or f"fan_{user.hex[-8:]}"
    conn.execute(
        text(
            "INSERT INTO user_profiles (user_id, nickname, nickname_normalized, avatar_preset,"
            " version, created_at, updated_at) VALUES (:i, :n, :n, 'avatar-01', 1, :t, :t)"
        ),
        {"i": user, "n": name, "t": AT},
    )
    return user


@pytest.fixture
def db(fresh_database: str) -> Iterator[Connection]:
    alembic(fresh_database, "upgrade", "0011")
    engine = create_engine(fresh_database)
    with engine.connect() as conn:
        adult, teen = add_member(conn), add_member(conn, "16_17")
        conn.commit()
        alembic(fresh_database, "upgrade", "head")
        conn.info.update(adult=adult, teen=teen)
        yield conn
    engine.dispose()


def visibility(conn: Connection, user: object) -> tuple[dict[str, object], str, str]:
    row = conn.execute(
        text(
            "SELECT field_visibility, follow_lists_visibility, pred_stats_visibility"
            " FROM user_profiles WHERE user_id = :i"
        ),
        {"i": user},
    ).one()
    return row[0], row[1], row[2]


def test_existing_profiles_get_the_defaults_of_their_age_band(db: Connection) -> None:
    fields, lists, stats = visibility(db, db.info["adult"])
    assert fields == {"v": 1, "fan_since_year": "public"} | dict.fromkeys(LEVELS, "public")
    assert (lists, stats) == ("public", "public")
    fields, lists, stats = visibility(db, db.info["teen"])
    assert set(fields.values()) == {1, "followers"} and (lists, stats) == ("public", "public")
    counters = "SELECT count(*) FROM profile_counters WHERE followers_count = 0"
    assert db.execute(text(counters)).scalar_one() == 2


def test_code_without_the_new_columns_still_inserts_with_safe_defaults(db: Connection) -> None:
    user = uuid7()
    db.execute(
        text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
        {"i": user, "t": AT},
    )
    db.execute(
        text(
            "INSERT INTO user_profiles (user_id, nickname, nickname_normalized, avatar_preset,"
            " version, created_at, updated_at) VALUES (:i, 'x', 'x', 'avatar-01', 1, :t, :t)"
        ),
        {"i": user, "t": AT},
    )  # as a slice 01 process does during a rolling deploy (P-G G.9)
    fields, lists, stats = visibility(db, user)
    assert set(fields.values()) == {1, "followers"} and (lists, stats) == ("public", "public")


@pytest.mark.parametrize(
    "value",
    [
        {"v": 1, "bio": "public"},  # a key is missing
        {"v": 2} | dict.fromkeys((*LEVELS, "fan_since_year"), "public"),
        {"v": 1, "bio": "friends"} | dict.fromkeys((*LEVELS[1:], "fan_since_year"), "public"),
        {"v": 1, "bio": None} | dict.fromkeys((*LEVELS[1:], "fan_since_year"), "public"),
    ],
)
def test_field_visibility_follows_its_schema(db: Connection, value: dict[str, object]) -> None:
    update = "UPDATE user_profiles SET field_visibility = CAST(:v AS jsonb) WHERE user_id = :i"
    error = fails(db, update, v=json.dumps(value), i=db.info["adult"])
    assert "ck_user_profiles_field_visibility" in error


def test_columns_take_only_the_values_of_the_spec(db: Connection) -> None:
    user = db.info["adult"]
    for statement in (
        "UPDATE user_profiles SET follow_lists_visibility = 'friends' WHERE user_id = :i",
        "UPDATE user_profiles SET bio = repeat('a', 1001) WHERE user_id = :i",
        "UPDATE user_profiles SET favorite_era_text = repeat('a', 201) WHERE user_id = :i",
        "UPDATE user_profiles SET fan_since_year = 0 WHERE user_id = :i",
        "UPDATE profile_counters SET followers_count = -1 WHERE user_id = :i",
    ):
        assert "check" in fails(db, statement, i=user)


def test_a_follow_is_one_row_and_never_of_oneself(db: Connection) -> None:
    adult, teen = db.info["adult"], db.info["teen"]
    insert = "INSERT INTO follows (follower_id, followee_id, created_at) VALUES (:a, :b, :t)"
    db.execute(text(insert), {"a": adult, "b": teen, "t": AT})
    assert "follows_pkey" in fails(db, insert, a=adult, b=teen, t=AT)
    assert "ck_follows_not_self" in fails(db, insert, a=adult, b=adult, t=AT)
    db.execute(text(insert), {"a": teen, "b": adult, "t": AT})  # following back is another row


def test_one_active_block_per_pair_and_history_is_kept(db: Connection) -> None:
    adult, teen = db.info["adult"], db.info["teen"]
    insert = (
        "INSERT INTO user_blocks (id, blocker_id, blocked_id, created_at) VALUES (:id, :a, :b, :t)"
    )
    first = uuid7()
    db.execute(text(insert), {"id": first, "a": adult, "b": teen, "t": AT})
    assert "uq_user_blocks_active" in fails(db, insert, id=uuid7(), a=adult, b=teen, t=AT)
    assert "ck_user_blocks_not_self" in fails(db, insert, id=uuid7(), a=adult, b=adult, t=AT)
    db.execute(
        text("UPDATE user_blocks SET removed_at = :t WHERE id = :id"), {"t": AT, "id": first}
    )
    db.execute(text(insert), {"id": uuid7(), "a": adult, "b": teen, "t": AT})  # blocked again


def test_downgrade_and_upgrade_again(fresh_database: str) -> None:
    alembic(fresh_database, "upgrade", "head")
    alembic(fresh_database, "downgrade", "0011")
    alembic(fresh_database, "upgrade", "head")
