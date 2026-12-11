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


def validate_content(raw: Mapping[str, object]) -> Content:
    """F1: every field optional while Editable; RN-07 vote dependencies."""
    raise NotImplementedError


def validate_tag_name(name: str | None) -> str:
    raise NotImplementedError


def can_manage_tags(role: Role) -> bool:
    """RF-08.4: only Dirección maintains the tag catalog."""
    raise NotImplementedError


def can_read_version(role: Role, sensitivity: Sensitivity, assigned: bool) -> bool:
    """Consultation scope (SRS 2.3); Pregrado only through an assignment."""
    raise NotImplementedError


def edit_denial(
    actor: Actor, version: WorkVersion, active_task: bool
) -> Literal["state", "blocked", "task", "sensitivity"] | None:
    """RF-08.1, CU-08 preconditions and RN-10. None means editing is allowed."""
    raise NotImplementedError


def changed_fields(before: Content, after: Content) -> list[str]:
    raise NotImplementedError
