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


def validate_task(data: TaskInput) -> TaskDraft:
    """RF-18.2: title, description, priority, one assignee and one object."""
    raise NotImplementedError


def validate_note(note: str | None) -> str:
    raise NotImplementedError


def can_create_tasks(role: Role) -> bool:
    raise NotImplementedError


def may_assign(actor: Actor, assignee: Actor) -> bool:
    """RF-18.1, CP-18-02/03/04."""
    raise NotImplementedError


def assignable_sensitivities(role: Role) -> tuple[Sensitivity, ...]:
    """Sensitivities a responsible account may work on (SRS 2.3)."""
    raise NotImplementedError


def is_compatible(role: Role, obj: WorkObject) -> bool:
    raise NotImplementedError


def can_view_task(actor: Actor, task: Task) -> bool:
    """RF-18.3: progress and history only of authorized tasks."""
    raise NotImplementedError


def can_report_progress(actor: Actor, task: Task) -> bool:
    raise NotImplementedError
