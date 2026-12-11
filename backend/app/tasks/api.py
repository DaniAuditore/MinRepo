from collections.abc import Callable
from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import Connection, Engine

from app.core.actor import Actor, Authorization, run_authorized
from app.core.database import get_engine
from app.core.errors import NotAuthenticated
from app.core.sql_actor import load_active_actor
from app.identity.store import lifecycle_lock
from app.tasks import repository, service
from app.tasks.domain import Assignment, Priority, ReviewDecision, Task

router = APIRouter(prefix="/api/tasks")
Database = Annotated[Engine, Depends(get_engine)]


def _run[T](
    engine: Engine,
    authorize: Authorization,
    work: Callable[[Connection, Actor], T],
    *,
    assignment: bool = False,
) -> T:
    with engine.begin() as db:
        if assignment:
            lifecycle_lock(db)

        def perform(account_id: UUID) -> T:
            actor = load_active_actor(db, account_id)
            if actor is None:
                raise NotAuthenticated()
            return work(db, actor)

        return run_authorized(db, authorize, perform)


class AssignmentBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation_key: UUID
    title: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)
    ]
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
    ]
    priority: Priority
    assignee_id: UUID
    supervisor_id: UUID | None = None
    due_date: date | None = None
    version_id: UUID | None = None
    resolution_id: UUID | None = None
    session_id: UUID | None = None


class ProgressBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
    ]


class CompletionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note: (
        Annotated[
            str,
            StringConstraints(
                strip_whitespace=True, max_length=4000, pattern=r"^[^\x00]*$"
            ),
        ]
        | None
    ) = None


class ReviewBody(CompletionBody):
    decision: ReviewDecision


class EventView(BaseModel):
    actor_id: UUID
    actor: str
    occurred_at: datetime
    action: str
    reason: str | None
    changes: dict[str, object]


class TaskDetail(BaseModel):
    task: Task
    history: list[EventView]


@router.get("/assignees")
def assignees(engine: Database, authorize: Authorization) -> list[dict]:
    return _run(engine, authorize, service.assignable_accounts)


@router.post("", status_code=201)
def assign(
    body: AssignmentBody, response: Response, engine: Database, authorize: Authorization
) -> Task:
    draft = Assignment(**body.model_dump())
    task, replayed = _run(
        engine,
        authorize,
        lambda db, actor: service.assign(db, actor, draft),
        assignment=True,
    )
    if replayed:
        response.status_code = 200
    return task


@router.get("")
def list_tasks(engine: Database, authorize: Authorization) -> list[Task]:
    return _run(engine, authorize, service.list_tasks)


@router.get("/{task_id}")
def task_detail(
    task_id: UUID, engine: Database, authorize: Authorization
) -> TaskDetail:
    def fetch(db: Connection, actor: Actor) -> TaskDetail:
        task = service.visible_task(db, actor, task_id)
        return TaskDetail(task=task, history=repository.task_history(db, task_id))

    return _run(engine, authorize, fetch)


@router.post("/{task_id}/progress", status_code=201)
def progress(
    task_id: UUID,
    body: ProgressBody,
    response: Response,
    engine: Database,
    authorize: Authorization,
    idempotency_key: Annotated[UUID, Header()],
) -> Task:
    task, replayed = _run(
        engine,
        authorize,
        lambda db, actor: service.report_progress(
            db, actor, task_id, body.note, idempotency_key
        ),
    )
    if replayed:
        response.status_code = 200
    return task


@router.post("/{task_id}/finish")
def finish(
    task_id: UUID, body: CompletionBody, engine: Database, authorize: Authorization
) -> Task:
    return _run(
        engine,
        authorize,
        lambda db, actor: service.finish(db, actor, task_id, body.note),
    )


@router.post("/{task_id}/review")
def review(
    task_id: UUID, body: ReviewBody, engine: Database, authorize: Authorization
) -> Task:
    return _run(
        engine,
        authorize,
        lambda db, actor: service.review(db, actor, task_id, body.decision, body.note),
    )
