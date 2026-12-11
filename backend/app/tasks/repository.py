from uuid import UUID

from sqlalchemy import Connection, text

from app.core.audit import AuditEntry, write_audit
from app.tasks.domain import Assignment, Task, TaskState

_FIELDS = """id, operation_key, title, description, priority, due_date,
assignee_id, assigned_by, supervisor_id, version_id, resolution_id, session_id,
state, created_at"""


def insert_task(db: Connection, draft: Assignment, actor: UUID) -> Task:
    row = (
        db.execute(
            text(f"""
        INSERT INTO task (operation_key, title, description, priority, due_date,
            assignee_id, assigned_by, supervisor_id, version_id, resolution_id, session_id)
        VALUES (:operation_key, :title, :description, :priority, :due_date,
            :assignee_id, :actor, :supervisor_id, :version_id, :resolution_id, :session_id)
        RETURNING {_FIELDS}
    """),
            {**vars(draft), "actor": actor},
        )
        .mappings()
        .one()
    )
    return Task(**row)


def task_by_key(db: Connection, operation_key: UUID) -> Task | None:
    row = (
        db.execute(
            text(f"SELECT {_FIELDS} FROM task WHERE operation_key = :operation_key"),
            {"operation_key": operation_key},
        )
        .mappings()
        .one_or_none()
    )
    return Task(**row) if row is not None else None


def get_task(db: Connection, task_id: UUID, *, lock: bool = False) -> Task | None:
    clause = "FOR UPDATE" if lock else ""
    row = (
        db.execute(
            text(f"SELECT {_FIELDS} FROM task WHERE id = :task_id {clause}"),
            {"task_id": task_id},
        )
        .mappings()
        .one_or_none()
    )
    return Task(**row) if row is not None else None


def previous_progress_note(
    db: Connection, task_id: UUID, actor_id: UUID, operation_key: UUID
) -> str | None:
    return db.execute(
        text("""
        SELECT reason FROM audit_event
        WHERE action = 'task.progress' AND object_type = 'task'
            AND object_id = :task_id AND actor_id = :actor_id
            AND operation_key = :operation_key
        """),
        {"task_id": task_id, "actor_id": actor_id, "operation_key": operation_key},
    ).scalar_one_or_none()


def set_state(db: Connection, task_id: UUID, state: TaskState) -> Task:
    row = (
        db.execute(
            text(f"UPDATE task SET state = :state WHERE id = :id RETURNING {_FIELDS}"),
            {"id": task_id, "state": state},
        )
        .mappings()
        .one()
    )
    return Task(**row)


def target(db: Connection, task: Assignment, *, locked: bool = False):
    if task.session_id is not None:
        return db.execute(
            text(
                "SELECT NULL::text AS sensitivity, false AS blocked FROM cdh_session WHERE id = :id"
            ),
            {"id": task.session_id},
        ).one_or_none()
    if task.version_id is not None:
        clause = "FOR SHARE OF r, v" if locked else ""
        source = "resolution r JOIN resolution_version v ON r.id = v.resolution_id WHERE v.id = :id"
        target_id = task.version_id
    else:
        clause = "FOR SHARE OF r" if locked else ""
        source = "resolution r WHERE r.id = :id"
        target_id = task.resolution_id
    return db.execute(
        text(
            f"SELECT r.sensitivity, (r.locked OR r.lifecycle <> 'Activa') AS blocked FROM {source} {clause}"
        ),
        {"id": target_id},
    ).one_or_none()


def list_tasks(db: Connection, actor_id: UUID, director: bool) -> list[Task]:
    rows = db.execute(
        text(f"""
        SELECT {_FIELDS} FROM task
        WHERE :director OR :actor_id IN (assignee_id, assigned_by, supervisor_id)
        ORDER BY created_at DESC, id
    """),
        {"actor_id": actor_id, "director": director},
    ).mappings()
    return [Task(**row) for row in rows]


def task_history(db: Connection, task_id: UUID) -> list[dict]:
    rows = db.execute(
        text("""
        SELECT e.action, e.actor_id, a.identifier AS actor, e.occurred_at, e.reason, e.changes
        FROM audit_event e JOIN account a ON a.id = e.actor_id
        WHERE e.object_type = 'task' AND e.object_id = :task_id ORDER BY e.id
    """),
        {"task_id": task_id},
    ).mappings()
    return [dict(row) for row in rows]


def assignable_accounts(db: Connection, actor_id: UUID, director: bool) -> list[dict]:
    rows = db.execute(
        text("""
        SELECT id, identifier, role FROM account WHERE active
        AND (:director OR id = :actor_id OR role IN ('ACADE', 'Pregrado'))
        ORDER BY identifier
    """),
        {"actor_id": actor_id, "director": director},
    ).mappings()
    return [dict(row) for row in rows]


def suspend_open_tasks(db: Connection, actor_id: UUID, assignee_id: UUID) -> None:
    rows = db.execute(
        text("""
        WITH open_task AS (
            SELECT id, state FROM task
            WHERE assignee_id = :assignee_id AND state IN ('En curso', 'Pendiente de revisión')
            ORDER BY id FOR UPDATE
        )
        UPDATE task SET state = 'Suspendida' FROM open_task
        WHERE task.id = open_task.id RETURNING task.id, open_task.state AS former_state
    """),
        {"assignee_id": assignee_id},
    ).all()
    for row in rows:
        write_audit(
            db,
            actor_id,
            AuditEntry(
                "task.suspend",
                "task",
                row.id,
                "Desactivación de la cuenta responsable",
                {"previous_state": row.former_state, "state": "Suspendida"},
            ),
        )
