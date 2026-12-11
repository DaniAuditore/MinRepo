"""HTTP boundary for F04/F06. One transaction per request; success only after commit."""

from collections.abc import Callable
from datetime import date, datetime
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import Engine

from app.core.actor import Authorization, run_authorized
from app.core.database import get_engine
from app.tasks import service
from app.tasks.domain import Task, TaskDetail, TaskInput
from app.tasks.repository import SqlTasksStore
from app.tasks.service import TasksStore

T = TypeVar("T")
Transactor = Callable[[Callable[[TasksStore, UUID], T]], T]

router = APIRouter(tags=["tasks"])


def tasks_transactor(
    authorize: Authorization, engine: Annotated[Engine, Depends(get_engine)]
) -> Transactor:
    """Authenticate the session inside the same transaction (ADR 007)."""

    def run(work: Callable[[TasksStore, UUID], T]) -> T:
        with engine.begin() as connection:
            store = SqlTasksStore(connection)
            return run_authorized(
                connection, authorize, lambda account: work(store, account)
            )

    return run


Run = Annotated[Transactor, Depends(tasks_transactor)]


class TaskBody(BaseModel):
    operation_key: UUID
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    assignee_id: UUID | None = None
    object_type: str | None = None
    object_id: UUID | None = None
    due_date: date | None = None

    def to_input(self) -> TaskInput:
        return TaskInput(
            title=self.title,
            description=self.description,
            priority=self.priority,
            assignee_id=self.assignee_id,
            object_type=self.object_type,
            object_id=self.object_id,
            due_date=self.due_date,
        )


class ProgressBody(BaseModel):
    expected_revision: int
    note: str | None = None


class TaskView(BaseModel):
    id: UUID
    title: str
    description: str
    priority: str
    due_date: date | None
    assignee_id: UUID
    assignee_role: str
    object_type: str
    object_id: UUID
    status: str
    revision: int
    created_by: UUID
    assignee_identifier: str

    @classmethod
    def of(cls, task: Task) -> "TaskView":
        values = vars(task).copy()
        values.pop("sensitivity")
        return cls(**values)


class AssignmentView(BaseModel):
    assignee_id: UUID
    assigned_by: UUID
    assigned_at: datetime


class StatusChangeView(BaseModel):
    from_status: str | None
    to_status: str
    actor_id: UUID
    observation: str | None
    changed_at: datetime


class ProgressView(BaseModel):
    note: str
    author_id: UUID
    created_at: datetime


class TaskDetailView(TaskView):
    assignments: list[AssignmentView]
    status_changes: list[StatusChangeView]
    progress: list[ProgressView]

    @classmethod
    def of_detail(cls, detail: TaskDetail) -> "TaskDetailView":
        base = TaskView.of(detail.task).model_dump()
        return cls(
            **base,
            assignments=[AssignmentView(**vars(a)) for a in detail.assignments],
            status_changes=[StatusChangeView(**vars(c)) for c in detail.status_changes],
            progress=[ProgressView(**vars(p)) for p in detail.progress],
        )


@router.post("/api/tasks", status_code=201)
def create_task(body: TaskBody, response: Response, run: Run) -> TaskView:
    created = run(
        lambda store, account: service.create_task(
            store, account, body.operation_key, body.to_input()
        )
    )
    if created.replayed:
        response.status_code = 200
    return TaskView.of(created.task)


class CandidateView(BaseModel):
    id: UUID
    identifier: str
    role: str


@router.get("/api/tasks/candidates")
def assignable_accounts(run: Run) -> list[CandidateView]:
    """Declared before /api/tasks/{task_id} so the path is not read as an id."""
    accounts = run(lambda store, account: service.assignable_accounts(store, account))
    return [CandidateView(**vars(ref)) for ref in accounts]


@router.get("/api/tasks")
def list_tasks(run: Run) -> list[TaskView]:
    return [
        TaskView.of(task)
        for task in run(lambda store, account: service.list_tasks(store, account))
    ]


@router.get("/api/tasks/{task_id}")
def task_detail(task_id: UUID, run: Run) -> TaskDetailView:
    detail = run(lambda store, account: service.task_detail(store, account, task_id))
    return TaskDetailView.of_detail(detail)


@router.post("/api/tasks/{task_id}/progress")
def report_progress(task_id: UUID, body: ProgressBody, run: Run) -> TaskView:
    task = run(
        lambda store, account: service.report_progress(
            store, account, task_id, body.expected_revision, body.note
        )
    )
    return TaskView.of(task)


class ReviewBody(BaseModel):
    expected_revision: int
    decision: str | None = None
    observation: str | None = None


class RevisionBody(BaseModel):
    expected_revision: int


@router.post("/api/tasks/{task_id}/completion-report")
def report_completion(task_id: UUID, body: RevisionBody, run: Run) -> TaskView:
    task = run(
        lambda store, account: service.report_completion(
            store, account, task_id, body.expected_revision
        )
    )
    return TaskView.of(task)


@router.post("/api/tasks/{task_id}/review")
def review_task(task_id: UUID, body: ReviewBody, run: Run) -> TaskView:
    task = run(
        lambda store, account: service.review_task(
            store,
            account,
            task_id,
            body.expected_revision,
            body.decision,
            body.observation,
        )
    )
    return TaskView.of(task)


@router.post("/api/tasks/{task_id}/close")
def close_own_task(task_id: UUID, body: RevisionBody, run: Run) -> TaskView:
    task = run(
        lambda store, account: service.close_own_task(
            store, account, task_id, body.expected_revision
        )
    )
    return TaskView.of(task)
