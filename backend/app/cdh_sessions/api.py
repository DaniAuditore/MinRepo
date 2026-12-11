"""HTTP boundary for CU-16. One transaction per request; success only after commit."""

from collections.abc import Callable
from datetime import date
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import Engine

from app.cdh_sessions import service
from app.cdh_sessions.domain import CdhSession, SessionInput
from app.cdh_sessions.repository import SqlSessionStore
from app.cdh_sessions.service import SessionStore
from app.core.actor import Authorization, run_authorized
from app.core.database import get_engine

T = TypeVar("T")
Transactor = Callable[[Callable[[SessionStore, UUID], T]], T]

router = APIRouter(prefix="/api/cdh-sessions", tags=["cdh-sessions"])


def session_transactor(
    authorize: Authorization, engine: Annotated[Engine, Depends(get_engine)]
) -> Transactor:
    def run(work: Callable[[SessionStore, UUID], T]) -> T:
        with engine.begin() as connection:
            store = SqlSessionStore(connection)
            return run_authorized(
                connection, authorize, lambda account: work(store, account)
            )

    return run


class SessionBody(BaseModel):
    kind: str | None = None
    number: int | None = None
    year: int | None = None
    topic: str | None = None
    date_status: str | None = None
    starts_on: date | None = None
    ends_on: date | None = None

    def to_input(self) -> SessionInput:
        return SessionInput(**self.model_dump(exclude={"expected_revision"}))


class SessionUpdateBody(SessionBody):
    expected_revision: int


class SessionView(BaseModel):
    id: UUID
    kind: str
    number: int
    year: int
    topic: str | None
    date_status: str
    starts_on: date | None
    ends_on: date | None
    revision: int

    @classmethod
    def of(cls, session: CdhSession) -> "SessionView":
        return cls(**vars(session))


Run = Annotated[Transactor, Depends(session_transactor)]


@router.post("", status_code=201)
def register(body: SessionBody, run: Run) -> SessionView:
    session = run(
        lambda store, account: service.register_session(store, account, body.to_input())
    )
    return SessionView.of(session)


@router.put("/{session_id}")
def update(session_id: UUID, body: SessionUpdateBody, run: Run) -> SessionView:
    session = run(
        lambda store, account: service.update_session(
            store, account, session_id, body.expected_revision, body.to_input()
        )
    )
    return SessionView.of(session)


@router.get("")
def calendar(
    run: Run, year: Annotated[int, Query(ge=1900, le=2100)]
) -> list[SessionView]:
    sessions = run(lambda store, account: service.calendar(store, account, year))
    return [SessionView.of(session) for session in sessions]
