"""Age bands of 22.2 (spec 10 HM-AUTH-502, TC-AUTH-007, AC-AUTH-11)."""

import asyncio
from datetime import UTC, date, datetime

import pytest

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.settings import Settings
from app.modules.auth.onboarding import VIETNAM, age_band, age_on

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
CONFIG = ConfigService(
    REGISTRY, MemoryConfigSource(), FrozenClock(datetime(2026, 11, 13, tzinfo=UTC))
)
asyncio.run(CONFIG.start())


def test_tc_auth_007_a_29_february_birthday_falls_on_1_march_in_common_years() -> None:
    born = date(2012, 2, 29)  # TC-AUTH-007 says 2010, which has no 29 February; 2012 does
    assert age_on(born, date(2028, 2, 28)) == 15
    assert age_on(born, date(2028, 2, 29)) == 16  # leap year: the real birthday
    assert age_on(born, date(2029, 2, 28)) == 16
    teen = date(2008, 2, 29)
    assert age_band(teen, date(2024, 2, 28), CONFIG) == "13_15"
    assert age_band(teen, date(2024, 2, 29), CONFIG) == "16_17"
    late = date(2004, 2, 29)
    assert age_band(late, date(2022, 2, 28), CONFIG) == "16_17"
    assert age_band(late, date(2022, 3, 1), CONFIG) == "18_plus"


@pytest.mark.parametrize(
    ("born", "band"),
    [
        (date(2010, 11, 14), "13_15"),  # 16 tomorrow: 15 years 364 days (AC-AUTH-11)
        (date(2010, 11, 13), "16_17"),  # exactly 16 today
        (date(2013, 11, 14), "under_13"),
        (date(2013, 11, 13), "13_15"),
        (date(2008, 11, 13), "18_plus"),
    ],
)
def test_ac_auth_11_band_boundaries(born: date, band: str) -> None:
    assert age_band(born, date(2026, 11, 13), CONFIG) == band


def test_the_day_is_the_vietnamese_day() -> None:
    late_evening_utc = datetime(2026, 11, 12, 17, 30, tzinfo=UTC)  # 00:30 on 13/11 in Vietnam
    assert late_evening_utc.astimezone(VIETNAM).date() == date(2026, 11, 13)
