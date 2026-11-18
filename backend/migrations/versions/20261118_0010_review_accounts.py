"""Store review accounts that sign in with a static code (spec 10 HM-AUTH-507, AC-AUTH-15;
02 DEC-046; 19 R5; ASM-402).

Revision: 0010 (down: 0009)
Expand or contract step: expand (new table).
PII: none beyond the link to users; the static code is kept only as an HMAC.
"""

from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None

UPGRADE = [
    """CREATE TABLE review_accounts (
         user_id uuid PRIMARY KEY REFERENCES users (id),
         code_hmac text NOT NULL,
         rotated_at timestamptz NOT NULL,
         rotated_by uuid  -- staff_users arrives with chapter 19 (slice 03)
       )""",
    "REVOKE ALL ON review_accounts FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE ON review_accounts TO hangmu_app",
]

DOWNGRADE = ["DROP TABLE review_accounts"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
