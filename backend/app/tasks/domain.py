"""Task rules. RF-18 (SRS p. 17), CU-18 (p. 46), CP-18-01..04 (pp. 73-74).

Roles and assignment (SRS 2.3, p. 8): Dirección assigns to the whole team;
a Funcionario assigns to himself or to practicantes (ACADE, Pregrado);
practicantes report progress but never assign. A task has exactly one
responsible account and exactly one typed work object (Versión, Resolución or
Sesión, D.8 p. 94). The object is not the permission granted (D.3 p. 89).
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal
from uuid import UUID

from app.core.actor import Actor, Role
from app.core.errors import ValidationFailed
from app.records.domain import Sensitivity

Priority = Literal["alta", "media", "baja"]
TaskStatus = Literal["En curso", "Pendiente de revisión", "Completada", "Suspendida"]
ObjectType = Literal["version", "resolution", "session"]

PRIORITIES: tuple[Priority, ...] = ("alta", "media", "baja")
OBJECT_TYPES: tuple[ObjectType, ...] = ("version", "resolution", "session")
OPEN_STATUSES: tuple[TaskStatus, ...] = ("En curso", "Pendiente de revisión")
PRACTICANTES: tuple[Role, ...] = ("ACADE", "Pregrado")


@dataclass(frozen=True)
class TaskInput:
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    assignee_id: UUID | None = None
    object_type: str | None = None
    object_id: UUID | None = None
    due_date: date | None = None


@dataclass(frozen=True)
class TaskDraft:
    title: str
    description: str
    priority: Priority
    assignee_id: UUID
    object_type: ObjectType
    object_id: UUID
    due_date: date | None


@dataclass(frozen=True)
class WorkObject:
    """A typed work object with the *current* sensitivity of its resolution.

    Sessions carry no sensitivity (``None``). ``blocked`` reflects RN-10.
    """

    type: ObjectType
    id: UUID
    sensitivity: Sensitivity | None
    blocked: bool


@dataclass(frozen=True)
class Task:
    id: UUID
    title: str
    description: str
    priority: Priority
    due_date: date | None
    assignee_id: UUID
    assignee_role: Role
    object_type: ObjectType
    object_id: UUID
    sensitivity: Sensitivity | None
    status: TaskStatus
    revision: int
    created_by: UUID
    assignee_identifier: str = ""


@dataclass(frozen=True)
class AccountRef:
    """An active account offered as a possible responsible (no credentials)."""

    id: UUID
    identifier: str
    role: Role


@dataclass(frozen=True)
class Assignment:
    assignee_id: UUID
    assigned_by: UUID
    assigned_at: datetime


@dataclass(frozen=True)
class StatusChange:
    from_status: TaskStatus | None
    to_status: TaskStatus
    actor_id: UUID
    observation: str | None
    changed_at: datetime


@dataclass(frozen=True)
class Progress:
    note: str
    author_id: UUID
    created_at: datetime


@dataclass(frozen=True)
class TaskDetail:
    task: Task
    assignments: tuple[Assignment, ...]
    status_changes: tuple[StatusChange, ...]
    progress: tuple[Progress, ...]


def _text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def validate_task(data: TaskInput) -> TaskDraft:
    """RF-18.2: title, description, priority, one assignee and one object.

    Every missing or invalid field is reported together (CU-18 F1).
    """
    errors: dict[str, str] = {}
    title = _text(data.title)
    description = _text(data.description)
    if title is None:
        errors["title"] = "El título es obligatorio"
    if description is None:
        errors["description"] = "La descripción es obligatoria"
    if data.priority not in PRIORITIES:
        errors["priority"] = "Indique la prioridad alta, media o baja"
    if data.assignee_id is None:
        errors["assignee_id"] = "Indique un responsable"
    if data.object_type not in OBJECT_TYPES:
        errors["object_type"] = (
            "Indique el tipo de objeto: versión, resolución o sesión"
        )
    if data.object_id is None:
        errors["object_id"] = "Indique el objeto de trabajo"
    if errors:
        raise ValidationFailed(errors)
    return TaskDraft(
        title=title,  # type: ignore[arg-type]
        description=description,  # type: ignore[arg-type]
        priority=data.priority,  # type: ignore[arg-type]
        assignee_id=data.assignee_id,  # type: ignore[arg-type]
        object_type=data.object_type,  # type: ignore[arg-type]
        object_id=data.object_id,  # type: ignore[arg-type]
        due_date=data.due_date,
    )


def validate_note(note: str | None) -> str:
    text = _text(note)
    if text is None:
        raise ValidationFailed({"note": "Describa el avance"})
    return text


def can_create_tasks(role: Role) -> bool:
    return role in ("Dirección", "Funcionario")


def may_assign(actor: Actor, assignee: Actor) -> bool:
    """RF-18.1, CP-18-02/03/04."""
    if actor.role == "Dirección":
        return True
    if actor.role == "Funcionario":
        return assignee.id == actor.id or assignee.role in PRACTICANTES
    return False


def assignable_sensitivities(role: Role) -> tuple[Sensitivity, ...]:
    """Sensitivities a responsible account may work on (SRS 2.3).

    Pregrado consults low sensitivity *with assignment*: the task is that
    assignment, so a low object is compatible; medium or high never is.
    """
    if role in ("Dirección", "Funcionario"):
        return ("baja", "media", "alta")
    if role == "ACADE":
        return ("baja", "media")
    return ("baja",)


def is_compatible(role: Role, obj: WorkObject) -> bool:
    return obj.sensitivity is None or obj.sensitivity in assignable_sensitivities(role)


def _sees_object(role: Role, task: Task) -> bool:
    return task.sensitivity is None or task.sensitivity in assignable_sensitivities(
        role
    )


def can_view_task(actor: Actor, task: Task) -> bool:
    """RF-18.3: progress and history only of authorized tasks.

    Dirección sees every task; the responsible and the assigner see theirs;
    funcionarios also see practicante tasks they supervise (RN-11). The
    current sensitivity of the object always applies.
    """
    if not _sees_object(actor.role, task):
        return False
    if actor.role == "Dirección" or actor.id in (task.assignee_id, task.created_by):
        return True
    return actor.role == "Funcionario" and task.assignee_role in PRACTICANTES


def can_report_progress(actor: Actor, task: Task) -> bool:
    return actor.id == task.assignee_id and task.status == "En curso"


# CU-19 (F06). RF-19 (SRS pp. 17-18), CU-19 (p. 47), CP-19-01..05 (pp. 74-75), RN-11.

ReviewDecision = Literal["aprobar", "devolver"]
REVIEW_DECISIONS: tuple[ReviewDecision, ...] = ("aprobar", "devolver")


def can_report_completion(actor: Actor, task: Task) -> bool:
    """RF-19.1: the practicante responsible reports the end of an En curso task."""
    return (
        actor.role in PRACTICANTES
        and actor.id == task.assignee_id
        and task.status == "En curso"
    )


def can_review(actor: Actor, task: Task) -> bool:
    """RF-19.2: a funcionario reviews a practicante's task.

    CU-19 actors are Funcionario, and Dirección only on its own tasks, so
    Dirección does not review practicante work; a practicante never reviews.
    """
    return (
        actor.role == "Funcionario"
        and task.assignee_role in PRACTICANTES
        and actor.id != task.assignee_id
    )


def can_close_own(actor: Actor, task: Task) -> bool:
    """RF-19.3: funcionarios and Dirección review and close their own tasks."""
    return actor.role in ("Dirección", "Funcionario") and actor.id == task.assignee_id


def validate_review(
    decision: str | None, observation: str | None
) -> tuple[ReviewDecision, str | None]:
    """RF-19.2 / CP-19-03: returning a task requires an observation."""
    if decision not in REVIEW_DECISIONS:
        raise ValidationFailed({"decision": "Indique aprobar o devolver"})
    reason = _text(observation)
    if decision == "devolver" and reason is None:
        raise ValidationFailed(
            {"observation": "La observación es obligatoria para devolver"}
        )
    return decision, reason  # type: ignore[return-value]
