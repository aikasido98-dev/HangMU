"""TC-SEC-001: the logs of an end-to-end run carry no phone number, OTP code or token (spec 03
§3.10, 10 §10.10).

Patterns catch any Vietnamese mobile number, JWT or bearer token; the codes, tokens and numbers the
run itself used are looked for literally (codes as whole words, so digits inside ids do not count).
A number counts only standing apart from letters and digits, so a digit run inside a random id
(request ids are UUIDs) is not taken for a phone; the text is read URL-decoded, so a number in a
query string (``to=%2B84…``) is still found. A finding names the kind and the first characters
only, so the report does not leak either.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from urllib.parse import unquote

PATTERNS = {
    "phone": re.compile(r"(?<!\w)(?:\+84|84|0)[35789]\d{8}(?!\w)"),
    "jwt": re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}"),
    "bearer": re.compile(r"(?i)\bbearer\s+(?!\[TOKEN\])[\w.~+/=-]{8,}"),
}


def leaks(text: str, secrets: Iterable[str]) -> list[str]:
    text = unquote(text)  # a number in a query string counts too
    found = [
        f"{kind}: {match.group(0)[:4]}..."
        for kind, pattern in PATTERNS.items()
        for match in pattern.finditer(text)
    ]
    for secret in {s for s in secrets if s}:
        word = re.escape(secret)
        if re.search(rf"\b{word}\b" if secret.isdigit() else word, text):
            found.append(f"secret: {secret[:2]}...")
    return found
