"""Configuration registry and feature flags (spec 03 §3.7)."""

from .registry import Entry, Env, Registry, RegistryError, parse_value
from .service import (
    ConfigService,
    ConfigSource,
    DbConfigSource,
    MemoryConfigSource,
    require_feature,
)

__all__ = [
    "ConfigService",
    "ConfigSource",
    "DbConfigSource",
    "Entry",
    "Env",
    "MemoryConfigSource",
    "Registry",
    "RegistryError",
    "parse_value",
    "require_feature",
]
