from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal
from uuid import UUID

from app.core.actor import Actor, Role
from app.core.errors import Conflict, Forbidden, ValidationFailed
from app.records.domain import visible_sensitivities

Priority = Literal["baja", "media", "alta"]
TaskState = Literal["En curso", "Pendiente de revisión", "Completada", "Suspendida"]
ReviewDecision = Literal["approve", "return"]
INTERNS = ("ACADE", "Pregrado")
MANAGERS = ("Dirección", "Funcionario")


@dataclass(frozen=True)
class Assignment:
    operation_key: UUID
    title: str
    description: str
    priority: Priority
    assignee_id: UUID
    due_date: date | None = None
    supervisor_id: UUID | None = None
    version_id: UUID | None = None
    resolution_id: UUID | None = None
    session_id: UUID | None = None


@dataclass(frozen=True, kw_only=True)
class Task(Assignment):
    id: UUID
    assigned_by: UUID
    state: TaskState
    created_at: datetime


def compatible(role: Role, sensitivity: str | None) -> bool:
    if role == "Pregrado":
        return sensitivity == "baja"
    return sensitivity is None or sensitivity in visible_sensitivities(role)


def authorize_assignment(
    role: Role, responsible: Role, same_account: bool, sensitivity: str | None
) -> None:
    if role != "Dirección" and not (
        role == "Funcionario" and (same_account or responsible in INTERNS)
    ):
        raise Forbidden("No puede asignar una tarea a esa cuenta")
    if not compatible(responsible, sensitivity):
        raise Forbidden("La sensibilidad no es compatible con el responsable")


def is_participant(actor: Actor, task: Task) -> bool:
    return actor.role == "Dirección" or actor.id in {
        task.assignee_id,
        task.assigned_by,
        task.supervisor_id,
    }


def reviewed_state(
    state: TaskState, decision: ReviewDecision, self_review: bool, note: str | None
) -> TaskState:
    if decision == "approve" and (
        state == "Pendiente de revisión" or (self_review and state == "En curso")
    ):
        return "Completada"
    if decision == "return" and state == "Pendiente de revisión":
        if not note or not note.strip():
            raise ValidationFailed({"note": "Indique el motivo de la devolución"})
        return "En curso"
    raise Conflict("El estado actual no admite esa revisión")
