"""Nickname format, normal form, reserved names and press words (spec 11 HM-PROF-105, 106)."""

import pytest

from app.core.config.registry import Registry
from app.core.settings import Settings
from app.modules.profile.nickname import (
    display_form,
    has_press_word,
    is_reserved,
    normal_form,
    problem_of,
)

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
RESERVED = REGISTRY.value("prof.nickname.reserved")
PRESS = REGISTRY.value("legal.name_denylist.press_terms")
MIN, MAX = (REGISTRY.value(f"prof.nickname.{k}_chars") for k in ("min", "max"))


def test_ac_prof_13_case_and_diacritics_clash_but_dot_and_underscore_differ() -> None:
    taken = normal_form("Quy.Do")
    assert normal_form("QUY.DO") == normal_form("Quỷ.Đỏ") == taken
    assert normal_form("quy_do") != taken


def test_ac_prof_14_lookalike_letters_never_pass() -> None:
    assert problem_of(display_form("аdmin"), MIN, MAX) is not None  # Cyrillic а
    assert normal_form("c0ol") == normal_form("cool")  # TR39: 0 → O
    assert normal_form("rnanucian") == normal_form("Manucian")  # TR39: m → rn
    assert normal_form("1uke") == normal_form("luke")  # TR39: 1 → l
    assert is_reserved("ADMIN", RESERVED) and is_reserved("Hang_MU", RESERVED)
    assert is_reserved("rnoderator", RESERVED) and not is_reserved("admin2", RESERVED)


def test_tc_prof_003_zero_width_and_bidi_characters_are_dropped() -> None:
    for sneaky in ("Quy\u200b.Do", "\u202eQuy.Do", "Quy\u200d.Do\u2066", " Quy.Do\ufeff "):
        assert display_form(sneaky) == "Quy.Do"
    assert display_form("ＱＵＹ．ＤＯ") == "QUY.DO"  # full-width forms fold under NFKC


@pytest.mark.parametrize(
    ("nickname", "problem"),
    [
        ("Nguyễn.Văn.Bảo", None),
        ("Đức_99", None),
        ("Ơn.Trời_Ư", None),
        ("ab", "TOO_SHORT"),
        ("a" * 31, "TOO_LONG"),
        ("quy do", "INVALID"),
        ("quy-do", "INVALID"),
        ("quy@do", "INVALID"),
        ("Quỷ⚽", "INVALID"),
        ("Çelik", "INVALID"),
        ("민준_mu", "INVALID"),
    ],
)
def test_hm_prof_105_letters_digits_dot_underscore_three_to_thirty(
    nickname: str, problem: str | None
) -> None:
    found = problem_of(display_form(nickname), MIN, MAX)
    assert (found.code if found else None) == problem


@pytest.mark.parametrize(
    ("nickname", "press"),
    [
        ("Báo.MU", True),
        ("TapChiBongDa", True),
        ("Tạp_Chí_Quỷ_Đỏ", True),
        ("MU_News", True),
        ("ThoiBao.Reds", True),
        ("TinTucChinhThuc", True),
        ("Bảo.Ngọc", False),  # a given name, not "báo"
        ("GiaBao_99", False),
        ("Andrew.Smith", False),
    ],
)
def test_hm_prof_106_press_words(nickname: str, press: bool) -> None:
    assert has_press_word(nickname, PRESS) is press
