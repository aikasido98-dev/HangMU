"""Sessions of the fan web app (CR-295, ADR-013 items 2, 8).

Revision: 0017 (down: 0016)
Expand or contract step: expand (a CHECK widened).
A session may come from `web`, the fan web app and its PWA, as well as from the archived `ios` and
`android` apps. Downgrading needs no `web` session left.
"""

from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None

UPGRADE = [
    "ALTER TABLE sessions DROP CONSTRAINT sessions_platform_check",
    "ALTER TABLE sessions ADD CONSTRAINT sessions_platform_check"
    " CHECK (platform IN ('ios', 'android', 'web'))",
]

DOWNGRADE = [
    "ALTER TABLE sessions DROP CONSTRAINT sessions_platform_check",
    "ALTER TABLE sessions ADD CONSTRAINT sessions_platform_check"
    " CHECK (platform IN ('ios', 'android'))",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
