"""In-memory test doubles for *unit* tests of service orchestration only.

They replace persistence, never the rule under test: authorization, validation
and state transitions run in production code. PostgreSQL behaviour (locks,
constraints, atomicity) is verified by the integration suite.
"""

from dataclasses import replace
from uuid import UUID, uuid4

from app.cdh_sessions.domain import CdhSession, SessionDraft, SessionKind
from app.core.actor import Actor
from app.core.audit import AuditEntry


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
