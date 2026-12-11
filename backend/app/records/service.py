"""F03 application operations. The caller owns the transaction (one per request)."""

from dataclasses import dataclass, replace
from typing import Protocol
from uuid import UUID

from app.cdh_sessions.domain import CdhSession
from app.core.actor import Actor, ActorSource, require_actor
from app.core.audit import AuditEntry
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.records.domain import (
    ClassificationRequest,
    Decision,
    DecisionInput,
    DecisionKind,
    DirectInput,
    Period,
    RequestDraft,
    RequestInput,
    RequestRevision,
    Resolution,
    ResolutionDraft,
    Sensitivity,
    VersionSummary,
    approval_sensitivity,
    can_add_period,
    can_create_directly,
    can_decide_classification,
    can_request_classification,
    is_blocked,
    validate_decision,
    validate_direct,
    validate_request,
    visible_sensitivities,
)


class RecordsStore(ActorSource, Protocol):
    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...

    def get_session(self, session_id: UUID) -> CdhSession | None: ...

    def request_by_key(self, key: UUID) -> ClassificationRequest | None: ...

    def insert_request(
        self, draft: RequestDraft, author_id: UUID, key: UUID
    ) -> ClassificationRequest | None: ...

    def lock_request(self, request_id: UUID) -> ClassificationRequest | None: ...

    def get_request(self, request_id: UUID) -> ClassificationRequest | None: ...

    def request_history(
        self, request_id: UUID
    ) -> tuple[tuple[RequestRevision, ...], tuple[Decision, ...]]: ...

    def list_requests(self, author_id: UUID | None) -> list[ClassificationRequest]: ...

    def correct_request(
        self, request_id: UUID, draft: RequestDraft, actor_id: UUID
    ) -> ClassificationRequest: ...

    def save_decision(
        self,
        request: ClassificationRequest,
        kind: DecisionKind,
        actor_id: UUID,
        observation: str | None,
        sensitivity: Sensitivity | None,
        period: Period | None,
    ) -> ClassificationRequest: ...

    def approval_of(
        self, request_id: UUID, sensitivity: Sensitivity, period: Period
    ) -> tuple[UUID, UUID] | None: ...

    def insert_resolution(
        self,
        draft: ResolutionDraft,
        actor_id: UUID,
        request_id: UUID | None,
        key: UUID | None,
    ) -> UUID | None: ...

    def insert_version(
        self, resolution_id: UUID, period: Period, actor_id: UUID
    ) -> UUID | None: ...

    def resolution_by_key(
        self, key: UUID
    ) -> tuple[Resolution, UUID, Period] | None: ...

    def get_resolution(self, resolution_id: UUID) -> Resolution | None: ...

    def assigned_resolutions(
        self, account_id: UUID, resolution_id: UUID | None = None
    ) -> list[Resolution]: ...

    def lock_resolution(self, resolution_id: UUID) -> Resolution | None: ...

    def list_resolutions(
        self, sensitivities: tuple[Sensitivity, ...]
    ) -> list[Resolution]: ...


@dataclass(frozen=True)
class Submitted:
    request: ClassificationRequest
    replayed: bool


@dataclass(frozen=True)
class RequestDetail:
    request: ClassificationRequest
    revisions: tuple[RequestRevision, ...]
    decisions: tuple[Decision, ...]


@dataclass(frozen=True)
class Created:
    resolution: Resolution
    replayed: bool


@dataclass(frozen=True)
class DecisionResult:
    request: ClassificationRequest
    resolution_id: UUID | None
    version_id: UUID | None
    replayed: bool


_STALE = "La solicitud cambió desde que se abrió; recargue antes de continuar"


def _request_changes(
    request: RequestDraft | ClassificationRequest,
) -> dict[str, object]:
    return {
        "name": request.name,
        "item": request.item,
        "context": request.context,
        "reference": request.reference,
        "year": request.year,
        "session_id": request.session_id and str(request.session_id),
    }


def _resolve_period(
    store: RecordsStore, year: int | None, session_id: UUID | None
) -> tuple[int | None, UUID | None, dict[str, str]]:
    """A session fixes the year: derive it when absent, reject a mismatch."""
    if session_id is None:
        return year, None, {}
    session = store.get_session(session_id)
    if session is None:
        return year, session_id, {"session_id": "La sesión no existe"}
    if year is not None and year != session.year:
        return year, session_id, {"year": "El año no coincide con la sesión elegida"}
    return session.year, session_id, {}


def _request_draft(store: RecordsStore, data: RequestInput) -> RequestDraft:
    draft = validate_request(data)
    year, session_id, errors = _resolve_period(store, draft.year, draft.session_id)
    if errors:
        raise ValidationFailed(errors)
    return replace(draft, year=year, session_id=session_id)


def _replay(
    existing: ClassificationRequest, actor: Actor, draft: RequestDraft
) -> Submitted:
    if existing.author_id != actor.id or _request_changes(existing) != _request_changes(
        draft
    ):
        raise Conflict("La clave de operación ya se usó con otros datos")
    return Submitted(existing, replayed=True)


def submit_request(
    store: RecordsStore, account_id: UUID, key: UUID, data: RequestInput
) -> Submitted:
    """CU-04: Funcionario submits a request; no resolution or version is created."""
    actor = require_actor(store, account_id)
    if not can_request_classification(actor.role):
        raise Forbidden(
            "Solo los funcionarios solicitan clasificación; Dirección usa el alta directa"
        )
    draft = _request_draft(store, data)
    existing = store.request_by_key(key)
    if existing is not None:
        return _replay(existing, actor, draft)
    created = store.insert_request(draft, actor.id, key)
    if created is None:  # a concurrent retry with the same key committed first
        return _replay(store.request_by_key(key), actor, draft)  # type: ignore[arg-type]
    store.record(
        actor.id,
        AuditEntry(
            "classification_request.submitted",
            "classification_request",
            created.id,
            None,
            _request_changes(created),
        ),
    )
    return Submitted(created, replayed=False)


def correct_request(
    store: RecordsStore,
    account_id: UUID,
    request_id: UUID,
    expected_revision: int,
    data: RequestInput,
) -> ClassificationRequest:
    """RF-04.3/04.4: only the author corrects a *returned* request, same identity."""
    actor = require_actor(store, account_id)
    request = store.lock_request(request_id)
    if request is None:
        raise NotFound("La solicitud no existe")
    if request.author_id != actor.id:
        if can_decide_classification(actor.role):
            raise Forbidden("Solo el autor puede corregir su solicitud")
        raise NotFound("La solicitud no existe")
    if request.status != "Devuelta":
        raise Conflict(
            "Solo una solicitud devuelta puede corregirse; "
            "una revisión pendiente de decisión no se modifica"
        )
    if request.revision != expected_revision:
        raise Conflict(_STALE)
    draft = _request_draft(store, data)
    corrected = store.correct_request(request_id, draft, actor.id)
    store.record(
        actor.id,
        AuditEntry(
            "classification_request.resubmitted",
            "classification_request",
            corrected.id,
            None,
            {**_request_changes(corrected), "revision": corrected.revision},
        ),
    )
    return corrected


def list_requests(store: RecordsStore, account_id: UUID) -> list[ClassificationRequest]:
    actor = require_actor(store, account_id)
    if can_decide_classification(actor.role):
        return store.list_requests(None)
    if can_request_classification(actor.role):
        return store.list_requests(actor.id)
    raise Forbidden("La cuenta no participa en solicitudes de clasificación")


def request_detail(
    store: RecordsStore, account_id: UUID, request_id: UUID
) -> RequestDetail:
    actor = require_actor(store, account_id)
    request = store.get_request(request_id)
    if request is None or not (
        can_decide_classification(actor.role) or request.author_id == actor.id
    ):
        raise NotFound("La solicitud no existe")
    revisions, decisions = store.request_history(request_id)
    return RequestDetail(request, revisions, decisions)


_DECIDED = {"devolver": "returned", "rechazar": "rejected"}


def decide_request(
    store: RecordsStore, account_id: UUID, request_id: UUID, data: DecisionInput
) -> DecisionResult:
    """CU-05: only Dirección decides; approval registers everything or nothing."""
    actor = require_actor(store, account_id)
    if not can_decide_classification(actor.role):
        raise Forbidden("Solo Dirección decide solicitudes de clasificación")
    request = store.lock_request(request_id)
    if request is None:
        raise NotFound("La solicitud no existe")
    kind = validate_decision(data)
    if (
        request.status == "Aprobada"
        and kind == "aprobar"
        and request.revision == data.expected_revision
    ):
        sensitivity, period = _approval_fields(store, request, data)
        existing = store.approval_of(request.id, sensitivity, period)
        if existing is None:
            raise Conflict("La aprobación registrada tiene otros datos")
        return DecisionResult(request, existing[0], existing[1], replayed=True)
    if request.status != "Pendiente":
        raise Conflict("La solicitud no está pendiente de decisión")
    if request.revision != data.expected_revision:
        raise Conflict(_STALE)
    if kind != "aprobar":
        reason = data.observation.strip()  # type: ignore[union-attr]
        decided = store.save_decision(request, kind, actor.id, reason, None, None)
        store.record(
            actor.id,
            AuditEntry(
                f"classification_request.{_DECIDED[kind]}",
                "classification_request",
                request.id,
                reason,
                {"revision": request.revision},
            ),
        )
        return DecisionResult(decided, None, None, replayed=False)
    return _approve(store, actor, request, data)


def _approval_fields(
    store: RecordsStore, request: ClassificationRequest, data: DecisionInput
) -> tuple[Sensitivity, Period]:
    errors: dict[str, str] = {}
    sensitivity: Sensitivity | None = None
    try:
        sensitivity = approval_sensitivity(data)
    except ValidationFailed as error:
        errors.update(error.fields)
    year, session_id, period_errors = _resolve_period(
        store,
        data.year if data.year is not None else request.year,
        data.session_id if data.session_id is not None else request.session_id,
    )
    errors.update(period_errors)
    if year is None:
        errors.setdefault("year", "Complete el año antes de aprobar")
    if session_id is None:
        errors.setdefault("session_id", "Seleccione la sesión antes de aprobar")
    if errors:
        raise ValidationFailed(errors)
    assert sensitivity is not None and year is not None and session_id is not None
    return sensitivity, Period(year=year, session_id=session_id)


def _approve(
    store: RecordsStore,
    actor: Actor,
    request: ClassificationRequest,
    data: DecisionInput,
) -> DecisionResult:
    sensitivity, period = _approval_fields(store, request, data)
    decided = store.save_decision(
        request, "aprobar", actor.id, None, sensitivity, period
    )
    draft = ResolutionDraft(
        name=request.name,
        item=request.item,
        context=request.context,
        reference=request.reference,
        sensitivity=sensitivity,
    )
    resolution_id = store.insert_resolution(draft, actor.id, request.id, None)
    if resolution_id is None:
        raise Conflict("La solicitud ya originó una resolución")
    version_id = store.insert_version(resolution_id, period, actor.id)
    if version_id is None:
        raise Conflict("Ya existe una versión para ese período")
    store.record(
        actor.id,
        AuditEntry(
            "classification_request.approved",
            "classification_request",
            request.id,
            None,
            {"revision": request.revision, "resolution_id": str(resolution_id)},
        ),
    )
    _record_registration(
        store, actor, resolution_id, version_id, draft, period, request.id
    )
    return DecisionResult(decided, resolution_id, version_id, replayed=False)


def _record_registration(
    store: RecordsStore,
    actor: Actor,
    resolution_id: UUID,
    version_id: UUID,
    draft: ResolutionDraft,
    period: Period,
    request_id: UUID | None,
) -> None:
    store.record(
        actor.id,
        AuditEntry(
            "resolution.created",
            "resolution",
            resolution_id,
            None,
            {
                "name": draft.name,
                "item": draft.item,
                "sensitivity": draft.sensitivity,
                "request_id": request_id and str(request_id),
            },
        ),
    )
    store.record(
        actor.id,
        AuditEntry(
            "resolution_version.created",
            "resolution_version",
            version_id,
            None,
            {
                "resolution_id": str(resolution_id),
                "year": period.year,
                "session_id": str(period.session_id),
                "work_state": "Editable",
            },
        ),
    )


def _required_period(
    store: RecordsStore, year: int | None, session_id: UUID | None
) -> tuple[Period | None, dict[str, str]]:
    year, session_id, errors = _resolve_period(store, year, session_id)
    if year is None and "session_id" not in errors:  # a valid session fixes the year
        errors["year"] = "Indique el año del período"
    if session_id is None:
        errors.setdefault("session_id", "Seleccione una sesión existente")
    if errors:
        return None, errors
    return Period(year=year, session_id=session_id), {}  # type: ignore[arg-type]


def create_direct(
    store: RecordsStore, account_id: UUID, key: UUID, data: DirectInput
) -> Created:
    """CU-06: Dirección creates a classified resolution and its Editable version."""
    actor = require_actor(store, account_id)
    if not can_create_directly(actor.role):
        raise Forbidden(
            "El alta directa corresponde a Dirección; "
            "los funcionarios usan la solicitud de clasificación"
        )
    errors: dict[str, str] = {}
    draft: ResolutionDraft | None = None
    try:
        draft = validate_direct(data)
    except ValidationFailed as error:
        errors.update(error.fields)
    period, period_errors = _required_period(store, data.year, data.session_id)
    errors.update(period_errors)
    if errors or draft is None or period is None:
        raise ValidationFailed(errors)
    existing = store.resolution_by_key(key)
    if existing is not None:
        return _replay_creation(existing, actor, draft, period)
    resolution_id = store.insert_resolution(draft, actor.id, None, key)
    if resolution_id is None:  # a concurrent retry with the same key committed first
        existing = store.resolution_by_key(key)
        assert existing is not None
        return _replay_creation(existing, actor, draft, period)
    version_id = store.insert_version(resolution_id, period, actor.id)
    if version_id is None:
        raise Conflict("Ya existe una versión para ese período")
    _record_registration(store, actor, resolution_id, version_id, draft, period, None)
    return Created(store.get_resolution(resolution_id), replayed=False)  # type: ignore[arg-type]


def _replay_creation(
    existing: tuple[Resolution, UUID, Period],
    actor: Actor,
    draft: ResolutionDraft,
    period: Period,
) -> Created:
    resolution, created_by, initial_period = existing
    if (
        created_by != actor.id
        or initial_period != period
        or any(
            getattr(resolution, field) != value for field, value in vars(draft).items()
        )
    ):
        raise Conflict("La clave de operación ya se usó para otra alta")
    return Created(resolution, replayed=True)


def list_resolutions(store: RecordsStore, account_id: UUID) -> list[Resolution]:
    """Minimal authorized list to operate F03; filtering happens in the query."""
    actor = require_actor(store, account_id)
    if actor.role == "Pregrado":
        return store.assigned_resolutions(actor.id)
    return store.list_resolutions(visible_sensitivities(actor.role))


def resolution_detail(
    store: RecordsStore, account_id: UUID, resolution_id: UUID
) -> Resolution:
    actor = require_actor(store, account_id)
    if actor.role == "Pregrado":
        assigned = store.assigned_resolutions(actor.id, resolution_id)
        if not assigned:
            raise NotFound("La resolución no existe")
        return assigned[0]
    resolution = store.get_resolution(resolution_id)
    if resolution is None or resolution.sensitivity not in visible_sensitivities(
        actor.role
    ):
        raise NotFound("La resolución no existe")
    return resolution


def add_period(
    store: RecordsStore,
    account_id: UUID,
    resolution_id: UUID,
    year: int | None,
    session_id: UUID | None,
) -> VersionSummary:
    """CU-07: add an Editable version for a new year/session of a resolution."""
    actor = require_actor(store, account_id)
    if not can_add_period(actor.role):
        raise Forbidden(
            "Solo Dirección y funcionarios agregan períodos; el acceso de lectura "
            "o una tarea de edición no habilitan esta operación"
        )
    resolution = store.lock_resolution(resolution_id)
    if resolution is None or resolution.sensitivity not in visible_sensitivities(
        actor.role
    ):
        raise NotFound("La resolución no existe")
    if is_blocked(resolution):
        raise Conflict("La resolución está bloqueada: no admite nuevos períodos")
    period, errors = _required_period(store, year, session_id)
    if errors or period is None:
        raise ValidationFailed(errors)
    version_id = store.insert_version(resolution.id, period, actor.id)
    if version_id is None:
        raise Conflict("Ya existe una versión para esa resolución, año y sesión")
    store.record(
        actor.id,
        AuditEntry(
            "resolution_version.created",
            "resolution_version",
            version_id,
            None,
            {
                "resolution_id": str(resolution.id),
                "year": period.year,
                "session_id": str(period.session_id),
                "work_state": "Editable",
            },
        ),
    )
    updated = store.get_resolution(resolution.id)
    return next(v for v in updated.versions if v.id == version_id)  # type: ignore[union-attr]
