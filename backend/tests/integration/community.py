"""Members who may write, and posts sent through the API (slice 04 tests; spec 12; DEC-065). Texts
and nicknames are fictional."""

from __future__ import annotations

from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4, uuid7

from .people import T0

CONSENTS = ("terms", "community_standards", "privacy_notice")
DOCUMENTS = ("terms", "community_standards", "privacy")
TEXT = "Hàng thủ chơi chắc chắn, tiền vệ cần pressing sớm hơn."


async def publish_terms(w: SimpleNamespace) -> None:
    for doc in DOCUMENTS:
        await w.sql(
            "INSERT INTO legal_documents (id, doc_type, version_major, version_minor, content_md,"
            " content_hash, effective_at, created_at) VALUES (:i, :t, 1, 0, :c, :h, :at, :at)",
            i=uuid7(),
            t=doc,
            c=f"# {doc} (văn bản giả lập)",
            h=f"hash-{doc}",
            at=T0 - timedelta(days=30),
        )


async def writer(w: SimpleNamespace, band: str = "18_plus", **options: Any) -> UUID:
    """A member who accepted the current terms (HM-COMM-123)."""
    user: UUID = await w.member(band, **options)
    for consent in CONSENTS:
        await w.sql(
            "INSERT INTO user_consents (id, user_id, consent_type, action, document_version,"
            " occurred_at) VALUES (:i, :u, :c, 'grant', '1.0', :t)",
            i=uuid7(),
            u=user,
            c=consent,
            t=T0,
        )
    return user


def fresh_key() -> dict[str, str]:
    return {"Idempotency-Key": str(uuid4())}


async def send_post(w: SimpleNamespace, author: UUID, body: str = TEXT, **extra: Any) -> Any:
    headers = await w.bearer(author) | fresh_key()
    return await w.client.post("/posts", json={"body": body, **extra}, headers=headers)


async def events(w: SimpleNamespace, kind: str) -> list[Any]:
    rows = await w.sql(
        "SELECT payload, dedupe_key FROM outbox_events WHERE event_type = :k ORDER BY id", k=kind
    )
    return list(rows.all())
