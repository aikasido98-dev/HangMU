"""Vietnamese mobile numbers (spec 10 HM-AUTH-002, TC-AUTH-001; DEC-001: +84 only)."""

import pytest

from app.core.config import Registry
from app.core.settings import Settings
from app.modules.auth.phone import normalize_vn_mobile

PREFIXES = Registry.load(Settings(app_env="ci").config_dir, "ci").value(
    "auth.phone.vn_mobile_prefixes"
)


@pytest.mark.parametrize(
    "typed",
    [
        "0912345678",
        "0912 345 678",
        "0912.345.678",
        "0912-345-678",
        "+84912345678",
        "+84 912 345 678",
        "84912345678",
        "(+84) 912-345-678",
        "+84 0912 345 678",
        " 0912345678 ",
    ],
)
def test_what_people_type_is_normalized_to_e164(typed: str) -> None:
    assert normalize_vn_mobile(typed, PREFIXES) == "+84912345678"  # fictional number


@pytest.mark.parametrize(
    "typed",
    [
        "+12025550123",  # foreign
        "+8612345678901",
        "091234567",  # one digit short
        "09123456789",  # one digit long
        "02438251234",  # Hà Nội landline
        "0212345678",  # 02x is not a mobile prefix
        "0951234567",  # 095 is not allocated to a mobile network
        "09１2345678",  # full-width digit
        "",
        "+84",
        "abcdefghij",
    ],
)
def test_tc_auth_001_other_numbers_are_refused(typed: str) -> None:
    assert normalize_vn_mobile(typed, PREFIXES) is None


def test_every_configured_prefix_is_two_digits() -> None:
    assert PREFIXES and all(len(p) == 2 and p.isdigit() for p in PREFIXES)
    assert normalize_vn_mobile("0321234567", ["32"]) == "+84321234567"
    assert normalize_vn_mobile("0321234567", ["33"]) is None  # the list is the only authority
