"""``python -m app.workers worker|scheduler`` — entrypoints of the backend image (spec 03 §3.1)."""

from __future__ import annotations

import asyncio
import signal
import sys

from app.core.clock import SystemClock
from app.core.config import ConfigService, DbConfigSource, Registry
from app.core.db import Database
from app.core.logging import configure_logging
from app.core.settings import get_settings
from app.core.telemetry import configure_telemetry, observe_database
from app.modules.auth.purge import AccountPurge
from app.modules.profile.counters import CounterReconciliation

from .runtime import Job, relay_for, run_scheduler, run_worker


async def _main(role: str) -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    configure_telemetry(settings, role)
    if settings.database_url is None:
        raise SystemExit("DATABASE_URL is required")
    db, clock = Database(settings.database_url.get_secret_value()), SystemClock()
    observe_database(db)
    registry = Registry.load(settings.config_dir, settings.app_env)
    relay = relay_for(db, clock, registry)
    stop = asyncio.Event()
    if sys.platform != "win32":
        for sig in (signal.SIGTERM, signal.SIGINT):
            asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    try:
        if role == "worker":
            await run_worker(relay, stop)
        else:
            config = ConfigService(registry, DbConfigSource(db), clock)
            await config.start()
            purge = AccountPurge(db, clock, config)
            jobs: tuple[tuple[str, Job], ...] = (
                ("config_refresh", config.refresh),  # values changed in ADM-08 apply next hour
                ("pending_accounts", purge.pending_accounts),
                ("otp_challenges", purge.otp_challenges),
                ("sms_volume", purge.sms_volume),
                ("profile_counters", CounterReconciliation(db, clock).run),  # nightly, from 02:00
            )
            await run_scheduler(db, clock, relay, stop, jobs)
    finally:
        await db.dispose()


def main() -> None:
    role = sys.argv[1] if len(sys.argv) > 1 else ""
    if role not in ("worker", "scheduler"):
        raise SystemExit("usage: python -m app.workers worker|scheduler")
    # psycopg's async mode needs a selector loop on Windows (local development only).
    factory = asyncio.SelectorEventLoop if sys.platform == "win32" else None
    asyncio.run(_main(role), loop_factory=factory)


if __name__ == "__main__":
    main()
