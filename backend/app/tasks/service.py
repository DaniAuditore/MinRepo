"""F04 application operations (CU-18). The caller owns the transaction."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.core.actor import Actor, ActorSource
from app.core.audit import AuditEntry
from app.tasks.domain import (
    ObjectType,
    Task,
    TaskDetail,
    TaskDraft,
    TaskInput,
    WorkObject,
)


class TasksStore(ActorSource, Protocol):
    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...

    def load_assignee(self, account_id: UUID) -> Actor | None:
        """Active account only, locked FOR SHARE against deactivation."""
        ...

    def work_object(
        self, object_type: ObjectType, object_id: UUID
    ) -> WorkObject | None: ...

    def task_by_key(self, key: UUID) -> Task | None: ...

    def insert_task(
        self, draft: TaskDraft, actor_id: UUID, key: UUID
    ) -> Task | None: ...

    def lock_task(self, task_id: UUID) -> Task | None: ...

    def get_task(self, task_id: UUID) -> Task | None: ...

    def task_detail(self, task_id: UUID) -> TaskDetail | None: ...

    def list_tasks(self) -> list[Task]: ...

    def add_progress(self, task_id: UUID, note: str, author_id: UUID) -> Task: ...


@dataclass(frozen=True)
class Created:
    task: Task
    replayed: bool


def create_task(
    store: TasksStore, account_id: UUID, key: UUID, data: TaskInput
) -> Created:
    """CU-18 main flow and A1-A3."""
    raise NotImplementedError


def report_progress(
    store: TasksStore,
    account_id: UUID,
    task_id: UUID,
    expected_revision: int,
    note: str | None,
) -> Task:
    """CU-18 step 5 / RF-18.4 (CP-18-01 step 4)."""
    raise NotImplementedError


def list_tasks(store: TasksStore, account_id: UUID) -> list[Task]:
    raise NotImplementedError


def task_detail(store: TasksStore, account_id: UUID, task_id: UUID) -> TaskDetail:
    raise NotImplementedError
