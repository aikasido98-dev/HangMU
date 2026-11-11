from datetime import UTC, datetime, timedelta
from http import HTTPStatus

import pytest

from app.core.clock import FrozenClock, SystemClock
from app.core.errors import AppError, CoreError, register_error, registered_codes, status_of


def test_every_core_code_is_registered_with_its_status() -> None:
    assert {c.value for c in CoreError} <= set(registered_codes())
    assert status_of(CoreError.IDEMPOTENCY_IN_PROGRESS) == HTTPStatus.CONFLICT
    assert status_of(CoreError.PRECONDITION_REQUIRED) == HTTPStatus.PRECONDITION_REQUIRED
    assert status_of(CoreError.APP_VERSION_UNSUPPORTED) == HTTPStatus.UPGRADE_REQUIRED


def test_register_error_rejects_a_conflicting_status() -> None:
    register_error("TEST_SAMPLE_CONFLICT", HTTPStatus.CONFLICT)
    register_error("TEST_SAMPLE_CONFLICT", HTTPStatus.CONFLICT)
    with pytest.raises(ValueError, match="already registered"):
        register_error("TEST_SAMPLE_CONFLICT", HTTPStatus.GONE)
    with pytest.raises(KeyError, match="unregistered"):
        AppError("TEST_NEVER_REGISTERED")


def test_frozen_clock_moves_only_when_told() -> None:
    clock = FrozenClock(datetime(2026, 11, 11, 7, 0, tzinfo=UTC))
    start = clock.now()
    clock.advance(timedelta(seconds=90))
    assert clock.now() - start == timedelta(seconds=90)
    with pytest.raises(ValueError, match="timezone-aware"):
        FrozenClock(datetime(2026, 11, 11))


def test_system_clock_is_utc_aware() -> None:
    assert SystemClock().now().tzinfo is UTC
