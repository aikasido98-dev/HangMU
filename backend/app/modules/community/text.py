"""Text of posts and comments (spec 12 R1, R2, HM-COMM-116; DEC-065 items 3 and 13).

Text is kept as the author wrote it, only made safe: NFC, line breaks as ``\n``, no bidi controls
(they could reorder what others read) and no other control characters except tab and line break,
trimmed at both ends. A link is ``http://`` or ``https://`` followed by non-space characters; the
server only notes that a text has one and never fetches it (DEC-050).
"""

from __future__ import annotations

import re
import unicodedata

_BIDI = frozenset(
    map(chr, (0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)))
)
_KEEP = frozenset(map(chr, (0x09, 0x0A)))  # tab, line break
_LINK = re.compile(r"(?i)\bhttps?://[^\s<>]+")


def normalize(raw: str) -> str:
    """What is stored and shown for ``raw``. NFC comes after the removals, so a dropped character
    never splits a letter from its mark."""
    unified = raw.replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10))
    kept = "".join(
        c for c in unified if c not in _BIDI and (c in _KEEP or unicodedata.category(c) != "Cc")
    )
    return unicodedata.normalize("NFC", kept).strip()


def has_link(body: str) -> bool:
    return _LINK.search(body) is not None
