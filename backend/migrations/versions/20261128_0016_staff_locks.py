"""The locks of S7, note (b) of the CO's reveal, and one break-glass account (spec 19 S7, S14,
19.3.2 note (b), D9; DEC-067 v2 items 4, 13).

Revision: 0016 (down: 0015)
Expand or contract step: expand (new table, new index, one seed row corrected).
`staff_login_locks` keeps each lock of S7 with its start and end, per key and address: a lock lasts
`adm.login.lock_minutes` whatever happens to the failures that caused it, and the locks of a day can
be counted for the on-call alert. The CO's `user.pii.reveal` condition gains the alternative note
(b) and D9 give for minors and guardians: a `case_id` of an S0 or S1 case. The seed of 0015 left it
out; this corrects it to the spec (HM-ADM-201: the table changes only through a migration).
PII (20 §20.3.4): the address of a lock is staff personal data, kept like `staff_login_failures`.
"""

import json

import sqlalchemy as sa
from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None

REVEAL_BEFORE = {"fields": "all", "needs_one_of": ["legal_request_id", "dsr_request_id"]}
REVEAL = {
    **REVEAL_BEFORE,
    "minors_and_guardians": {
        "needs_one_of": ["legal_request_id", "dsr_request_id", "case_id"],
        "case_severity": ["S0", "S1"],
    },
}


def _set_reveal(condition: dict[str, object]) -> sa.TextClause:
    return sa.text(
        "UPDATE role_permissions SET condition = CAST(:condition AS jsonb)"
        " WHERE role_code = 'compliance_officer' AND permission = 'user.pii.reveal'"
    ).bindparams(condition=json.dumps(condition))


UPGRADE = [
    """CREATE TABLE staff_login_locks (
         id uuid PRIMARY KEY,
         credential_id bytea,
         ip inet NOT NULL,
         locked_at timestamptz NOT NULL,
         locked_until timestamptz NOT NULL,
         CHECK (locked_until > locked_at)
       )""",
    "CREATE INDEX ix_staff_login_locks ON staff_login_locks (ip, credential_id, locked_until)",
    "CREATE INDEX ix_staff_login_locks_day ON staff_login_locks (credential_id, locked_at)",
    "REVOKE ALL ON staff_login_locks FROM PUBLIC",
    "GRANT SELECT, INSERT, DELETE ON staff_login_locks TO hangmu_app",
    _set_reveal(REVEAL),
    # S14 has one break-glass account; two bootstraps racing must not make a second.
    "CREATE UNIQUE INDEX ux_staff_users_break_glass ON staff_users ((true)) WHERE is_break_glass",
]

DOWNGRADE = [
    "DROP INDEX ux_staff_users_break_glass",
    _set_reveal(REVEAL_BEFORE),
    "DROP TABLE staff_login_locks",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
