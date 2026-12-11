"""Persist task ownership and its single typed target."""

from alembic import op

revision = "0006_tasks"
down_revision = "0005_integrate_identity_records"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE task (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            operation_key uuid NOT NULL UNIQUE,
            title text NOT NULL CHECK (length(btrim(title)) BETWEEN 1 AND 180),
            description text NOT NULL CHECK (length(btrim(description)) BETWEEN 1 AND 4000),
            priority text NOT NULL CHECK (priority IN ('baja', 'media', 'alta')),
            due_date date,
            assignee_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            assigned_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            supervisor_id uuid REFERENCES account(id) ON DELETE RESTRICT,
            version_id uuid REFERENCES resolution_version(id) ON DELETE RESTRICT,
            resolution_id uuid REFERENCES resolution(id) ON DELETE RESTRICT,
            session_id uuid REFERENCES cdh_session(id) ON DELETE RESTRICT,
            state text NOT NULL DEFAULT 'En curso'
                CHECK (state IN ('En curso', 'Pendiente de revisión', 'Completada', 'Suspendida')),
            created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
            CHECK (num_nonnulls(version_id, resolution_id, session_id) = 1),
            CHECK (supervisor_id IS DISTINCT FROM assignee_id)
        )
    """)
    op.execute("CREATE INDEX task_assignee_state ON task(assignee_id, state)")
    op.execute("CREATE INDEX task_supervisor ON task(supervisor_id)")
    op.execute("CREATE INDEX task_version ON task(version_id)")
    op.execute("CREATE INDEX task_resolution ON task(resolution_id)")


def downgrade() -> None:
    op.drop_table("task")
