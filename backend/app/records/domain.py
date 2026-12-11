"""F03 rules. RF-04..07 (SRS pp. 11-13), CU-04..07 (pp. 32-35), 3.2.26 (p. 21).

A classification request, a resolution, a period version and a content
revision are distinct concepts (D.3, D.8).
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from app.core.actor import Role
from app.core.errors import ValidationFailed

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
    session_label: str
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


def _text(value: str | None) -> str | None:
    return None if value is None or not value.strip() else value.strip()


def validate_request(data: RequestInput) -> RequestDraft:
    """Request minimums (RF-04.1); year and session optional (RF-04.2)."""
    errors: dict[str, str] = {}
    name, context, reference = (
        _text(data.name),
        _text(data.context),
        _text(data.reference),
    )
    if name is None:
        errors["name"] = "Indique el nombre de la resolución"
    if data.item is None:
        errors["item"] = "Seleccione el ítem temático"
    elif data.item not in ITEMS:
        errors["item"] = "El ítem debe estar entre I y X"
    if context is None:
        errors["context"] = "Indique el contexto o resumen"
    if reference is None:
        errors["reference"] = "Indique la referencia"
    if data.year is not None and not 1900 <= data.year <= 2100:
        errors["year"] = "Año fuera del rango admitido"
    if errors:
        raise ValidationFailed(errors)
    return RequestDraft(
        name=name,  # type: ignore[arg-type]
        item=data.item,  # type: ignore[arg-type]
        context=context,  # type: ignore[arg-type]
        reference=reference,  # type: ignore[arg-type]
        year=data.year,
        session_id=data.session_id,
    )


def validate_decision(data: DecisionInput) -> DecisionKind:
    """Return and rejection require an observation (RF-05.2, RN-04)."""
    if data.decision not in DECISIONS:
        raise ValidationFailed({"decision": "Elija aprobar, devolver o rechazar"})
    if data.decision != "aprobar" and _text(data.observation) is None:
        raise ValidationFailed({"observation": "La observación es obligatoria"})
    return data.decision  # type: ignore[return-value]


def approval_sensitivity(data: DecisionInput) -> Sensitivity:
    if data.sensitivity not in SENSITIVITIES:
        raise ValidationFailed(
            {"sensitivity": "Fije la sensibilidad baja, media o alta"}
        )
    return data.sensitivity  # type: ignore[return-value]


def validate_direct(data: DirectInput) -> ResolutionDraft:
    """RF-06.1/06.2: request minimums plus a fixed sensitivity, all reported."""
    errors: dict[str, str] = {}
    draft: RequestDraft | None = None
    try:
        draft = validate_request(
            RequestInput(data.name, data.item, data.context, data.reference, data.year)
        )
    except ValidationFailed as error:
        errors.update(error.fields)
    if data.sensitivity not in SENSITIVITIES:
        errors["sensitivity"] = "Fije la sensibilidad baja, media o alta"
    if errors or draft is None:
        raise ValidationFailed(errors)
    return ResolutionDraft(
        name=draft.name,
        item=draft.item,
        context=draft.context,
        reference=draft.reference,
        sensitivity=data.sensitivity,  # type: ignore[arg-type]
    )


def can_request_classification(role: Role) -> bool:
    return role == "Funcionario"


def can_decide_classification(role: Role) -> bool:
    return role == "Dirección"


def can_create_directly(role: Role) -> bool:
    return role == "Dirección"


def can_add_period(role: Role) -> bool:
    return role in ("Dirección", "Funcionario")


_UNASSIGNED_VISIBILITY: dict[Role, tuple[Sensitivity, ...]] = {
    "Dirección": SENSITIVITIES,
    "Funcionario": SENSITIVITIES,
    "ACADE": ("baja", "media"),
    "Pregrado": (),
}


def visible_sensitivities(role: Role) -> tuple[Sensitivity, ...]:
    """Unassigned consultation scope (SRS 2.3)."""
    return _UNASSIGNED_VISIBILITY.get(role, ())


def is_blocked(resolution: Resolution) -> bool:
    """RN-10: an operational lock or an inactive record blocks new periods."""
    return resolution.locked or resolution.lifecycle == "Inactiva"
