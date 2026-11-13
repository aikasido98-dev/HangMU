"""The pair a refresh token was rotated into, kept for the grace window (AC-AUTH-12).

Revision: 0005 (down: 0004)
Spec references: 10 §10.3 mục 2 (two refreshes within auth.refresh.grace_seconds get the same
pair), §10.7 (refresh_tokens, deleted 30 days after the session ends).
Expand or contract step: expand (nullable column).
PII: none; refresh_tokens.grace_enc holds tokens encrypted by the app, cleared after the next
rotation.
"""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE refresh_tokens ADD COLUMN grace_enc text")


def downgrade() -> None:
    op.execute("ALTER TABLE refresh_tokens DROP COLUMN grace_enc")
