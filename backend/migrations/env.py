"""Alembic environment (spec 03 §3.6 migration rules, P-L §L.5).

Migrations are hand-written SQL in expand/contract steps; autogenerate is only a draft (ADR-004).
Every connection sets ``lock_timeout`` from ``migration.lock_timeout_seconds`` in the registry.
"""

from __future__ import annotations

from alembic import context
from sqlalchemy import create_engine, text

from app.core.config import Registry
from app.core.settings import get_settings


def _lock_timeout_seconds() -> int:
    settings = get_settings()
    return int(
        Registry.load(settings.config_dir, settings.app_env).value("migration.lock_timeout_seconds")
    )


def _url() -> str:
    override = context.get_x_argument(as_dictionary=True).get("url")
    if override:
        return str(override)
    database_url = get_settings().database_url
    if database_url is None:
        raise SystemExit("DATABASE_URL is required to run migrations")
    return database_url.get_secret_value()


def run_offline() -> None:
    """Render SQL for review without a database (``alembic upgrade head --sql``)."""
    context.configure(url=_url(), literal_binds=True, transaction_per_migration=True)
    with context.begin_transaction():
        context.execute(f"SET lock_timeout = '{_lock_timeout_seconds()}s'")
        context.run_migrations()


def run_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as connection:
        connection.execute(text(f"SET lock_timeout = '{_lock_timeout_seconds()}s'"))
        connection.commit()
        context.configure(connection=connection, transaction_per_migration=True)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
