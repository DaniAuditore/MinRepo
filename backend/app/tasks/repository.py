"""PostgreSQL store for F04/F06. Row locks serialize transitions on one task.

Lock order (extends ADR 007): accounts (FOR SHARE, actor then responsible),
then the work object's resolution or session (FOR SHARE), then task rows
(FOR UPDATE). F01 deactivation locks the account FOR UPDATE first and only
then calls ``suspend_open_tasks``, so both paths acquire locks in one order.
"""

from uuid import UUID

from sqlalchemy import Connection, Row, text

from app.core.actor import Actor
from app.core.audit import AuditEntry, write_audit
from app.core.sql_actor import load_active_actor
from app.tasks.domain import (
    AccountRef,
    Assignment,
    ObjectType,
    Progress,
    StatusChange,
    Task,
    TaskDetail,
    TaskDraft,
    TaskStatus,
    WorkObject,
)

_TASK = """
    SELECT t.id, t.title, t.description, t.priority, t.due_date, t.assignee_id,
           a.role AS assignee_role, a.identifier AS assignee_identifier,
           t.object_type,
           COALESCE(t.version_id, t.resolution_id, t.session_id) AS object_id,
           COALESCE(rv.sensitivity, rr.sensitivity) AS sensitivity,
           t.status, t.revision, t.created_by
    FROM task t
    JOIN account a ON a.id = t.assignee_id
    LEFT JOIN resolution_version v ON v.id = t.version_id
    LEFT JOIN resolution rv ON rv.id = v.resolution_id
    LEFT JOIN resolution rr ON rr.id = t.resolution_id
"""

_OBJECTS: dict[ObjectType, str] = {
    "version": (
        "SELECT v.id, r.sensitivity, (r.locked OR r.lifecycle = 'Inactiva') AS blocked "
        "FROM resolution_version v JOIN resolution r ON r.id = v.resolution_id "
        "WHERE v.id = :id FOR SHARE OF r"
    ),
    "resolution": (
        "SELECT r.id, r.sensitivity, (r.locked OR r.lifecycle = 'Inactiva') AS blocked "
        "FROM resolution r WHERE r.id = :id FOR SHARE"
    ),
    "session": (
        "SELECT s.id, NULL AS sensitivity, false AS blocked "
        "FROM cdh_session s WHERE s.id = :id FOR SHARE"
    ),
}

_OPEN = "('En curso', 'Pendiente de revisión')"


def _task(row: Row) -> Task:
    return Task(
        id=row.id,
        title=row.title,
        description=row.description,
        priority=row.priority,
        due_date=row.due_date,
        assignee_id=row.assignee_id,
        assignee_role=row.assignee_role,
        object_type=row.object_type,
        object_id=row.object_id,
        sensitivity=row.sensitivity,
        status=row.status,
        revision=row.revision,
        created_by=row.created_by,
        assignee_identifier=row.assignee_identifier,
    )


def _change(
    connection: Connection,
    task_id: UUID,
    from_status: TaskStatus | None,
    to_status: TaskStatus,
    actor_id: UUID,
    observation: str | None,
) -> None:
    connection.execute(
        text(
            "INSERT INTO task_status_change "
            "(task_id, from_status, to_status, actor_id, observation) "
            "VALUES (:task, :from_status, :to_status, :actor, :observation)"
        ),
        {
            "task": task_id,
            "from_status": from_status,
            "to_status": to_status,
            "actor": actor_id,
            "observation": observation,
        },
    )


class SqlTasksStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def load_active_actor(self, account_id: UUID) -> Actor | None:
        return load_active_actor(self.connection, account_id)

    def load_assignee(self, account_id: UUID) -> Actor | None:
        # FOR SHARE waits for a concurrent deactivation and re-reads ``active``.
        return load_active_actor(self.connection, account_id)

    def active_accounts(self) -> list[AccountRef]:
        rows = self.connection.execute(
            text(
                "SELECT id, identifier, role FROM account WHERE active "
                "ORDER BY identifier"
            )
        )
        return [AccountRef(row.id, row.identifier, row.role) for row in rows]

    def record(self, actor_id: UUID, entry: AuditEntry) -> None:
        write_audit(self.connection, actor_id, entry)

    def work_object(
        self, object_type: ObjectType, object_id: UUID
    ) -> WorkObject | None:
        row = self.connection.execute(
            text(_OBJECTS[object_type]), {"id": object_id}
        ).one_or_none()
        if row is None:
            return None
        return WorkObject(object_type, row.id, row.sensitivity, row.blocked)

    def _one(
        self, where: str, params: dict[str, object], lock: bool = False
    ) -> Task | None:
        sql = f"{_TASK} WHERE {where}" + (" FOR UPDATE OF t" if lock else "")
        row = self.connection.execute(text(sql), params).one_or_none()
        return None if row is None else _task(row)

    def task_by_key(self, key: UUID) -> Task | None:
        return self._one("t.operation_key = :key", {"key": key})

    def insert_task(self, draft: TaskDraft, actor_id: UUID, key: UUID) -> Task | None:
        task_id = self.connection.execute(
            text(
                f"INSERT INTO task (operation_key, title, description, priority, "
                f"due_date, assignee_id, object_type, {draft.object_type}_id, created_by) "
                "VALUES (:key, :title, :description, :priority, :due_date, :assignee, "
                ":object_type, :object_id, :actor) "
                "ON CONFLICT (operation_key) DO NOTHING RETURNING id"
            ),
            {
                "key": key,
                "title": draft.title,
                "description": draft.description,
                "priority": draft.priority,
                "due_date": draft.due_date,
                "assignee": draft.assignee_id,
                "object_type": draft.object_type,
                "object_id": draft.object_id,
                "actor": actor_id,
            },
        ).scalar_one_or_none()
        if task_id is None:
            return None
        self.connection.execute(
            text(
                "INSERT INTO task_assignment (task_id, assignee_id, assigned_by) "
                "VALUES (:task, :assignee, :actor)"
            ),
            {"task": task_id, "assignee": draft.assignee_id, "actor": actor_id},
        )
        _change(self.connection, task_id, None, "En curso", actor_id, None)
        return self.get_task(task_id)

    def lock_task(self, task_id: UUID) -> Task | None:
        return self._one("t.id = :id", {"id": task_id}, lock=True)

    def get_task(self, task_id: UUID) -> Task | None:
        return self._one("t.id = :id", {"id": task_id})

    def task_detail(self, task_id: UUID) -> TaskDetail | None:
        task = self.get_task(task_id)
        if task is None:
            return None
        params = {"id": task_id}
        assignments = self.connection.execute(
            text(
                "SELECT assignee_id, assigned_by, assigned_at FROM task_assignment "
                "WHERE task_id = :id ORDER BY id"
            ),
            params,
        )
        changes = self.connection.execute(
            text(
                "SELECT from_status, to_status, actor_id, observation, changed_at "
                "FROM task_status_change WHERE task_id = :id ORDER BY id"
            ),
            params,
        )
        progress = self.connection.execute(
            text(
                "SELECT note, author_id, created_at FROM task_progress "
                "WHERE task_id = :id ORDER BY id"
            ),
            params,
        )
        return TaskDetail(
            task,
            tuple(Assignment(*row) for row in assignments),
            tuple(StatusChange(*row) for row in changes),
            tuple(Progress(*row) for row in progress),
        )

    def list_tasks(self) -> list[Task]:
        rows = self.connection.execute(text(f"{_TASK} ORDER BY t.created_at, t.id"))
        return [_task(row) for row in rows]

    def _bump(self, task_id: UUID, status: TaskStatus | None = None) -> Task:
        self.connection.execute(
            text(
                "UPDATE task SET revision = revision + 1, updated_at = clock_timestamp(), "
                "status = COALESCE(:status, status) WHERE id = :id"
            ),
            {"id": task_id, "status": status},
        )
        return self.get_task(task_id)  # type: ignore[return-value]

    def add_progress(self, task_id: UUID, note: str, author_id: UUID) -> Task:
        self.connection.execute(
            text(
                "INSERT INTO task_progress (task_id, note, author_id) "
                "VALUES (:task, :note, :author)"
            ),
            {"task": task_id, "note": note, "author": author_id},
        )
        return self._bump(task_id)

    def change_status(
        self,
        task_id: UUID,
        to_status: TaskStatus,
        actor_id: UUID,
        observation: str | None,
    ) -> Task:
        current = self.connection.execute(
            text("SELECT status FROM task WHERE id = :id"), {"id": task_id}
        ).scalar_one()
        _change(self.connection, task_id, current, to_status, actor_id, observation)
        return self._bump(task_id, to_status)


def suspend_open_tasks(
    connection: Connection, account_id: UUID, actor_id: UUID
) -> list[UUID]:
    """RF-02.3 / RN-10 hook for F01 deactivation, inside its transaction.

    Suspends every open task of ``account_id`` (En curso or Pendiente de
    revisión). The responsible, progress and history are preserved (D.8);
    a suspended task is never resumed and enables no further editing.
    """
    rows = connection.execute(
        text(
            f"SELECT id, status FROM task WHERE assignee_id = :account "
            f"AND status IN {_OPEN} ORDER BY id FOR UPDATE"
        ),
        {"account": account_id},
    ).all()
    for row in rows:
        _change(connection, row.id, row.status, "Suspendida", actor_id, None)
        connection.execute(
            text(
                "UPDATE task SET status = 'Suspendida', revision = revision + 1, "
                "updated_at = clock_timestamp() WHERE id = :id"
            ),
            {"id": row.id},
        )
        write_audit(
            connection,
            actor_id,
            AuditEntry(
                "task.suspended",
                "task",
                row.id,
                "Cuenta responsable desactivada",
                {"from_status": row.status, "status": "Suspendida"},
            ),
        )
    return [row.id for row in rows]
