"""CU-16 rules: RF-16.1/16.2 (SRS p. 16), dictionary 3.2.26 (p. 21)."""

from dataclasses import dataclass
from datetime import date
from typing import Literal
from uuid import UUID

from app.core.actor import Role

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


def validate_session(data: SessionInput) -> SessionDraft:
    raise NotImplementedError


def can_manage_sessions(role: Role) -> bool:
    raise NotImplementedError


def dates_confirmed(session: CdhSession) -> bool:
    """RF-16.3 precondition for certifying a historical period (CU-09, future)."""
    raise NotImplementedError
