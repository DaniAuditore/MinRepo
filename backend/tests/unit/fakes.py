"""In-memory test doubles for *unit* tests of service orchestration only.

They replace persistence, never the rule under test: authorization, validation
and state transitions run in production code. PostgreSQL behaviour (locks,
constraints, atomicity) is verified by the integration suite.
"""

from dataclasses import replace
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from app.cdh_sessions.domain import CdhSession, SessionDraft, SessionKind
from app.core.actor import Actor
from app.core.audit import AuditEntry
from app.records.domain import (
    ClassificationRequest,
    Decision,
    DecisionKind,
    Period,
    RequestDraft,
    RequestRevision,
    Resolution,
    ResolutionDraft,
    Sensitivity,
    VersionSummary,
)


class FakeActors:
    def __init__(self) -> None:
        self.actors: dict[UUID, Actor] = {}
        self.inactive: set[UUID] = set()
        self.audit: list[tuple[UUID, AuditEntry]] = []

    def add(self, role: str, active: bool = True) -> UUID:
        account_id = uuid4()
        self.actors[account_id] = Actor(id=account_id, role=role)  # type: ignore[arg-type]
        if not active:
            self.inactive.add(account_id)
        return account_id

    def load_active_actor(self, account_id: UUID) -> Actor | None:
        if account_id in self.inactive:
            return None
        return self.actors.get(account_id)

    def record(self, actor_id: UUID, entry: AuditEntry) -> None:
        self.audit.append((actor_id, entry))

    def actions(self) -> list[str]:
        return [entry.action for _, entry in self.audit]


class FakeSessionStore(FakeActors):
    def __init__(self) -> None:
        super().__init__()
        self.sessions: dict[UUID, CdhSession] = {}

    def key_taken(
        self, kind: SessionKind, number: int, year: int, exclude: UUID | None
    ) -> bool:
        return any(
            (s.kind, s.number, s.year) == (kind, number, year) and s.id != exclude
            for s in self.sessions.values()
        )

    def insert_session(self, draft: SessionDraft, actor_id: UUID) -> CdhSession:
        session = CdhSession(id=uuid4(), revision=1, **vars(draft))
        self.sessions[session.id] = session
        return session

    def lock_session(self, session_id: UUID) -> CdhSession | None:
        return self.sessions.get(session_id)

    def update_session(self, session_id: UUID, draft: SessionDraft) -> CdhSession:
        current = self.sessions[session_id]
        updated = replace(current, revision=current.revision + 1, **vars(draft))
        self.sessions[session_id] = updated
        return updated

    def list_sessions(self, year: int) -> list[CdhSession]:
        return [s for s in self.sessions.values() if s.year == year]


class FakeRecordsStore(FakeActors):
    """Persistence double for F03 orchestration tests."""

    def __init__(self) -> None:
        super().__init__()
        self.sessions: dict[UUID, CdhSession] = {}
        self.requests: dict[UUID, ClassificationRequest] = {}
        self.request_keys: dict[UUID, UUID] = {}
        self.revisions: dict[UUID, list[RequestRevision]] = {}
        self.decisions: dict[UUID, list[Decision]] = {}
        self.resolutions: dict[UUID, Resolution] = {}
        self.resolution_meta: dict[UUID, tuple[UUID | None, UUID | None, UUID]] = {}

    def add_session(self, year: int) -> UUID:
        session = CdhSession(
            id=uuid4(),
            kind="Ordinaria",
            number=len(self.sessions) + 1,
            year=year,
            topic=None,
            date_status="Confirmadas",
            starts_on=date(year, 4, 1),
            ends_on=date(year, 4, 5),
            revision=1,
        )
        self.sessions[session.id] = session
        return session.id

    def get_session(self, session_id: UUID) -> CdhSession | None:
        return self.sessions.get(session_id)

    def request_by_key(self, key: UUID) -> ClassificationRequest | None:
        request_id = self.request_keys.get(key)
        return None if request_id is None else self.requests[request_id]

    def _revision(self, request: ClassificationRequest) -> None:
        self.revisions.setdefault(request.id, []).append(
            RequestRevision(
                revision=request.revision,
                name=request.name,
                item=request.item,
                context=request.context,
                reference=request.reference,
                year=request.year,
                session_id=request.session_id,
                submitted_at=datetime.now(UTC),
            )
        )

    def insert_request(
        self, draft: RequestDraft, author_id: UUID, key: UUID
    ) -> ClassificationRequest | None:
        if key in self.request_keys:
            return None
        request = ClassificationRequest(
            id=uuid4(),
            author_id=author_id,
            status="Pendiente",
            revision=1,
            **vars(draft),
        )
        self.requests[request.id] = request
        self.request_keys[key] = request.id
        self._revision(request)
        return request

    def lock_request(self, request_id: UUID) -> ClassificationRequest | None:
        return self.requests.get(request_id)

    get_request = lock_request

    def request_history(
        self, request_id: UUID
    ) -> tuple[tuple[RequestRevision, ...], tuple[Decision, ...]]:
        return (
            tuple(self.revisions.get(request_id, [])),
            tuple(self.decisions.get(request_id, [])),
        )

    def list_requests(self, author_id: UUID | None) -> list[ClassificationRequest]:
        return [
            r
            for r in self.requests.values()
            if author_id is None or r.author_id == author_id
        ]

    def correct_request(
        self, request_id: UUID, draft: RequestDraft, actor_id: UUID
    ) -> ClassificationRequest:
        current = self.requests[request_id]
        request = replace(
            current, status="Pendiente", revision=current.revision + 1, **vars(draft)
        )
        self.requests[request_id] = request
        self._revision(request)
        return request

    def save_decision(
        self,
        request: ClassificationRequest,
        kind: DecisionKind,
        actor_id: UUID,
        observation: str | None,
        sensitivity: Sensitivity | None,
        period: Period | None,
    ) -> ClassificationRequest:
        status = {
            "aprobar": "Aprobada",
            "devolver": "Devuelta",
            "rechazar": "Rechazada",
        }
        decided = replace(request, status=status[kind])
        self.decisions.setdefault(request.id, []).append(
            Decision(
                request_revision=request.revision,
                decision=decided.status,
                observation=observation,
                decided_by=actor_id,
                decided_at=datetime.now(UTC),
            )
        )
        self.requests[request.id] = decided
        return decided

    def approval_of(
        self, request_id: UUID, sensitivity: Sensitivity, period: Period
    ) -> tuple[UUID, UUID] | None:
        for resolution_id, (origin, _, _) in self.resolution_meta.items():
            if origin == request_id:
                resolution = self.resolutions[resolution_id]
                first = resolution.versions[0]
                if (
                    resolution.sensitivity == sensitivity
                    and Period(first.year, first.session_id) == period
                ):
                    return resolution_id, first.id
        return None

    def insert_resolution(
        self,
        draft: ResolutionDraft,
        actor_id: UUID,
        request_id: UUID | None,
        key: UUID | None,
    ) -> UUID | None:
        if key is not None and any(m[1] == key for m in self.resolution_meta.values()):
            return None
        resolution = Resolution(
            id=uuid4(),
            lifecycle="Activa",
            locked=False,
            request_id=request_id,
            versions=(),
            **vars(draft),
        )
        self.resolutions[resolution.id] = resolution
        self.resolution_meta[resolution.id] = (request_id, key, actor_id)
        return resolution.id

    def insert_version(
        self, resolution_id: UUID, period: Period, actor_id: UUID
    ) -> UUID | None:
        resolution = self.resolutions[resolution_id]
        if any(
            (v.year, v.session_id) == (period.year, period.session_id)
            for v in resolution.versions
        ):
            return None
        session = self.sessions[period.session_id]
        version = VersionSummary(
            id=uuid4(),
            year=period.year,
            session_id=period.session_id,
            session_label=f"{session.kind} {session.number:02d}/{session.year}",
            work_state="Editable",
        )
        self.resolutions[resolution_id] = replace(
            resolution, versions=(*resolution.versions, version)
        )
        return version.id

    def resolution_by_key(self, key: UUID) -> tuple[Resolution, UUID, Period] | None:
        for resolution_id, (_, origin_key, creator) in self.resolution_meta.items():
            if origin_key == key:
                resolution = self.resolutions[resolution_id]
                first = resolution.versions[0]
                return resolution, creator, Period(first.year, first.session_id)
        return None

    def get_resolution(self, resolution_id: UUID) -> Resolution | None:
        return self.resolutions.get(resolution_id)

    def list_resolutions(
        self, sensitivities: tuple[Sensitivity, ...]
    ) -> list[Resolution]:
        return [r for r in self.resolutions.values() if r.sensitivity in sensitivities]

    lock_resolution = get_resolution

    def set_resolution(self, resolution_id: UUID, **changes: object) -> None:
        self.resolutions[resolution_id] = replace(
            self.resolutions[resolution_id], **changes
        )

    def assigned_resolutions(
        self, account_id: UUID, resolution_id: UUID | None = None
    ) -> list[Resolution]:
        return []
