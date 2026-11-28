"""``api`` entrypoint: REST ``/api/v1`` (spec 03 §3.1).

Run with ``uvicorn app.main:create_app --factory``.

The OpenAPI contract is hand-written in ``contracts/openapi/hangmu.v1.yaml`` (spec 03 §3.2), so the
schema FastAPI could generate is not served.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta

import httpx2
from fastapi import Depends, FastAPI
from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff

from .core.clock import Clock, SystemClock
from .core.config import ConfigService, DbConfigSource, MemoryConfigSource, Registry
from .core.config.api import require_supported_app
from .core.config.api import router as config_router
from .core.crypto import key_material
from .core.db import Database
from .core.errors import AppError, CoreError
from .core.http_errors import install_error_handlers
from .core.idempotency import IdempotencyStore
from .core.logging import configure_logging
from .core.pagination import CursorCodec, parse_signing_keys
from .core.ratelimit import RateLimiter, RateLimitHeadersMiddleware, enforce_rate_limit
from .core.request_context import RequestContextMiddleware
from .core.settings import Settings, get_settings
from .core.telemetry import (
    NATIVE_TELEMETRY_OFF,
    TelemetryMiddleware,
    configure_telemetry,
    observe_database,
)
from .modules.admin.activation_api import router as admin_activation_router
from .modules.admin.api import router as admin_router
from .modules.admin.auth_api import router as admin_auth_router
from .modules.admin.invites import Invites
from .modules.admin.security_keys import SecurityKeys, StaffDeps
from .modules.admin.staff import StaffGuard, StaffPermissions, StaffSessions
from .modules.auth.account import AccountService
from .modules.auth.api import router as auth_router
from .modules.auth.guard import Guard
from .modules.auth.login import LoginService
from .modules.auth.onboarding import OnboardingService
from .modules.auth.otp import AuthDeps, OtpService
from .modules.auth.owner import OwnerConfirmation
from .modules.auth.phone_change import PhoneChange
from .modules.auth.refresh import RefreshService
from .modules.auth.sessions import SessionService
from .modules.auth.sms import SMS_TIMEOUT, sms_sender_for
from .modules.auth.tokens import TokenSigner, signing_keys
from .modules.community.api import router as community_router
from .modules.community.comment_api import router as comment_router
from .modules.community.comments import Comments
from .modules.community.deps import Deps
from .modules.community.feed import Feed
from .modules.community.feed_api import router as feed_router
from .modules.community.gates import Gates
from .modules.community.mentions import Candidates
from .modules.community.posts import Posts
from .modules.community.reaction_api import router as reaction_router
from .modules.community.reactions import Reactions
from .modules.community.threads import Threads
from .modules.moderation.premod import RulePolicy
from .modules.privacy.api import router as privacy_router
from .modules.privacy.consents import ConsentService
from .modules.profile.api import router as profile_router
from .modules.profile.follows import Follows
from .modules.profile.lists import FollowLists
from .modules.profile.service import ProfileService
from .modules.profile.views import ProfileViews, PublicCards

_log = logging.getLogger("hangmu.app")


def _cursor_keys(settings: Settings) -> dict[str, bytes]:
    if settings.cursor_keys is not None:
        return parse_signing_keys(settings.cursor_keys.get_secret_value())
    if settings.app_env in ("local", "ci"):
        return {"ephemeral": os.urandom(32)}  # cursors die with the process; fine for tests
    raise RuntimeError("CURSOR_KEYS is required outside local and ci")


def _redis(settings: Settings) -> Redis | None:
    if settings.redis_url is not None:
        timeout = settings.redis_timeout_seconds
        # One immediate retry (a pooled connection may be stale after a failover). The client's
        # default backs off for seconds, which would stall every request while Redis is down.
        return Redis.from_url(
            settings.redis_url.get_secret_value(),
            socket_timeout=timeout,
            socket_connect_timeout=timeout,
            retry=Retry(NoBackoff(), retries=1),
        )
    if settings.app_env in ("local", "ci"):
        _log.warning("REDIS_URL is not set: rate limits are off (local and ci only)")
        return None
    raise RuntimeError("REDIS_URL is required outside local and ci")


def _attach_commands(app: FastAPI, database: Database | None, http: httpx2.AsyncClient) -> None:
    """Services that write: they need the database (spec 03 §3.2.2, 10_AUTH)."""
    app.state.otp = app.state.login = app.state.guard = app.state.idempotency = None
    app.state.identify = app.state.refresh = app.state.sessions = app.state.onboarding = None
    app.state.consents = app.state.profiles = app.state.accounts = None
    app.state.views = app.state.follows = app.state.lists = None
    app.state.owner_confirmation = app.state.phone_change = app.state.posts = None
    app.state.comments = app.state.threads = app.state.reactions = app.state.feed = None
    app.state.mention_candidates = None
    if database is None:
        return
    settings, registry, config = app.state.settings, app.state.registry, app.state.config
    clock = app.state.clock
    observe_database(database)
    app.state.idempotency = IdempotencyStore(
        database,
        clock,
        ttl=timedelta(hours=registry.value("api.idempotency.ttl_hours")),
        in_progress_timeout=timedelta(
            seconds=registry.value("api.idempotency.in_progress_timeout_seconds")
        ),
    )
    sms = sms_sender_for(settings, registry.value("qa.test_hooks.allowed_envs"), http)
    app.state.keys = key_material(settings)
    deps = AuthDeps(database, app.state.keys, config, clock, sms, app.state.rate_limiter)
    app.state.otp = OtpService(deps)
    ttl = timedelta(minutes=registry.value("auth.access_token.ttl_minutes"))
    tokens = TokenSigner(signing_keys(settings), clock, ttl)
    app.state.login = LoginService(deps, app.state.otp, tokens)
    app.state.guard = Guard(deps, tokens, app.state.redis)
    app.state.identify = app.state.guard.identify
    app.state.refresh = RefreshService(deps, tokens, app.state.guard)
    app.state.sessions = SessionService(deps)
    app.state.onboarding = OnboardingService(deps)
    app.state.accounts = AccountService(deps)
    app.state.owner_confirmation = OwnerConfirmation(deps)
    app.state.phone_change = PhoneChange(deps, app.state.otp)
    app.state.consents = ConsentService(database, clock)
    app.state.profiles = ProfileService(deps)
    app.state.views = ProfileViews(database, PublicCards(app.state.redis, config))
    app.state.follows = Follows(database, config, clock)
    app.state.lists = FollowLists(database, config, app.state.cursors)
    gates = Gates(app.state.consents)
    community = Deps(database, config, clock, gates, RulePolicy(config, clock), app.state.cursors)
    app.state.posts = Posts(database, config, clock, gates, community.premod)
    app.state.comments, app.state.threads = Comments(community), Threads(community)
    app.state.reactions = Reactions(community)
    app.state.feed = Feed(community, app.state.redis)
    app.state.mention_candidates = Candidates(community)


def _bff_key(settings: Settings) -> bytes:
    if settings.admin_bff_key is not None:
        return settings.admin_bff_key.get_secret_value().encode()
    if settings.app_env in ("local", "ci"):
        return os.urandom(32)  # nobody reaches the admin until ADMIN_BFF_KEY is set
    raise RuntimeError("ADMIN_BFF_KEY is required outside local and ci")


def _relying_party(settings: Settings) -> tuple[str, str]:
    if settings.admin_rp_id and settings.admin_origin:
        return settings.admin_rp_id, settings.admin_origin
    if settings.app_env in ("local", "ci"):
        return "localhost", "http://localhost:3000"  # `pnpm dev` of web/
    raise RuntimeError("ADMIN_RP_ID and ADMIN_ORIGIN are required outside local and ci")


def _attach_admin(app: FastAPI, database: Database | None) -> None:
    """Staff sessions, permissions and the guard of /api/v1/admin (19, DEC-067)."""
    app.state.staff_sessions = app.state.staff_guard = app.state.security_keys = None
    app.state.invites = None
    if database is None:
        return
    config, clock = app.state.config, app.state.clock
    app.state.staff_sessions = StaffSessions(database, config, clock)
    app.state.staff_permissions = StaffPermissions(config, clock)
    app.state.staff_guard = StaffGuard(
        database,
        app.state.staff_sessions,
        app.state.staff_permissions,
        config,
        _bff_key(app.state.settings),
    )
    deps = StaffDeps(database, config, clock, app.state.staff_sessions, app.state.staff_permissions)
    relying_party = _relying_party(app.state.settings)
    app.state.security_keys = SecurityKeys(deps, relying_party)
    app.state.invites = Invites(deps, relying_party, app.state.keys.otp)


def _include_routers(app: FastAPI) -> None:
    for router in (
        config_router,
        auth_router,
        privacy_router,
        feed_router,  # before /users/{user_id} of the profile router
        profile_router,
        community_router,
        comment_router,
        reaction_router,
        admin_router,
        admin_auth_router,
        admin_activation_router,
    ):
        app.include_router(router)


def _attach_probes(app: FastAPI, database: Database | None) -> None:
    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        """Liveness probe: the process serves requests."""
        return {"status": "ok"}

    @app.get("/readyz", include_in_schema=False)
    async def readyz() -> dict[str, str]:
        """Readiness probe: the database answers."""
        if database is None or not await database.ping():
            raise AppError(CoreError.SERVICE_UNAVAILABLE, "database not ready")
        return {"status": "ready"}


def create_app(
    settings: Settings | None = None,
    *,
    redis: Redis | None = None,
    clock: Clock | None = None,
    http: httpx2.AsyncClient | None = None,
) -> FastAPI:
    """End-to-end tests pass fakes for what lies outside the process: ``redis`` replaces the
    client of ``REDIS_URL``, ``clock`` the system clock, ``http`` the client for SMS aggregators
    (the caller then closes it)."""
    settings = settings or get_settings()
    clock = clock or SystemClock()
    configure_logging(settings.log_level)
    configure_telemetry(settings, "api")
    registry = Registry.load(settings.config_dir, settings.app_env)
    database = Database(settings.database_url.get_secret_value()) if settings.database_url else None
    source = DbConfigSource(database) if database is not None else MemoryConfigSource()
    config = ConfigService(registry, source, clock)
    redis = redis if redis is not None else _redis(settings)
    owns_http = http is None
    http = http or httpx2.AsyncClient(timeout=SMS_TIMEOUT.total_seconds())  # SMS aggregators

    async def refresh_forever() -> None:
        while True:
            await asyncio.sleep(config.refresh_interval.total_seconds())
            await config.refresh()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await config.start()
        refresher = asyncio.create_task(refresh_forever())
        yield
        refresher.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await refresher
        if database is not None:
            await database.dispose()
        if redis is not None:
            await redis.aclose()
        if owns_http:
            await http.aclose()

    app = FastAPI(
        title="Hang MU API",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
        dependencies=[Depends(enforce_rate_limit), Depends(require_supported_app)],
        telemetry=NATIVE_TELEMETRY_OFF,
    )
    app.state.settings = settings
    app.state.clock = clock
    app.state.registry = registry
    app.state.config = config
    app.state.cursors = CursorCodec(
        _cursor_keys(settings),
        clock,
        timedelta(hours=registry.value("api.cursor.ttl_hours")),
    )
    app.state.database = database
    app.state.redis = redis
    app.state.rate_limiter = RateLimiter(redis, config, clock) if redis is not None else None
    _attach_commands(app, database, http)
    _attach_admin(app, database)
    install_error_handlers(app)
    _include_routers(app)
    app.add_middleware(RateLimitHeadersMiddleware)
    app.add_middleware(TelemetryMiddleware)
    app.add_middleware(RequestContextMiddleware)

    _attach_probes(app, database)
    return app
