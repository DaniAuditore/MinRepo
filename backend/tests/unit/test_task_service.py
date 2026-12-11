from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.actor import Actor
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.tasks import service
from app.tasks.domain import Assignment, Task


@pytest.fixture
def task_repo(monkeypatch):
    staff = Actor(uuid4(), "Funcionario")
    intern = Actor(uuid4(), "ACADE")
    draft = Assignment(
        uuid4(), "Ficha", "Revisar campos", "alta", intern.id, version_id=uuid4()
    )
    actors = {
        actor.id: SimpleNamespace(id=actor.id, role=actor.role, active=True)
        for actor in (staff, intern)
    }
    store = SimpleNamespace(
        actors=actors, sensitivity="baja", blocked=False, task=None, events=[], notes={}
    )

    def insert(db, data, actor):
        store.task = Task(
            **vars(data),
            id=uuid4(),
            assigned_by=actor,
            state="En curso",
            created_at=datetime.now(UTC),
        )
        return store.task

    def set_state(db, task, state):
        assert store.task.id == task
        store.task = replace(store.task, state=state)
        return store.task

    def audit(db, actor, entry):
        store.events.append((actor, entry))
        if entry.operation_key is not None:
            store.notes[(entry.object_id, actor, entry.operation_key)] = entry.reason

    monkeypatch.setattr(
        service,
        "lock_accounts",
        lambda db, ids, exclusive: {k: actors[k] for k in actors.keys() & ids},
    )
    monkeypatch.setattr(
        service.repository, "target", lambda db, task, locked=False: store
    )
    monkeypatch.setattr(
        service.repository,
        "task_by_key",
        lambda db, key: (
            store.task if store.task and store.task.operation_key == key else None
        ),
    )
    monkeypatch.setattr(
        service.repository,
        "get_task",
        lambda db, task_id, lock: (
            store.task if store.task and store.task.id == task_id else None
        ),
    )
    monkeypatch.setattr(service.repository, "insert_task", insert)
    monkeypatch.setattr(service.repository, "set_state", set_state)
    monkeypatch.setattr(
        service.repository,
        "previous_progress_note",
        lambda db, task, actor, key: store.notes.get((task, actor, key)),
    )
    monkeypatch.setattr(service, "write_audit", audit)
    return store, staff, intern, draft


def test_assignment_validates_draft_and_replays_only_the_original_operation(task_repo):
    store, staff, intern, draft = task_repo
    with pytest.raises(Forbidden):
        service.assign(None, intern, draft)
    with pytest.raises(ValidationFailed):
        service.assign(None, staff, replace(draft, version_id=None))
    with pytest.raises(ValidationFailed):
        service.assign(None, staff, replace(draft, assignee_id=uuid4()))
    with pytest.raises(Forbidden):
        service.assign(None, staff, replace(draft, supervisor_id=uuid4()))
    store.blocked = True
    with pytest.raises(Conflict):
        service.assign(None, staff, draft)
    assert store.task is None and store.events == []

    store.blocked = False
    task, replay = service.assign(None, staff, draft)
    assert replay is False and task.supervisor_id == staff.id
    assert service.assign(None, staff, draft) == (task, True)
    with pytest.raises(Conflict):
        service.assign(None, staff, replace(draft, title="Otro"))
    [(actor, entry)] = store.events
    assert (actor, entry.action, entry.object_id) == (staff.id, "task.assign", task.id)
    assert entry.changes["supervisor_id"] == str(staff.id)


def test_director_requires_an_active_staff_supervisor_for_an_intern(task_repo):
    store, staff, _, draft = task_repo
    director = Actor(uuid4(), "Dirección")
    with pytest.raises(ValidationFailed):
        service.assign(None, director, draft)
    with pytest.raises(ValidationFailed):
        service.assign(None, director, replace(draft, supervisor_id=draft.assignee_id))
    assert store.task is None and store.events == []
    task, _ = service.assign(None, director, replace(draft, supervisor_id=staff.id))
    assert task.supervisor_id == staff.id


def test_progress_checks_current_access_before_replay_and_review_preserves_history(
    task_repo,
):
    store, staff, intern, draft = task_repo
    task, _ = service.assign(None, staff, draft)
    key = uuid4()
    other = Actor(uuid4(), "Funcionario")
    with pytest.raises(NotFound):
        service.report_progress(None, other, task.id, "Avance", key)
    with pytest.raises(Forbidden):
        service.report_progress(None, staff, task.id, "Avance", key)
    assert service.report_progress(None, intern, task.id, "Avance", key) == (
        task,
        False,
    )
    assert service.report_progress(None, intern, task.id, "Avance", key) == (task, True)
    with pytest.raises(Conflict):
        service.report_progress(None, intern, task.id, "Otro avance", key)

    with pytest.raises(Forbidden):
        service.finish(None, staff, task.id, None)
    pending = service.finish(None, intern, task.id, "Terminado")
    assert pending.state == "Pendiente de revisión"
    with pytest.raises(Conflict):
        service.report_progress(None, intern, task.id, "Avance", uuid4())
    with pytest.raises(Forbidden):
        service.review(None, intern, task.id, "approve", None)
    with pytest.raises(ValidationFailed):
        service.review(None, staff, task.id, "return", None)
    assert service.review(None, staff, task.id, "approve", None).state == "Completada"
    store.sensitivity = "alta"
    with pytest.raises(NotFound):
        service.report_progress(None, intern, task.id, "Avance", key)
    assert [(actor, entry.action) for actor, entry in store.events] == [
        (staff.id, "task.assign"),
        (intern.id, "task.progress"),
        (intern.id, "task.finish"),
        (staff.id, "task.close"),
    ]
