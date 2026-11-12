"""Index of dead outbox events, counted every 15 seconds for the "DLQ > 0" alert.

Revision: 0002 (down: 0001)
Spec references: 03 §3.5 (outbox), §3.11 (alerts: DLQ > 0, queue lag).
Expand or contract step: expand (new index, built CONCURRENTLY so writes never wait on it).
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_outbox_dead"
            " ON outbox_events (id) WHERE status = 'dead'"
        )


def downgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS ix_outbox_dead")
