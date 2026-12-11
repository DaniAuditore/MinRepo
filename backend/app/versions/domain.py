"""F05 domain: editing the period record (ficha) of an assigned version (CU-08).

SRS sources: RF-08 (p. 13), CU-08 (p. 36), data dictionary 3.2.26-3.2.28
(pp. 21-22), RN-07/RN-10 (p. 20), D.8 (pp. 93-94), fixtures F-V (p. 53).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from app.core.actor import Actor, Role
from app.core.errors import ValidationFailed
from app.records.domain import visible_sensitivities
from app.tasks.domain import assignable_sensitivities

Sensitivity = Literal["baja", "media", "alta"]
WorkState = Literal["Editable", "Pendiente de Validación", "Certificada"]

PERIOD_STATES = ("activa", "inactiva", "fusionada")
ADOPTIONS = ("Votación", "Consenso")
VOTES = ("A favor", "En contra", "Abstención", "No aplica")

TEXT_FIELDS = (
    "resumen",
    "periodicidad",
    "composicion_core_group",
    "nomenclatura_adoptada",
    "borrador",
    "dialogo",
    "voto_motivo",
)
FLAG_FIELDS = ("chile_core_group", "copatrocinio")
CHOICE_FIELDS: dict[str, tuple[str, ...]] = {
    "estado": PERIOD_STATES,
    "adopcion": ADOPTIONS,
    "voto": VOTES,
}
FIELDS = (*TEXT_FIELDS, *FLAG_FIELDS, *CHOICE_FIELDS)
TEXT_MAX = 10_000
TAG_MAX = 80

Content = dict[str, str | bool | None]


@dataclass(frozen=True)
class WorkVersion:
    id: UUID
    resolution_id: UUID
    resolution_name: str
    item: str
    sensitivity: Sensitivity
    blocked: bool
    year: int
    session_label: str
    work_state: WorkState


@dataclass(frozen=True)
class Tag:
    id: UUID
    name: str


@dataclass(frozen=True)
class Revision:
    number: int
    content: Content
    tags: tuple[Tag, ...]
    author_id: UUID
    author_identifier: str
    created_at: datetime


@dataclass(frozen=True)
class RevisionDraft:
    version_id: UUID
    number: int
    content: Content
    tag_ids: tuple[UUID, ...]
    operation_key: UUID


@dataclass(frozen=True)
class SaveInput:
    operation_key: UUID
    expected_revision: int
    content: Mapping[str, object]
    tag_ids: tuple[UUID, ...]


@dataclass(frozen=True)
class VersionDetail:
    version: WorkVersion
    current: Revision
    history: tuple[Revision, ...]
    editable_by_me: bool


def _choice(value: object, options: tuple[str, ...]) -> str | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str) or value not in options:
        raise ValueError(f"Valor no permitido; opciones: {', '.join(options)}")
    return value


def _flag(value: object) -> bool | None:
    if value is None or isinstance(value, bool):
        return value
    raise ValueError("Debe ser Sí, No o quedar sin indicar")


def _text(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("Debe ser texto")
    value = value.strip()
    if len(value) > TEXT_MAX:
        raise ValueError(f"Máximo {TEXT_MAX} caracteres")
    return value or None


def validate_content(raw: Mapping[str, object]) -> Content:
    """F1: every field optional while Editable; RN-07 vote dependencies."""
    errors: dict[str, str] = {
        key: "Campo desconocido en la ficha" for key in raw if key not in FIELDS
    }
    content: Content = {}
    for key in FIELDS:
        value = raw.get(key)
        try:
            if key in CHOICE_FIELDS:
                content[key] = _choice(value, CHOICE_FIELDS[key])
            elif key in FLAG_FIELDS:
                content[key] = _flag(value)
            else:
                content[key] = _text(value)
        except (TypeError, ValueError) as error:
            errors[key] = str(error)
    if content.get("adopcion") != "Votación":
        # RN-07: the vote applies only to Votación; Consenso withdraws it.
        content["voto"] = None
        content["voto_motivo"] = None
    elif content.get("voto") == "No aplica":
        if not content.get("voto_motivo") and "voto_motivo" not in errors:
            errors["voto_motivo"] = "No aplica exige el motivo de la no participación"
    elif content.get("voto_motivo"):
        errors["voto_motivo"] = "El motivo solo corresponde al voto No aplica"
    if errors:
        raise ValidationFailed(errors)
    return content


def validate_tag_name(name: str | None) -> str:
    value = (name or "").strip()
    if not value:
        raise ValidationFailed({"name": "El nombre de la etiqueta es obligatorio"})
    if len(value) > TAG_MAX:
        raise ValidationFailed({"name": f"Máximo {TAG_MAX} caracteres"})
    return value


def can_manage_tags(role: Role) -> bool:
    """RF-08.4: only Dirección maintains the tag catalog."""
    return role == "Dirección"


def can_read_version(role: Role, sensitivity: Sensitivity, assigned: bool) -> bool:
    """Consultation scope (SRS 2.3); Pregrado only through an assignment."""
    if sensitivity in visible_sensitivities(role):
        return True
    return assigned and sensitivity in assignable_sensitivities(role)


def edit_denial(
    actor: Actor, version: WorkVersion, active_task: bool
) -> Literal["state", "blocked", "task", "sensitivity"] | None:
    """RF-08.1, CU-08 preconditions and RN-10. None means editing is allowed."""
    if version.sensitivity not in assignable_sensitivities(actor.role):
        return "sensitivity"
    if version.work_state != "Editable":
        return "state"
    if version.blocked:
        return "blocked"
    if not active_task:
        return "task"
    return None


def changed_fields(before: Content, after: Content) -> list[str]:
    return [key for key in FIELDS if before.get(key) != after.get(key)]
