"""Members, follows and blocks written straight to PostgreSQL, and an API client that signs them in
(slice 02 tests; spec 11, 18 §18.7, 22.2). Nicknames are fictional."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4, uuid7

import httpx2
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import TokenSigner, signing_keys
from app.modules.profile.visibility import defaults, stored

from .conftest import alembic

T0 = datetime(2026, 11, 20, 18, 0, tzinfo=UTC)  # 01:00 on 21/11 in Vietnam: the dates differ


async def world(database_url: str, **app_options: Any) -> AsyncIterator[SimpleNamespace]:
    """The app on a fresh database, with helpers to add members and sign them in."""
    alembic(database_url, "upgrade", "head")
    clock = FrozenClock(T0)
    app = create_app(Settings(app_env="ci", database_url=database_url), clock=clock, **app_options)
    await app.state.config.start()
    db = app.state.database
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), app.state.config, clock)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    app.state.guard = Guard(deps, tokens, None)
    app.state.identify = app.state.guard.identify

    async def sql(statement: str, **params: Any) -> Any:
        async with db.transaction() as session:
            return await session.execute(text(statement), params)

    async def member(band: str = "18_plus", *, status: str = "active", **profile: Any) -> UUID:
        user = uuid7()
        levels = defaults(band) | profile.pop("levels", {})
        await sql(
            "INSERT INTO users (id, status, age_band, created_at) VALUES (:i, :s, :b, :t)",
            i=user,
            s=status,
            b=band,
            t=T0,
        )
        name = f"fan_{user.hex[-10:]}"
        await sql(
            "INSERT INTO user_profiles (user_id, nickname, nickname_normalized, avatar_preset,"
            " bio, favorite_player_text, favorite_era_text, favorite_topics_text,"
            " fan_since_year, field_visibility, follow_lists_visibility, pred_stats_visibility,"
            " version, created_at, updated_at) VALUES (:i, :n, :n, 'avatar-01', :bio, :player,"
            " :era, :topics, :year, CAST(:fv AS jsonb), :lists, :stats, 1, :t, :t)",
            i=user,
            n=name,
            bio=profile.get("bio"),
            player=profile.get("favorite_player_text"),
            era=profile.get("favorite_era_text"),
            topics=profile.get("favorite_topics_text"),
            year=profile.get("fan_since_year"),
            fv=json.dumps(stored(levels)),
            lists=levels["follow_lists"].value,
            stats=levels["prediction_stats"].value,
            t=T0,
        )
        await sql("INSERT INTO profile_counters (user_id) VALUES (:i)", i=user)
        return user

    async def follow(follower: UUID, followee: UUID) -> None:
        await sql(
            "INSERT INTO follows (follower_id, followee_id, created_at) VALUES (:a, :b, :t)",
            a=follower,
            b=followee,
            t=clock.now(),
        )
        await sql(
            "UPDATE profile_counters SET following_count = following_count + 1 WHERE user_id = :a",
            a=follower,
        )
        await sql(
            "UPDATE profile_counters SET followers_count = followers_count + 1 WHERE user_id = :b",
            b=followee,
        )

    async def block(blocker: UUID, blocked: UUID) -> None:
        await sql(
            "INSERT INTO user_blocks (id, blocker_id, blocked_id, created_at)"
            " VALUES (:i, :a, :b, :t)",
            i=uuid7(),
            a=blocker,
            b=blocked,
            t=T0,
        )

    async def bearer(user: UUID, scope: str = "user") -> dict[str, str]:
        band = (await sql("SELECT age_band FROM users WHERE id = :i", i=user)).scalar_one()
        async with db.transaction() as session:
            login = Login(user, scope, uuid4(), Device("android", "1.4.0"), None)
            issued = await SessionService(deps).create(session, login)
        token = tokens.issue(user, issued.session_id, scope, band)[0]
        return {"Authorization": f"Bearer {token}"}

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api/api/v1") as client:
        yield SimpleNamespace(
            app=app,
            db=db,
            clock=clock,
            client=client,
            sql=sql,
            member=member,
            follow=follow,
            block=block,
            bearer=bearer,
        )
    await db.dispose()
