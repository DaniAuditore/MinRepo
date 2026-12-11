"""Persist the identity of task progress operations with their audit event."""

from alembic import op

revision = "0009_task_progress_key"
down_revision = "0008_immutable_revisions"


def upgrade() -> None:
    op.execute("""
        ALTER TABLE audit_event ADD COLUMN operation_key uuid,
        ADD CONSTRAINT audit_progress_key_check CHECK (
            operation_key IS NULL OR (
                action = 'task.progress' AND object_type = 'task'
                AND actor_id IS NOT NULL AND reason IS NOT NULL
            )
        )
    """)
    op.execute("""
        CREATE UNIQUE INDEX audit_task_progress_key
        ON audit_event (object_id, actor_id, operation_key)
        WHERE action = 'task.progress' AND object_type = 'task'
            AND operation_key IS NOT NULL
    """)


def downgrade() -> None:
    op.execute("DROP INDEX audit_task_progress_key")
    op.execute("ALTER TABLE audit_event DROP COLUMN operation_key")
