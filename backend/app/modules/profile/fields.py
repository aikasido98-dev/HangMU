"""Optional profile fields: bio, the three favourites and the fan-since year (spec 11 HM-PROF-001,
HM-PROF-003, §11.10; DEC-064 item 6).

Text is kept and shown as plain text: without control or bidi characters, then NFC, trimmed. The bio
keeps its line breaks with at most one empty line in a row; a favourite is one line. An empty value
clears the field. Lengths count code points and come from the registry; the fan-since year runs
from ``prof.fan_since.min_year`` to the current year in Vietnam.
"""

from __future__ import annotations

import re
import unicodedata

TEXT_LIMITS = {
    "bio": "prof.bio.max_chars",
    "favorite_player_text": "prof.favorite_text.max_chars",
    "favorite_era_text": "prof.favorite_text.max_chars",
    "favorite_topics_text": "prof.favorite_text.max_chars",
}
MULTILINE = frozenset({"bio"})

# Arabic letter mark, LRM, RLM, embeddings and overrides, isolates (Unicode bidi controls).
_BIDI = frozenset(
    map(chr, (0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)))
)
_BREAKS = frozenset(map(chr, (0x0A, 0x0D, 0x85, 0x2028, 0x2029)))  # line breaks
_SPACES = re.compile(r"[^\S\n]+")
_EMPTY_LINES = re.compile(r"\n{3,}")


def clean(raw: str, *, multiline: bool) -> str | None:
    """What is stored for ``raw``; ``None`` clears the field."""
    kept: list[str] = []
    for c in raw.replace("\r\n", "\n"):
        if c in _BIDI:
            continue
        if c in _BREAKS:
            kept.append("\n" if multiline else " ")
        elif unicodedata.category(c) == "Cc":
            kept.append(" ")
        else:
            kept.append(c)
    # NFC after the removals, so a dropped character never splits a letter from its mark.
    text = unicodedata.normalize("NFC", "".join(kept))
    if multiline:
        lines = (_SPACES.sub(" ", line).strip() for line in text.split("\n"))
        text = _EMPTY_LINES.sub("\n\n", "\n".join(lines))
    else:
        text = _SPACES.sub(" ", text)
    text = text.strip()
    # Only spaces and invisible format characters (zero-width and the like): the field is empty.
    if all(c.isspace() or unicodedata.category(c) == "Cf" for c in text):
        return None
    return text
