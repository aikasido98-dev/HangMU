"""Consents and the current legal documents (spec 20 §20.3.1, §20.3.2, HM-LEGAL-008; DEC-060).

The consent log is append-only: every grant or withdrawal is a row with the document version and
hash the user saw. The state of a consent is its latest row. ``terms``, ``community_standards`` and
``privacy_notice`` are granted against the current version of their document (a stale version is
refused with ``PRIV_DOCUMENT_OUTDATED``); a new major version asks again (HM-PRIV-512, LEGAL-03),
a new minor version does not. Under 16 the guardian grants and withdraws instead, in
``guardian_consents`` (22.3, HM-PRIV-518), so any self change answers ``MINR_AGE_RESTRICTED`` (403).
Document texts come only from the database; lawyers write them [XNBN], code never holds them.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.db import Database
from app.core.errors import AppError, CoreError, register_error

DOCUMENT_OUTDATED = register_error("PRIV_DOCUMENT_OUTDATED", HTTPStatus.CONFLICT)
AGE_RESTRICTED = register_error("MINR_AGE_RESTRICTED", HTTPStatus.FORBIDDEN)

CONSENT_TYPES = (
    "terms",
    "community_standards",
    "privacy_notice",
    "analytics",
    "ai_third_party",
    "dm_processing",
)
DOCUMENT_OF = {
    "terms": "terms",
    "community_standards": "community_standards",
    "privacy_notice": "privacy",
}
REQUIRED = ("terms", "community_standards", "privacy_notice")  # to use the service (20.3.1)
GUARDIAN_BANDS = ("under_13", "13_15")

_CURRENT = text(
    "SELECT DISTINCT ON (doc_type) doc_type, version_major, version_minor, content_md,"
    " content_hash, effective_at FROM legal_documents WHERE effective_at <= :now"
    " ORDER BY doc_type, effective_at DESC, version_major DESC, version_minor DESC"
)
_LATEST = text(
    "SELECT DISTINCT ON (consent_type) consent_type, action, document_version, occurred_at"
    " FROM user_consents WHERE user_id = :user"
    " ORDER BY consent_type, occurred_at DESC, id DESC"
)
_BAND = text("SELECT age_band FROM users WHERE id = :user")
_ERASE = text("DELETE FROM user_consents WHERE user_id = ANY(:ids)")
_RECORD = text(
    "INSERT INTO user_consents (id, user_id, consent_type, action, document_version,"
    " document_hash, surface, app_version, locale, occurred_at) VALUES (:id, :user, :type,"
    " :action, :version, :hash, :surface, :app, :locale, :now)"
)


@dataclass(frozen=True, slots=True)
class Document:
    doc_type: str
    version: str
    content_hash: str
    effective_at: datetime
    content_md: str


@dataclass(frozen=True, slots=True)
class ConsentChange:
    consent_type: str
    action: str  # grant | withdraw
    document_version: str | None
    surface: str | None = None
    app_version: str | None = None
    locale: str | None = None


class ConsentService:
    def __init__(self, db: Database, clock: Clock) -> None:
        self._db, self._clock = db, clock

    async def documents(self, session: AsyncSession | None = None) -> dict[str, Document]:
        if session is None:
            async with self._db.transaction() as own:
                return await self.documents(own)
        rows = (await session.execute(_CURRENT, {"now": self._clock.now()})).all()
        return {
            row.doc_type: Document(
                row.doc_type,
                f"{row.version_major}.{row.version_minor}",
                row.content_hash,
                row.effective_at,
                row.content_md,
            )
            for row in rows
        }

    async def latest(self, session: AsyncSession, user_id: UUID) -> dict[str, Any]:
        rows = (await session.execute(_LATEST, {"user": user_id})).all()
        return {row.consent_type: row for row in rows}

    async def change(self, user_id: UUID, change: ConsentChange) -> None:
        if change.consent_type not in CONSENT_TYPES:
            raise AppError(CoreError.NOT_FOUND, "unknown consent type")
        async with self._db.transaction() as session:
            band = (await session.execute(_BAND, {"user": user_id})).scalar_one()
            if band in GUARDIAN_BANDS:
                raise AppError(AGE_RESTRICTED, "a guardian consents for this account")
            # The version and hash on the row are the server's current document, for a grant and
            # for a withdrawal; types without a document record none, whatever the client sent.
            document: Document | None = None
            if change.consent_type in DOCUMENT_OF:
                current = await self.documents(session)
                document = current.get(DOCUMENT_OF[change.consent_type])
                stale = document is None or change.document_version != document.version
                if change.action == "grant" and stale:
                    raise AppError(
                        DOCUMENT_OUTDATED,
                        "consent must name the current document version",
                        details={"current_version": document.version if document else None},
                    )
            await session.execute(
                _RECORD,
                {
                    "id": uuid7(),
                    "user": user_id,
                    "type": change.consent_type,
                    "action": change.action,
                    "version": document.version if document else None,
                    "hash": document.content_hash if document else None,
                    "surface": change.surface,
                    "app": change.app_version,
                    "locale": change.locale,
                    "now": self._clock.now(),
                },
            )

    async def has_required(self, session: AsyncSession, user_id: UUID) -> bool:
        """The consents needed to use the service are granted for the current major versions."""
        latest = await self.latest(session, user_id)
        current = await self.documents(session)
        for consent in REQUIRED:
            row, document = latest.get(consent), current.get(DOCUMENT_OF[consent])
            if row is None or row.action != "grant" or document is None:
                return False
            if _major(row.document_version) != _major(document.version):
                return False
        return True


async def erase_consents(session: AsyncSession, user_ids: Sequence[UUID]) -> int:
    """Drop the consents of accounts purged before activation (10.3 mục 10, ASM-396)."""
    erased = await session.execute(_ERASE, {"ids": list(user_ids)})
    return int(getattr(erased, "rowcount", 0))


def _major(version: str | None) -> str | None:
    return version.split(".", 1)[0] if version else None
