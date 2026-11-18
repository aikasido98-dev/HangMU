"""The closed-beta waitlist (spec 10 HM-AUTH-508, AC-AUTH-14; ASM-398).

Revision: 0008 (down: 0007)
Expand or contract step: expand (new table).
PII: only the keyed hash of the number (as in otp_challenges), never the number itself; the row
goes when the number gets an account, the table goes with the beta (as beta_invites, 10 §10.7).
"""

from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

UPGRADE = [
    """CREATE TABLE beta_waitlist (
         phone_hash text PRIMARY KEY,
         invite_id uuid REFERENCES beta_invites (id),
         created_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_beta_waitlist_created ON beta_waitlist (created_at)",
    "REVOKE ALL ON beta_waitlist FROM PUBLIC",
    "GRANT SELECT, INSERT, DELETE ON beta_waitlist TO hangmu_app",
]

DOWNGRADE = ["DROP TABLE beta_waitlist"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
