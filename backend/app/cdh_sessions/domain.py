"""CU-16 rules: RF-16.1/16.2 (SRS p. 16), dictionary 3.2.26 (p. 21)."""

from dataclasses import dataclass
from datetime import date
from typing import Literal
from uuid import UUID

from app.core.actor import Role
from app.core.errors import ValidationFailed

SessionKind = Literal["Ordinaria", "Extraordinaria"]
DateStatus = Literal["Confirmadas", "Tentativas", "Por confirmar"]

SESSION_KINDS: tuple[SessionKind, ...] = ("Ordinaria", "Extraordinaria")
DATE_STATUSES: tuple[DateStatus, ...] = ("Confirmadas", "Tentativas", "Por confirmar")
MIN_YEAR, MAX_YEAR = 1900, 2100


@dataclass(frozen=True)
class SessionInput:
    """Raw form values; every field may be missing so errors can be listed."""

    kind: str | None = None
    number: int | None = None
    year: int | None = None
    topic: str | None = None
    date_status: str | None = None
    starts_on: date | None = None
    ends_on: date | None = None


@dataclass(frozen=True)
class SessionDraft:
    kind: SessionKind
    number: int
    year: int
    topic: str | None
    date_status: DateStatus
    starts_on: date | None
    ends_on: date | None


@dataclass(frozen=True)
class CdhSession:
    id: UUID
    kind: SessionKind
    number: int
    year: int
    topic: str | None
    date_status: DateStatus
    starts_on: date | None
    ends_on: date | None
    revision: int


def _blank(value: str | None) -> bool:
    return value is None or not value.strip()


def validate_session(data: SessionInput) -> SessionDraft:
    errors: dict[str, str] = {}
    if data.kind is None:
        errors["kind"] = "Seleccione el tipo de sesión"
    elif data.kind not in SESSION_KINDS:
        errors["kind"] = "Tipo de sesión no válido"
    if data.number is None:
        errors["number"] = "Indique el número de la sesión"
    elif data.number < 1:
        errors["number"] = "El número debe ser positivo"
    if data.year is None:
        errors["year"] = "Indique el año de la sesión"
    elif not MIN_YEAR <= data.year <= MAX_YEAR:
        errors["year"] = "Año fuera del rango admitido"
    topic = None if _blank(data.topic) else data.topic.strip()  # type: ignore[union-attr]
    if data.kind == "Extraordinaria" and topic is None:
        errors["topic"] = "El tema es obligatorio en una sesión extraordinaria"
    if data.date_status is None:
        errors["date_status"] = "Indique si las fechas están confirmadas"
    elif data.date_status not in DATE_STATUSES:
        errors["date_status"] = "Estado de fechas no válido"
    elif data.date_status == "Por confirmar":
        if data.starts_on is not None:
            errors["starts_on"] = "Fechas Por confirmar no admiten una fecha de inicio"
        if data.ends_on is not None:
            errors["ends_on"] = "Fechas Por confirmar no admiten una fecha de término"
    else:
        if data.starts_on is None:
            errors["starts_on"] = "Indique la fecha de inicio"
        if data.ends_on is None:
            errors["ends_on"] = "Indique la fecha de término"
        if data.starts_on and data.ends_on and data.ends_on < data.starts_on:
            errors["ends_on"] = "El término no puede preceder al inicio"
    if errors:
        raise ValidationFailed(errors)
    return SessionDraft(
        kind=data.kind,  # type: ignore[arg-type]
        number=data.number,  # type: ignore[arg-type]
        year=data.year,  # type: ignore[arg-type]
        topic=topic,
        date_status=data.date_status,  # type: ignore[arg-type]
        starts_on=data.starts_on,
        ends_on=data.ends_on,
    )


def can_manage_sessions(role: Role) -> bool:
    return role in ("Dirección", "Funcionario")


def dates_confirmed(session: CdhSession) -> bool:
    """RF-16.3 precondition for certifying a historical period (CU-09, future)."""
    return session.date_status == "Confirmadas"
