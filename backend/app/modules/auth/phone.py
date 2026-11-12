"""Vietnamese mobile numbers (spec 10 HM-AUTH-002, TC-AUTH-001, ASM-201; DEC-001: +84 only).

Accepts what people type, e.g. ``0912 345 678``, ``0912.345.678``, ``+84 912 345 678``,
``84912345678``, ``(+84) 912-345-678`` or ``+84 0912 345 678``, and returns E.164 (``+84`` and nine
digits) when the two digits after +84 are a mobile prefix of ``auth.phone.vn_mobile_prefixes``.
Foreign numbers, landlines and numbers that are too short or too long give ``None``.
"""

from __future__ import annotations

import re
from collections.abc import Collection

_SEPARATORS = re.compile(r"[\s.\-()]")
_NATIONAL = re.compile(r"[0-9]{9}")  # ASCII digits only


def normalize_vn_mobile(raw: str, prefixes: Collection[str]) -> str | None:
    digits = _SEPARATORS.sub("", raw.strip())
    if digits.startswith("+84"):
        national = digits[3:]
    elif digits.startswith("84") and len(digits) == 11:
        national = digits[2:]
    elif digits.startswith("0") and len(digits) == 10:
        national = digits[1:]
    else:
        return None
    if national.startswith("0") and len(national) == 10:  # "+84 0912 …": the trunk 0 is extra
        national = national[1:]
    if not _NATIONAL.fullmatch(national) or national[:2] not in prefixes:
        return None
    return f"+84{national}"
