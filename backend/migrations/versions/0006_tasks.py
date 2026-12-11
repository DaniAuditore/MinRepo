"""Tasks, assignment history, status history and progress (F04/F06). Provisional id.

RF-18/19 (SRS pp. 17-18); dictionary 3.2.26; D.8 Cuenta-Tarea (p. 94):
- exactly one responsible account and exactly one typed work object
  (Versión, Resolución or Sesión), enforced by a CHECK on the typed columns;
- states En curso, Pendiente de revisión, Completada, Suspendida;
- returning a task under review to En curso requires an observation (RN-04
  style reason, RF-19.2); history rows are append-only by convention;
- suspension never removes the responsible (D.8).
"""

from alembic import op

revision = "0006_tasks"
down_revision = "0005_integrate_identity_records"
branch_labels = None
depends_on = None

_NONBLANK = "{0} <> '' AND {0} = btrim({0})"
_STATES = "'En curso', 'Pendiente de revisión', 'Completada', 'Suspendida'"


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE task (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            operation_key uuid NOT NULL UNIQUE,
            title text NOT NULL CHECK ({_NONBLANK.format("title")}),
            description text NOT NULL CHECK ({_NONBLANK.format("description")}),
            priority text NOT NULL CHECK (priority IN ('alta', 'media', 'baja')),
            due_date date,
            assignee_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            object_type text NOT NULL
                CHECK (object_type IN ('version', 'resolution', 'session')),
            version_id uuid REFERENCES resolution_version(id) ON DELETE RESTRICT,
            resolution_id uuid REFERENCES resolution(id) ON DELETE RESTRICT,
            session_id uuid REFERENCES cdh_session(id) ON DELETE RESTRICT,
            status text NOT NULL DEFAULT 'En curso' CHECK (status IN ({_STATES})),
            revision integer NOT NULL DEFAULT 1 CHECK (revision > 0),
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            updated_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT task_single_typed_object CHECK (
                (object_type = 'version' AND version_id IS NOT NULL
                    AND resolution_id IS NULL AND session_id IS NULL)
                OR (object_type = 'resolution' AND resolution_id IS NOT NULL
                    AND version_id IS NULL AND session_id IS NULL)
                OR (object_type = 'session' AND session_id IS NOT NULL
                    AND version_id IS NULL AND resolution_id IS NULL)
            )
        )
    """)
    op.execute("CREATE INDEX task_assignee_status ON task(assignee_id, status)")
    op.execute(
        "CREATE INDEX task_version ON task(version_id) WHERE version_id IS NOT NULL"
    )
    op.execute("""
        CREATE TABLE task_assignment (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            task_id uuid NOT NULL REFERENCES task(id) ON DELETE RESTRICT,
            assignee_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            assigned_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            assigned_at timestamptz NOT NULL DEFAULT current_timestamp
        )
    """)
    op.execute(f"""
        CREATE TABLE task_status_change (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            task_id uuid NOT NULL REFERENCES task(id) ON DELETE RESTRICT,
            from_status text CHECK (from_status IN ({_STATES})),
            to_status text NOT NULL CHECK (to_status IN ({_STATES})),
            actor_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            observation text,
            changed_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT task_return_has_observation CHECK (
                NOT (from_status = 'Pendiente de revisión' AND to_status = 'En curso')
                OR (observation IS NOT NULL AND btrim(observation) <> '')
            )
        )
    """)
    op.execute(f"""
        CREATE TABLE task_progress (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            task_id uuid NOT NULL REFERENCES task(id) ON DELETE RESTRICT,
            note text NOT NULL CHECK ({_NONBLANK.format("note")}),
            author_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp
        )
    """)
    for table in ("task_assignment", "task_status_change", "task_progress"):
        op.execute(f"CREATE INDEX {table}_task ON {table}(task_id, id)")


def downgrade() -> None:
    for table in ("task_progress", "task_status_change", "task_assignment", "task"):
        op.drop_table(table)
