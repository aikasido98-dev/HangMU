"""Daily maintenance jobs record their successful run per Vietnam date (DEC-064 item 11).

Revision: 0013 (down: 0012)
Expand or contract step: expand (new table).
PII: none (job name, date, time). Retention: one row per job a day; rows older than a year are
removed by the job that writes them.
"""

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None

UPGRADE = [
    """CREATE TABLE maintenance_runs (
         job text NOT NULL,
         local_date date NOT NULL,
         finished_at timestamptz NOT NULL,
         PRIMARY KEY (job, local_date)
       )""",
    "REVOKE ALL ON maintenance_runs FROM PUBLIC",
    "GRANT SELECT, INSERT, DELETE ON maintenance_runs TO hangmu_app",
]

DOWNGRADE = ["DROP TABLE maintenance_runs"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
