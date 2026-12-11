"""In-memory persistence double for F04/F06 *unit* tests of orchestration.

Authorization, validation and state transitions run in production code.
Locks, constraints and atomicity are verified by the integration suite.
"""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core.actor import Actor
from app.records.domain import Sensitivity
from app.tasks.domain import (
    AccountRef,
    Assignment,
    ObjectType,
    Progress,
    StatusChange,
    Task,
    TaskDetail,
    TaskDraft,
    TaskStatus,
    WorkObject,
)
from tests.unit.fakes import FakeActors


def _now() -> datetime:
    return datetime.now(UTC)


class FakeTasksStore(FakeActors):
    def __init__(self) -> None:
        super().__init__()
        self.objects: dict[tuple[ObjectType, UUID], WorkObject] = {}
        self.tasks: dict[UUID, Task] = {}
        self.keys: dict[UUID, UUID] = {}
        self.assignments: dict[UUID, list[Assignment]] = {}
        self.changes: dict[UUID, list[StatusChange]] = {}
        self.notes: dict[UUID, list[Progress]] = {}

    def add_object(
        self,
        object_type: ObjectType,
        sensitivity: Sensitivity | None,
        blocked: bool = False,
    ) -> UUID:
        object_id = uuid4()
        self.objects[(object_type, object_id)] = WorkObject(
            object_type, object_id, sensitivity, blocked
        )
        return object_id

    def identifier(self, account_id: UUID) -> str:
        """Synthetic identifier: role plus creation order (e.g. ACADE-4)."""
        order = list(self.actors).index(account_id) + 1
        return f"{self.actors[account_id].role}-{order}"

    def active_accounts(self) -> list[AccountRef]:
        return [
            AccountRef(actor.id, self.identifier(actor.id), actor.role)
            for actor in self.actors.values()
            if actor.id not in self.inactive
        ]

    def load_assignee(self, account_id: UUID) -> Actor | None:
        return self.load_active_actor(account_id)

    def work_object(
        self, object_type: ObjectType, object_id: UUID
    ) -> WorkObject | None:
        return self.objects.get((object_type, object_id))

    def task_by_key(self, key: UUID) -> Task | None:
        task_id = self.keys.get(key)
        return None if task_id is None else self.tasks[task_id]

    def insert_task(self, draft: TaskDraft, actor_id: UUID, key: UUID) -> Task | None:
        if key in self.keys:
            return None
        obj = self.objects[(draft.object_type, draft.object_id)]
        task = Task(
            id=uuid4(),
            title=draft.title,
            description=draft.description,
            priority=draft.priority,
            due_date=draft.due_date,
            assignee_id=draft.assignee_id,
            assignee_role=self.actors[draft.assignee_id].role,
            object_type=draft.object_type,
            object_id=draft.object_id,
            sensitivity=obj.sensitivity,
            status="En curso",
            revision=1,
            created_by=actor_id,
            assignee_identifier=self.identifier(draft.assignee_id),
        )
        self.tasks[task.id] = task
        self.keys[key] = task.id
        self.assignments[task.id] = [Assignment(draft.assignee_id, actor_id, _now())]
        self.changes[task.id] = [StatusChange(None, "En curso", actor_id, None, _now())]
        self.notes[task.id] = []
        return task

    def lock_task(self, task_id: UUID) -> Task | None:
        return self.tasks.get(task_id)

    def get_task(self, task_id: UUID) -> Task | None:
        return self.tasks.get(task_id)

    def task_detail(self, task_id: UUID) -> TaskDetail | None:
        task = self.tasks.get(task_id)
        if task is None:
            return None
        return TaskDetail(
            task,
            tuple(self.assignments[task_id]),
            tuple(self.changes[task_id]),
            tuple(self.notes[task_id]),
        )

    def list_tasks(self) -> list[Task]:
        return list(self.tasks.values())

    def add_progress(self, task_id: UUID, note: str, author_id: UUID) -> Task:
        self.notes[task_id].append(Progress(note, author_id, _now()))
        return self._bump(task_id)

    def change_status(
        self,
        task_id: UUID,
        to_status: TaskStatus,
        actor_id: UUID,
        observation: str | None,
    ) -> Task:
        task = self.tasks[task_id]
        self.changes[task_id].append(
            StatusChange(task.status, to_status, actor_id, observation, _now())
        )
        self.tasks[task_id] = replace(task, status=to_status)
        return self._bump(task_id)

    def _bump(self, task_id: UUID) -> Task:
        task = self.tasks[task_id]
        self.tasks[task_id] = replace(task, revision=task.revision + 1)
        return self.tasks[task_id]
