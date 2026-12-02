"""The store review accounts leave (CR-295 section 2: HM-AUTH-507, AC-AUTH-15 and DEC-046 left
with the native apps; APR-004).

Revision: 0018 (down: 0017)
Expand or contract step: contract. The code that read the table left in the same release, before
any deployment, so no running version reads it.
PII: the table held a link to users and an HMAC of a static code, nothing else.
"""

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None

UPGRADE = ["DROP TABLE review_accounts"]

DOWNGRADE = [
    """CREATE TABLE review_accounts (
         user_id uuid PRIMARY KEY REFERENCES users (id),
         code_hmac text NOT NULL,
         rotated_at timestamptz NOT NULL,
         rotated_by uuid
       )""",
    "REVOKE ALL ON review_accounts FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE ON review_accounts TO hangmu_app",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
