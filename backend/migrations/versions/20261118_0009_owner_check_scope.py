"""A session waiting for the AUTH-13 answer has its own scope (spec 10 §10.3 mục 8, HM-AUTH-016;
ASM-399).

Revision: 0009 (down: 0008)
Expand or contract step: expand (one more allowed value; downgrade first ends such sessions).
PII: none.
"""

from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None

BEFORE = "'pending', 'user', 'limited.suspended', 'limited.deletion', 'guardian'"
AFTER = BEFORE + ", 'pending.owner_check'"


def _allow(scopes: str) -> None:
    op.execute("ALTER TABLE sessions DROP CONSTRAINT sessions_scope_check")
    op.execute(
        f"ALTER TABLE sessions ADD CONSTRAINT sessions_scope_check CHECK (scope IN ({scopes}))"
    )


def upgrade() -> None:
    _allow(AFTER)


def downgrade() -> None:
    op.execute(
        "UPDATE sessions SET scope = 'pending', revoked_at = coalesce(revoked_at, now()),"
        " revoke_reason = coalesce(revoke_reason, 'logout') WHERE scope = 'pending.owner_check'"
    )
    _allow(BEFORE)
