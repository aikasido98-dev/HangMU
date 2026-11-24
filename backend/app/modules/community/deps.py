"""What the community services share: the database, the config, the clock, the checks before
writing, the pre-moderation hook and the cursor codec."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.clock import Clock
from app.core.config import ConfigService
from app.core.db import Database
from app.core.pagination import CursorCodec
from app.modules.moderation.premod import PremodPolicy

from .gates import Gates


@dataclass(frozen=True, slots=True)
class Deps:
    db: Database
    config: ConfigService
    clock: Clock
    gates: Gates
    premod: PremodPolicy
    cursors: CursorCodec
