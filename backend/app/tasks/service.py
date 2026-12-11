"""F04 application operations (CU-18). The caller owns the transaction."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.core.actor import Actor, ActorSource, require_actor
from app.core.audit import AuditEntry
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.tasks.domain import (
    PRACTICANTES,
    AccountRef,
    ObjectType,
    Task,
    TaskDetail,
    TaskDraft,
    TaskInput,
    TaskStatus,
    WorkObject,
    can_close_own,
    can_create_tasks,
    can_report_completion,
    can_report_progress,
    can_review,
    can_view_task,
    is_compatible,
    may_assign,
    validate_note,
    validate_review,
    validate_task,
)


class TasksStore(ActorSource, Protocol):
    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...

    def load_assignee(self, account_id: UUID) -> Actor | None:
        """Active account only, locked FOR SHARE against deactivation."""
        ...

    def work_object(
        self, object_type: ObjectType, object_id: UUID
    ) -> WorkObject | None: ...

    def task_by_key(self, key: UUID) -> Task | None: ...

    def insert_task(
        self, draft: TaskDraft, actor_id: UUID, key: UUID
    ) -> Task | None: ...

    def lock_task(self, task_id: UUID) -> Task | None: ...

    def get_task(self, task_id: UUID) -> Task | None: ...

    def task_detail(self, task_id: UUID) -> TaskDetail | None: ...

    def list_tasks(self) -> list[Task]: ...

    def add_progress(self, task_id: UUID, note: str, author_id: UUID) -> Task: ...

    def active_accounts(self) -> list[AccountRef]: ...

    def change_status(
        self,
        task_id: UUID,
        to_status: TaskStatus,
        actor_id: UUID,
        observation: str | None,
    ) -> Task: ...


@dataclass(frozen=True)
class Created:
    task: Task
    replayed: bool


def create_task(
    store: TasksStore, account_id: UUID, key: UUID, data: TaskInput
) -> Created:
    """CU-18 main flow and A1-A3. A retry with the same key returns the task."""
    actor = require_actor(store, account_id)
    if not can_create_tasks(actor.role):
        raise Forbidden("Los practicantes informan avance; no asignan tareas")
    existing = store.task_by_key(key)
    if existing is not None:
        return _replay(existing, actor)
    draft = validate_task(data)
    assignee = store.load_assignee(draft.assignee_id)
    if assignee is None:
        raise ValidationFailed(
            {"assignee_id": "El responsable no existe o está inactivo"}
        )
    if not may_assign(actor, assignee):
        raise Forbidden(
            "Un funcionario solo se autoasigna o asigna a practicantes; "
            "no delega en otros funcionarios"
        )
    obj = store.work_object(draft.object_type, draft.object_id)
    if obj is None or not is_compatible(actor.role, obj):
        raise ValidationFailed({"object_id": "El objeto de trabajo no existe"})
    if not is_compatible(assignee.role, obj):
        raise ValidationFailed(
            {
                "assignee_id": "El responsable no tiene acceso a la sensibilidad del objeto"
            }
        )
    if obj.blocked:
        raise Conflict("El objeto está bloqueado: no admite nuevas tareas")
    task = store.insert_task(draft, actor.id, key)
    if task is None:
        return _replay(store.task_by_key(key), actor)  # type: ignore[arg-type]
    store.record(
        actor.id,
        AuditEntry(
            "task.created",
            "task",
            task.id,
            None,
            {
                "assignee_id": str(task.assignee_id),
                "object_type": task.object_type,
                "object_id": str(task.object_id),
                "priority": task.priority,
                "status": task.status,
            },
        ),
    )
    return Created(task, replayed=False)


def _replay(existing: Task, actor: Actor) -> Created:
    if existing.created_by != actor.id:
        raise Conflict("La clave de operación ya se usó para otra tarea")
    return Created(existing, replayed=True)


def _visible_task(store: TasksStore, actor: Actor, task_id: UUID, lock: bool) -> Task:
    task = store.lock_task(task_id) if lock else store.get_task(task_id)
    if task is None or not can_view_task(actor, task):
        raise NotFound("La tarea no existe")
    return task


def _expect(task: Task, expected_revision: int) -> None:
    if task.revision != expected_revision:
        raise Conflict("La tarea cambió desde que se consultó; actualice y reintente")


def report_progress(
    store: TasksStore,
    account_id: UUID,
    task_id: UUID,
    expected_revision: int,
    note: str | None,
) -> Task:
    """CU-18 step 5 / RF-18.4 (CP-18-01 step 4)."""
    actor = require_actor(store, account_id)
    task = _visible_task(store, actor, task_id, lock=True)
    if not can_report_progress(actor, task):
        raise Forbidden("Solo el responsable informa avance de una tarea En curso")
    text = validate_note(note)
    _expect(task, expected_revision)
    updated = store.add_progress(task.id, text, actor.id)
    store.record(
        actor.id,
        AuditEntry("task.progress_reported", "task", task.id, None, {"note": text}),
    )
    return updated


def assignable_accounts(store: TasksStore, account_id: UUID) -> list[AccountRef]:
    """RF-18.1: active accounts the actor may assign (CU-18 step 1 input)."""
    actor = require_actor(store, account_id)
    if not can_create_tasks(actor.role):
        raise Forbidden("Los practicantes informan avance; no asignan tareas")
    return [
        ref
        for ref in store.active_accounts()
        if may_assign(actor, Actor(ref.id, ref.role))
    ]


def list_tasks(store: TasksStore, account_id: UUID) -> list[Task]:
    actor = require_actor(store, account_id)
    return [task for task in store.list_tasks() if can_view_task(actor, task)]


def task_detail(store: TasksStore, account_id: UUID, task_id: UUID) -> TaskDetail:
    actor = require_actor(store, account_id)
    _visible_task(store, actor, task_id, lock=False)
    return store.task_detail(task_id)  # type: ignore[return-value]


# CU-19 (F06): review and closure. Closing a task never certifies content (RN-11).


def _transition(
    store: TasksStore,
    actor: Actor,
    task: Task,
    to_status: TaskStatus,
    action: str,
    reason: str | None,
) -> Task:
    updated = store.change_status(task.id, to_status, actor.id, reason)
    store.record(
        actor.id,
        AuditEntry(
            action,
            "task",
            task.id,
            reason,
            {"from_status": task.status, "status": to_status},
        ),
    )
    return updated


def _require_state(task: Task, status: TaskStatus) -> None:
    if task.status != status:
        raise Conflict(f"La tarea está {task.status}; la operación exige {status}")


def report_completion(
    store: TasksStore, account_id: UUID, task_id: UUID, expected_revision: int
) -> Task:
    """CU-19 steps 1-2 / CP-19-01: En curso -> Pendiente de revisión."""
    actor = require_actor(store, account_id)
    task = _visible_task(store, actor, task_id, lock=True)
    if not can_report_completion(actor, task):
        if actor.id == task.assignee_id and actor.role in PRACTICANTES:
            _require_state(task, "En curso")
        raise Forbidden(
            "Solo el practicante responsable reporta término; "
            "funcionarios y Dirección cierran sus propias tareas"
        )
    _expect(task, expected_revision)
    return _transition(
        store, actor, task, "Pendiente de revisión", "task.completion_reported", None
    )


def review_task(
    store: TasksStore,
    account_id: UUID,
    task_id: UUID,
    expected_revision: int,
    decision: str | None,
    observation: str | None,
) -> Task:
    """CU-19 steps 3-4, A2, A3 / CP-19-01, 03, 04.

    Approval completes the task with the funcionario as reviewer; return sends
    it back to En curso with a mandatory reason. Neither certifies content.
    """
    actor = require_actor(store, account_id)
    task = _visible_task(store, actor, task_id, lock=True)
    if not can_review(actor, task):
        raise Forbidden("Solo un funcionario revisa el trabajo de practicantes")
    _require_state(task, "Pendiente de revisión")
    kind, reason = validate_review(decision, observation)
    _expect(task, expected_revision)
    if kind == "aprobar":
        return _transition(store, actor, task, "Completada", "task.closed", None)
    return _transition(store, actor, task, "En curso", "task.returned", reason)


def close_own_task(
    store: TasksStore, account_id: UUID, task_id: UUID, expected_revision: int
) -> Task:
    """CU-19 A1, A4 / CP-19-02, 05: own review and closure, no peer required."""
    actor = require_actor(store, account_id)
    task = _visible_task(store, actor, task_id, lock=True)
    if not can_close_own(actor, task):
        raise Forbidden(
            "Un practicante reporta término y espera la revisión del funcionario; "
            "solo el responsable funcionario o Dirección cierra su propia tarea"
        )
    _require_state(task, "En curso")
    _expect(task, expected_revision)
    return _transition(store, actor, task, "Completada", "task.closed", None)
