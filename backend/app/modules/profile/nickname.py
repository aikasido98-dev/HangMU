"""Nickname rules of spec 11 HM-PROF-105, HM-PROF-106 and their normal form (DEC-061).

A nickname has ``prof.nickname.min_chars``–``max_chars`` characters: Latin letters, with the
Vietnamese diacritics, digits, ``.`` and ``_``. Invisible format characters (zero-width, bidi
controls) are dropped before anything else, so they are neither stored nor compared (TC-PROF-003).

Two nicknames clash when their normal forms are equal: NFKC, lower case, no diacritics
(``đ`` → ``d``), then the TR39 skeleton. Over this alphabet the skeleton of Unicode 16.0
``confusables.txt`` maps only ``0`` → ``O`` (lower-cased to ``o``), ``1`` → ``l`` and ``m`` →
``rn`` (``I`` → ``l`` is moot after lower case). ``.`` and ``_`` stay different (AC-PROF-13).

Reserved names are compared without ``.`` and ``_``. Press words (NĐ 147 Đ26) are looked for
inside the nickname: a word of four or more letters without its diacritics, so ``TapChiMU`` is
caught; a shorter word with them, so ``báo`` catches ``Báo.MU`` but not the given name ``Bảo``.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

# Combining marks of Vietnamese: the five tones, circumflex, breve and horn.
_VIETNAMESE_MARKS = frozenset("\u0300\u0301\u0303\u0309\u0323\u0302\u0306\u031b")
_SKELETON = str.maketrans({"0": "o", "1": "l", "m": "rn"})
_SEPARATORS = str.maketrans("", "", "._ ")


@dataclass(frozen=True, slots=True)
class Problem:
    """Why a nickname cannot be used, as a ``details.fields[].code`` (P-F F.3)."""

    code: str  # TOO_SHORT | TOO_LONG | INVALID


def display_form(raw: str) -> str:
    """What is stored and shown: trimmed, without format characters, NFKC."""
    visible = "".join(c for c in raw.strip() if unicodedata.category(c) != "Cf")
    return unicodedata.normalize("NFKC", visible)


def problem_of(nickname: str, min_chars: int, max_chars: int) -> Problem | None:
    """Format check of a display form; ``None`` when it may be used as far as format goes."""
    if len(nickname) < min_chars:
        return Problem("TOO_SHORT")
    if len(nickname) > max_chars:
        return Problem("TOO_LONG")
    return None if all(_allowed(c) for c in nickname) else Problem("INVALID")


def _allowed(c: str) -> bool:
    if c in "._đĐ" or (c.isascii() and c.isalnum()):
        return True
    decomposed = unicodedata.normalize("NFD", c)
    base, marks = decomposed[0], set(decomposed[1:])
    return base.isascii() and base.isalpha() and bool(marks) and marks <= _VIETNAMESE_MARKS


def _fold(text: str) -> str:
    """Lower case without diacritics; ``đ`` becomes ``d``."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c)).replace("đ", "d")


def normal_form(nickname: str) -> str:
    """Key of ``user_profiles.nickname_normalized``: equal keys clash (HM-PROF-105)."""
    return _fold(unicodedata.normalize("NFKC", nickname)).translate(_SKELETON)


def is_reserved(nickname: str, reserved: Iterable[str]) -> bool:
    """HM-PROF-106: equal to a reserved name, ignoring ``.`` and ``_``."""
    key = normal_form(nickname).translate(_SEPARATORS)
    return any(key == normal_form(name).translate(_SEPARATORS) for name in reserved)


def has_press_word(nickname: str, words: Iterable[str]) -> bool:
    """HM-PROF-106: contains a word that reads as a press agency (``báo``, ``tạp chí``…)."""
    marked = unicodedata.normalize("NFC", nickname.lower()).translate(_SEPARATORS)
    folded = _fold(marked)
    for word in words:
        word_marked = unicodedata.normalize("NFC", word.lower()).translate(_SEPARATORS)
        word_folded = _fold(word_marked)
        if (len(word_folded) >= 4 and word_folded in folded) or word_marked in marked:
            return True
    return False
