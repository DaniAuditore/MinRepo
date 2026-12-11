from dataclasses import replace
from uuid import UUID

from sqlalchemy import Connection

from app.core.actor import Actor
from app.core.audit import AuditEntry, write_audit
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.identity.store import lock_accounts
from app.tasks import repository
from app.tasks.domain import (
    INTERNS,
    MANAGERS,
    Assignment,
    ReviewDecision,
    Task,
    TaskState,
    authorize_assignment,
    compatible,
    is_participant,
    reviewed_state,
)


def _require_manager(actor: Actor) -> None:
    if actor.role not in MANAGERS:
        raise Forbidden()


def assign(db: Connection, actor: Actor, draft: Assignment) -> tuple[Task, bool]:
    _require_manager(actor)
    if (
        sum(
            value is not None
            for value in (draft.version_id, draft.resolution_id, draft.session_id)
        )
        != 1
    ):
        raise ValidationFailed(
            {"target": "Seleccione exactamente una versión, resolución o sesión"}
        )

    account_ids = {draft.assignee_id}
    if draft.supervisor_id is not None:
        account_ids.add(draft.supervisor_id)
    accounts = lock_accounts(db, account_ids, exclusive=False)
    responsible = accounts.get(draft.assignee_id)
    if not responsible or not responsible.active:
        raise ValidationFailed({"assignee_id": "Seleccione una cuenta activa"})
    target = repository.target(db, draft, locked=True)
    if target is None:
        raise NotFound("El objeto de trabajo no existe")
    authorize_assignment(
        actor.role, responsible.role, actor.id == responsible.id, target.sensitivity
    )
    if target.blocked:
        raise Conflict("La resolución está bloqueada o no está activa")

    if responsible.role in INTERNS and actor.role == "Funcionario":
        if draft.supervisor_id not in (None, actor.id):
            raise Forbidden("El funcionario que asigna el trabajo debe supervisarlo")
        draft = replace(draft, supervisor_id=actor.id)
    elif draft.supervisor_id is not None:
        supervisor = accounts.get(draft.supervisor_id)
        if (
            responsible.role not in INTERNS
            or not supervisor
            or not supervisor.active
            or supervisor.role != "Funcionario"
        ):
            raise ValidationFailed(
                {
                    "supervisor_id": "Seleccione un funcionario activo para supervisar a un practicante"
                }
            )

    elif responsible.role in INTERNS:
        raise ValidationFailed(
            {"supervisor_id": "Designe al funcionario que revisará la tarea"}
        )

    existing = repository.task_by_key(db, draft.operation_key)
    if existing is not None:
        if existing.assigned_by != actor.id or any(
            getattr(existing, field) != value for field, value in vars(draft).items()
        ):
            raise Conflict("La clave de operación ya se usó para otra asignación")
        return existing, True
    task = repository.insert_task(db, draft, actor.id)
    changes = {
        name: str(value) if isinstance(value, UUID) else value
        for name, value in vars(draft).items()
        if name not in {"operation_key", "due_date"} and value is not None
    }
    changes["due_date"] = draft.due_date.isoformat() if draft.due_date else None
    changes["state"] = task.state
    write_audit(
        db, actor.id, AuditEntry("task.assign", "task", task.id, changes=changes)
    )
    return task, False


def assignable_accounts(db: Connection, actor: Actor) -> list[dict]:
    _require_manager(actor)
    return repository.assignable_accounts(db, actor.id, actor.role == "Dirección")


def _visible_target(db: Connection, actor: Actor, task: Task) -> bool:
    target = repository.target(db, task)
    return target is not None and compatible(actor.role, target.sensitivity)


def list_tasks(db: Connection, actor: Actor) -> list[Task]:
    return [
        task
        for task in repository.list_tasks(db, actor.id, actor.role == "Dirección")
        if _visible_target(db, actor, task)
    ]


def visible_task(
    db: Connection, actor: Actor, task_id: UUID, *, lock: bool = False
) -> Task:
    task = repository.get_task(db, task_id, lock=lock)
    if (
        task is None
        or not is_participant(actor, task)
        or not _visible_target(db, actor, task)
    ):
        raise NotFound("La tarea no existe")
    return task


def report_progress(
    db: Connection, actor: Actor, task_id: UUID, note: str, operation_key: UUID
) -> tuple[Task, bool]:
    task = visible_task(db, actor, task_id, lock=True)
    if actor.id != task.assignee_id:
        raise Forbidden("El avance corresponde al responsable de la tarea")
    previous = repository.previous_progress_note(db, task.id, actor.id, operation_key)
    if previous is not None:
        if previous != note:
            raise Conflict("La clave de operación ya se usó para otro avance")
        return task, True
    if task.state != "En curso" or repository.target(db, task).blocked:
        raise Conflict("La tarea no está disponible para registrar avances")
    write_audit(
        db,
        actor.id,
        AuditEntry("task.progress", "task", task.id, note, operation_key=operation_key),
    )
    return task, False


def _transition(
    db: Connection,
    actor: Actor,
    task: Task,
    state: TaskState,
    action: str,
    note: str | None,
) -> Task:
    changed = repository.set_state(db, task.id, state)
    write_audit(
        db,
        actor.id,
        AuditEntry(
            action,
            "task",
            task.id,
            note,
            {"previous_state": task.state, "state": changed.state},
        ),
    )
    return changed


def finish(db: Connection, actor: Actor, task_id: UUID, note: str | None) -> Task:
    task = visible_task(db, actor, task_id, lock=True)
    if actor.id != task.assignee_id or actor.role not in INTERNS:
        raise Forbidden("Solo el practicante responsable informa el término")
    if task.state != "En curso" or repository.target(db, task).blocked:
        raise Conflict("La tarea no está en curso")
    return _transition(db, actor, task, "Pendiente de revisión", "task.finish", note)


def review(
    db: Connection,
    actor: Actor,
    task_id: UUID,
    decision: ReviewDecision,
    note: str | None,
) -> Task:
    task = visible_task(db, actor, task_id, lock=True)
    self_review = actor.id == task.assignee_id and actor.role in MANAGERS
    supervisor = actor.role == "Funcionario" and task.supervisor_id == actor.id
    if not self_review and not supervisor:
        raise Forbidden("No puede revisar esta tarea")
    if repository.target(db, task).blocked:
        raise Conflict("El objeto de trabajo está bloqueado")
    state = reviewed_state(task.state, decision, self_review, note)
    action = "task.close" if state == "Completada" else "task.return"
    return _transition(db, actor, task, state, action, note)
