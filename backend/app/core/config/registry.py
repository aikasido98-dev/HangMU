"""Parameter and feature-flag registry (spec 03 §3.7, spec 40).

Values come only from ``docs/config/registry.yaml``. The typed layer ``registry.meta.yaml``
(DEC-058 option A, Proposed) says how to read each key the code uses: type, parse mode,
per-environment values, flag kind. Keys without metadata cannot be read, and every metadata entry
is checked against the raw registry value when the registry is loaded.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import yaml

Env = Literal["local", "ci", "staging", "production"]
ENVS: tuple[Env, ...] = ("local", "ci", "staging", "production")
FLAG_KINDS = ("release", "gate", "kill_switch")
PARSE_MODES = ("exact", "leading", "per_env", "manual")
TYPES = ("int", "float", "bool", "str", "list[int]", "list[str]")

_INT = re.compile(r"-?\d+")
_INT_VN = re.compile(r"\d{1,3}(?:\.\d{3})+")  # Vietnamese thousands separator: 780.000
_LEADING = re.compile(r"\s*(true|false|\d{1,3}(?:\.\d{3})+(?![\d,])|\d+(?:[.,]\d+)?)", re.I)


class RegistryError(ValueError):
    """The registry or its metadata is inconsistent; the process must not start."""


def parse_value(text: str, type_: str) -> Any:
    raw = text.strip()
    if type_.startswith("list["):
        inner = type_[5:-1]
        return [parse_value(part, inner) for part in raw.split(",") if part.strip()]
    if type_ == "int":
        if _INT_VN.fullmatch(raw):
            return int(raw.replace(".", ""))
        if _INT.fullmatch(raw):
            return int(raw)
    elif type_ == "float":
        try:
            return float(raw.replace(",", "."))
        except ValueError:
            pass
    elif type_ == "bool":
        if raw.lower() in ("true", "false"):
            return raw.lower() == "true"
    elif type_ == "str":
        return raw
    raise RegistryError(f"cannot read {raw!r} as {type_}")


@dataclass(frozen=True, slots=True)
class Entry:
    key: str
    type: str
    raw: str
    owner_chapter: str
    values: dict[Env, Any]
    flag: str | None = None
    review: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def fail_safe(self) -> Any:
        """Gate and release flags fail closed (AC-OPS-11); other keys keep their last value."""
        return False if self.flag in ("gate", "release") else None


def _base_value(key: str, raw: str, meta: dict[str, Any], given: dict[str, Any]) -> Any:
    """Value shared by all environments, after checking the metadata against the raw text."""
    type_ = str(meta.get("type", "str"))
    mode = str(meta.get("parse", "exact"))
    if mode in ("exact", "leading"):
        if given:
            raise RegistryError(f"{key}: per-environment values need parse=per_env or manual")
        if mode == "exact":
            return parse_value(raw, type_)
        match = _LEADING.match(raw)
        if not match:
            raise RegistryError(f"{key}: value {raw!r} does not start with a {type_}")
        return parse_value(match.group(1), type_)
    if mode == "per_env":
        for env, value in given.items():
            token = str(value).lower() if isinstance(value, bool) else str(value)
            if not re.search(rf"\b{env}\s*:\s*{re.escape(token)}\b", raw, re.I):
                raise RegistryError(f"{key}: registry text does not state {env}: {token}")
        return given.get("default")
    if mode == "manual":
        if not meta.get("source") or not meta.get("review"):
            raise RegistryError(f"{key}: parse=manual needs `source` and `review`")
        return given.get("default")
    raise RegistryError(f"{key}: unknown parse mode {mode!r}")


def _env_values(key: str, raw: str, meta: dict[str, Any]) -> dict[Env, Any]:
    type_ = str(meta.get("type", "str"))
    given: dict[str, Any] = dict(meta.get("values") or {})
    unknown = set(given) - {*ENVS, "default"}
    if unknown:
        raise RegistryError(f"{key}: unknown environments {sorted(unknown)}")
    base = _base_value(key, raw, meta, given)
    staging = given.get("staging", base)
    values: dict[Env, Any] = {
        "production": given.get("production", base),
        "staging": staging,
        "local": given.get("local", staging),  # non-production mirrors staging (ASM-385)
        "ci": given.get("ci", staging),
    }
    for env, value in values.items():
        if value is None:
            raise RegistryError(f"{key}: no value for {env}")
        if type_ == "bool" and not isinstance(value, bool):
            raise RegistryError(f"{key}: {env} value must be a boolean")
    return values


class Registry:
    def __init__(self, entries: dict[str, Entry], env: Env) -> None:
        self._entries = entries
        self.env = env

    @classmethod
    def load(cls, config_dir: Path, env: Env) -> Registry:
        raw_doc = yaml.safe_load((config_dir / "registry.yaml").read_text(encoding="utf-8"))
        meta_doc = yaml.safe_load((config_dir / "registry.meta.yaml").read_text(encoding="utf-8"))
        aliases: dict[str, str] = raw_doc.pop("aliases", {}) or {}
        entries: dict[str, Entry] = {}
        for key, declared in (meta_doc or {}).items():
            if key in aliases:
                raise RegistryError(f"{key} is an alias of {aliases[key]}; use the canonical key")
            if key not in raw_doc:
                raise RegistryError(f"{key} is not in registry.yaml")
            meta: dict[str, Any] = dict(declared or {})
            if str(meta.get("type")) not in TYPES:
                raise RegistryError(f"{key}: type must be one of {TYPES}")
            if meta.get("flag") not in (None, *FLAG_KINDS):
                raise RegistryError(f"{key}: flag must be one of {FLAG_KINDS}")
            if meta.get("flag") and meta["type"] != "bool":
                raise RegistryError(f"{key}: flags are booleans")
            if meta.get("client") not in (None, True) or (meta.get("client") and meta.get("flag")):
                raise RegistryError(f"{key}: client is true or absent, and flags go out as flags")
            raw = str(raw_doc[key].get("value", ""))
            entries[key] = Entry(
                key=key,
                type=str(meta["type"]),
                raw=raw,
                owner_chapter=str(raw_doc[key].get("owner_chapter", "")),
                values=_env_values(key, raw, meta),
                flag=meta.get("flag"),
                review=meta.get("review"),
                meta=meta,
            )
        return cls(entries, env)

    def entry(self, key: str) -> Entry:
        try:
            return self._entries[key]
        except KeyError:
            raise KeyError(f"{key} has no entry in registry.meta.yaml") from None

    def value(self, key: str) -> Any:
        return self.entry(key).values[self.env]

    def entries(self) -> list[Entry]:
        return sorted(self._entries.values(), key=lambda e: e.key)

    def flags(self) -> list[Entry]:
        return [e for e in self.entries() if e.flag]

    def client_values(self) -> list[Entry]:
        """Parameters the apps read instead of hard-coding them (``client: true``, DEC-064)."""
        return [e for e in self.entries() if e.meta.get("client")]
