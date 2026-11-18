"""SMS sent per hour, kept 8 days, for the SMS pumping alert (spec 10 HM-AUTH-006, TC-AUTH-010;
DEC-063; ASM-403).

Revision: 0011 (down: 0010)
Expand or contract step: expand (new table, new index).
PII: none (counts only). otp_challenges gains an index by installation for the device slowdown.
"""

from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None

UPGRADE = [
    """CREATE TABLE sms_hourly_volume (
         hour_start timestamptz PRIMARY KEY,
         sent integer NOT NULL CHECK (sent >= 0)
       )""",
    "CREATE INDEX ix_otp_challenges_installation ON otp_challenges (installation_id, created_at)",
    "REVOKE ALL ON sms_hourly_volume FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON sms_hourly_volume TO hangmu_app",
]

DOWNGRADE = ["DROP INDEX ix_otp_challenges_installation", "DROP TABLE sms_hourly_volume"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
