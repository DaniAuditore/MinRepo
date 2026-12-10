"""F03 rules. RF-04..07 (SRS pp. 11-13), CU-04..07 (pp. 32-35), 3.2.26 (p. 21).

A classification request, a resolution, a period version and a content
revision are distinct concepts (D.3, D.8).
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from app.core.actor import Role

Item = Literal["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
Sensitivity = Literal["baja", "media", "alta"]
RequestStatus = Literal["Pendiente", "Devuelta", "Rechazada", "Aprobada"]
DecisionKind = Literal["aprobar", "devolver", "rechazar"]
WorkState = Literal["Editable", "Pendiente de Validación", "Certificada"]

ITEMS: tuple[Item, ...] = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
SENSITIVITIES: tuple[Sensitivity, ...] = ("baja", "media", "alta")
DECISIONS: tuple[DecisionKind, ...] = ("aprobar", "devolver", "rechazar")


@dataclass(frozen=True)
class RequestInput:
    name: str | None = None
    item: str | None = None
    context: str | None = None
    reference: str | None = None
    year: int | None = None
    session_id: UUID | None = None


@dataclass(frozen=True)
class RequestDraft:
    name: str
    item: Item
    context: str
    reference: str
    year: int | None
    session_id: UUID | None


@dataclass(frozen=True)
class ClassificationRequest:
    id: UUID
    author_id: UUID
    name: str
    item: Item
    context: str
    reference: str
    year: int | None
    session_id: UUID | None
    status: RequestStatus
    revision: int


@dataclass(frozen=True)
class RequestRevision:
    revision: int
    name: str
    item: Item
    context: str
    reference: str
    year: int | None
    session_id: UUID | None
    submitted_at: datetime


@dataclass(frozen=True)
class Decision:
    request_revision: int
    decision: RequestStatus
    observation: str | None
    decided_by: UUID
    decided_at: datetime


@dataclass(frozen=True)
class DecisionInput:
    decision: str | None
    expected_revision: int
    observation: str | None = None
    sensitivity: str | None = None
    year: int | None = None
    session_id: UUID | None = None


@dataclass(frozen=True)
class Period:
    year: int
    session_id: UUID


@dataclass(frozen=True)
class ResolutionDraft:
    name: str
    item: Item
    context: str
    reference: str
    sensitivity: Sensitivity


@dataclass(frozen=True)
class DirectInput:
    name: str | None = None
    item: str | None = None
    context: str | None = None
    reference: str | None = None
    sensitivity: str | None = None
    year: int | None = None
    session_id: UUID | None = None


@dataclass(frozen=True)
class VersionSummary:
    id: UUID
    year: int
    session_id: UUID
    work_state: WorkState


@dataclass(frozen=True)
class Resolution:
    id: UUID
    name: str
    item: Item
    context: str
    reference: str
    sensitivity: Sensitivity
    lifecycle: str
    locked: bool
    request_id: UUID | None
    versions: tuple[VersionSummary, ...]


def validate_request(data: RequestInput) -> RequestDraft:
    raise NotImplementedError


def validate_decision(data: DecisionInput) -> DecisionKind:
    raise NotImplementedError


def approval_sensitivity(data: DecisionInput) -> Sensitivity:
    raise NotImplementedError


def can_request_classification(role: Role) -> bool:
    raise NotImplementedError


def can_decide_classification(role: Role) -> bool:
    raise NotImplementedError


def can_create_directly(role: Role) -> bool:
    raise NotImplementedError


def can_add_period(role: Role) -> bool:
    raise NotImplementedError


def visible_sensitivities(role: Role) -> tuple[Sensitivity, ...]:
    raise NotImplementedError


def is_blocked(resolution: Resolution) -> bool:
    raise NotImplementedError
