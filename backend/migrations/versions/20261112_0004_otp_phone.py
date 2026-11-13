"""The number of an OTP challenge, encrypted by the app (ASM-392).

Revision: 0004 (down: 0003)
Spec references: 10 §10.6 (resend and verify carry only challenge_id), §10.7 (otp_challenges,
deleted after 24 hours), §10.10 (no raw number outside users).
Expand or contract step: expand (nullable column; the app always writes it).
PII: otp_challenges.phone_enc (C3, encrypted, 24 hours).
"""

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE otp_challenges ADD COLUMN phone_enc text")


def downgrade() -> None:
    op.execute("ALTER TABLE otp_challenges DROP COLUMN phone_enc")
