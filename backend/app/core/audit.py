"""Audit trail (spec 03 §3.6, 19 §19.7, HM-GOV-010).

Rows are written in the same transaction as the audited action, never updated or deleted, and each
carries ``row_hash`` = SHA-256 of its canonical content so hourly seals can be verified. ``changes``
holds a field diff without raw personal data or secrets.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import UUID, uuid7

from opentelemetry import metrics
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .clock import Clock
from .request_context import request_id_var

ActorType = Literal["user", "staff", "system"]
Result = Literal["success", "denied", "failed"]

_ACTION = re.compile(r"^[a-z][a-z_]*(\.[a-z][a-z_]*)+$")
_FAILURES = metrics.get_meter("hangmu.audit").create_counter(
    "hangmu.audit.write_failures", unit="1", description="Audit rows that could not be written"
)
_SENSITIVE = re.compile(r"(?i)(pass(word)?|secret|token|otp|phone|birth|e?mail|address|cookie)")
_INSERT = text(
    "INSERT INTO audit_logs (id, occurred_at, actor_type, actor_id, actor_roles, action,"
    " target_type, target_id, result, reason_code, reason_note, changes, request_id, session_id,"
    " approval_id, row_hash) VALUES (:id, :occurred_at, :actor_type, :actor_id, :actor_roles,"
    " :action, :target_type, :target_id, :result, :reason_code, :reason_note,"
    " CAST(:changes AS jsonb), :request_id, :session_id, :approval_id, :row_hash)"
)


@dataclass(frozen=True, slots=True)
class Actor:
    type: ActorType
    id: UUID | None = None
    roles: tuple[str, ...] = ()


SYSTEM = Actor("system")


@dataclass(frozen=True, slots=True)
class AuditEntry:
    action: str  # "domain.verb", catalogue in the owning chapter (e.g. 19 §19.8)
    actor: Actor
    result: Result = "success"
    target_type: str | None = None
    target_id: str | None = None
    reason_code: str | None = None
    reason_note: str | None = None
    changes: dict[str, Any] | None = None
    session_id: UUID | None = None
    approval_id: UUID | None = None


def _canonical(value: Any) -> Any:
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, datetime):  # UTC, independent of the session time zone
        return value.astimezone(UTC).isoformat(timespec="microseconds")
    if isinstance(value, dict):
        return {str(k): _canonical(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_canonical(v) for v in value]
    return value


def row_hash(row: dict[str, Any]) -> bytes:
    """SHA-256 of every column except ``row_hash`` in canonical JSON."""
    content = {k: _canonical(v) for k, v in sorted(row.items()) if k != "row_hash"}
    return hashlib.sha256(
        json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).digest()


def _check_changes(changes: dict[str, Any] | None, path: str = "") -> None:
    for key, value in (changes or {}).items():
        if _SENSITIVE.search(str(key)):
            raise ValueError(f"audit changes must not carry personal data or secrets: {path}{key}")
        if isinstance(value, dict):
            _check_changes(value, f"{path}{key}.")


class AuditWriter:
    def __init__(self, clock: Clock) -> None:
        self._clock = clock

    async def record(self, session: AsyncSession, entry: AuditEntry) -> UUID:
        """Insert one audit row in the caller's transaction and return its id."""
        try:
            return await self._record(session, entry)
        except Exception as exc:  # counter that must stay 0 (spec 03 §3.11)
            _FAILURES.add(1, {"error.type": type(exc).__name__})
            raise

    async def _record(self, session: AsyncSession, entry: AuditEntry) -> UUID:
        if not _ACTION.match(entry.action):
            raise ValueError(f"audit action must look like 'domain.verb': {entry.action!r}")
        _check_changes(entry.changes)
        request_id = request_id_var.get()
        row: dict[str, Any] = {
            "id": uuid7(),
            "occurred_at": self._clock.now(),
            "actor_type": entry.actor.type,
            "actor_id": entry.actor.id,
            "actor_roles": list(entry.actor.roles) or None,
            "action": entry.action,
            "target_type": entry.target_type,
            "target_id": entry.target_id,
            "result": entry.result,
            "reason_code": entry.reason_code,
            "reason_note": entry.reason_note,
            "changes": entry.changes,
            "request_id": UUID(request_id) if request_id else None,
            "session_id": entry.session_id,
            "approval_id": entry.approval_id,
        }
        params = {
            **row,
            "changes": json.dumps(entry.changes) if entry.changes is not None else None,
            "row_hash": row_hash(row),
        }
        await session.execute(_INSERT, params)
        return UUID(str(row["id"]))
