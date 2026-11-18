"""TC-SEC-001: the logs of an end-to-end run carry no phone number, OTP code or token (spec 03
§3.10, 10 §10.10).

Patterns catch any Vietnamese mobile number, JWT or bearer token; the codes, tokens and numbers the
run itself used are looked for literally (codes as whole words, so digits inside ids do not count).
A finding names the kind and the first characters only, so the report does not leak either.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

PATTERNS = {
    "phone": re.compile(r"(?<!\d)(?:\+84|84|0)[35789]\d{8}(?!\d)"),
    "jwt": re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}"),
    "bearer": re.compile(r"(?i)\bbearer\s+(?!\[TOKEN\])[\w.~+/=-]{8,}"),
}


def leaks(text: str, secrets: Iterable[str]) -> list[str]:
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
