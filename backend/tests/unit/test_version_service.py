from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.actor import Actor
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.records import version_service
from app.records.version_store import Tag, WorkRevision


@pytest.fixture
def version_repo(monkeypatch):
    version_id = uuid4()
    actor_id = uuid4()
    saved = [
        WorkRevision(version_id, 1, {"summary": "Anterior"}, uuid4(), datetime.now(UTC))
    ]
    base = SimpleNamespace(
        actor=Actor(actor_id, "Funcionario"),
        version=SimpleNamespace(
            sensitivity="baja",
            lifecycle="Activa",
            locked=False,
            work_state="Editable",
            resolution_id=uuid4(),
        ),
        assigned=True,
        events=[],
        tag=Tag(uuid4(), "Agua"),
    )

    def append(db, version, number, actor, content):
        item = WorkRevision(version, number, content, actor, datetime.now(UTC))
        saved.append(item)
        return item

    monkeypatch.setattr(
        version_service, "load_active_actor", lambda db, actor: base.actor
    )
    monkeypatch.setattr(
        version_service.store, "load_version", lambda db, version, write: base.version
    )
    monkeypatch.setattr(
        version_service.store,
        "has_edit_assignment",
        lambda db, version, actor: base.assigned,
    )
    monkeypatch.setattr(
        version_service.store, "latest_work", lambda db, version: saved[-1]
    )
    monkeypatch.setattr(version_service.store, "append_revision", append)
    monkeypatch.setattr(
        version_service.store,
        "list_tags",
        lambda db, ids: [base.tag] if base.tag.id in ids else [],
    )
    monkeypatch.setattr(
        version_service,
        "write_audit",
        lambda db, actor, entry: base.events.append(entry),
    )
    return base, saved, actor_id, version_id


@pytest.mark.parametrize(
    ("role", "sensitivity", "assigned", "locked", "error"),
    [
        ("ACADE", "alta", True, False, NotFound),
        ("Pregrado", "baja", False, False, NotFound),
        ("Dirección", "baja", False, False, Forbidden),
        ("Funcionario", "baja", True, True, Conflict),
        (None, "baja", True, False, NotFound),
    ],
)
def test_edit_denials_do_not_append_or_audit(
    version_repo, role, sensitivity, assigned, locked, error
):
    base, saved, actor_id, version_id = version_repo
    base.actor = Actor(actor_id, role) if role else None
    base.version.sensitivity, base.assigned, base.version.locked = (
        sensitivity,
        assigned,
        locked,
    )
    with pytest.raises(error) as caught:
        version_service.save_work(
            None, actor_id, version_id, 1, {"summary": "Denegado"}
        )
    if error is NotFound:
        assert caught.value.body() == {"message": "La versión no existe"}
    assert len(saved) == 1
    assert base.events == []


def test_save_revision_with_current_tags_keeps_author_and_previous_content(
    version_repo,
):
    base, saved, actor_id, version_id = version_repo
    original = version_service.open_work(None, actor_id, version_id)
    with pytest.raises(ValidationFailed):
        version_service.save_work(None, actor_id, version_id, 1, {"tag_ids": [uuid4()]})
    record = version_service.save_work(
        None,
        actor_id,
        version_id,
        1,
        {"summary": "Actual", "tag_ids": [base.tag.id, base.tag.id]},
    )
    assert record.content == {
        "summary": "Actual",
        "tags": [{"id": str(base.tag.id), "name": "Agua"}],
    }
    assert (record.number, record.author_id) == (2, actor_id)
    assert saved == [original, record]
    assert original.content == {"summary": "Anterior"}
    [event] = base.events
    assert event.changes["fields"]["summary"] == {
        "before": "Anterior",
        "after": "Actual",
    }

    with pytest.raises(Conflict):
        version_service.save_work(
            None, actor_id, version_id, 1, {"summary": "Obsoleto"}
        )
    assert (
        version_service.save_work(None, actor_id, version_id, 2, {"summary": "Actual"})
        == record
    )
    assert len(saved) == 2
    assert base.events == [event]


def test_catalog_requires_direction_and_records_only_success(monkeypatch, version_repo):
    base, _, actor_id, _ = version_repo
    pending = [base.tag]
    monkeypatch.setattr(
        version_service.store,
        "insert_tag",
        lambda db, name, actor: pending.pop() if pending else None,
    )
    with pytest.raises(Forbidden):
        version_service.create_tag(None, actor_id, "Agua")
    assert pending == [base.tag]
    base.actor = Actor(actor_id, "Dirección")
    assert version_service.create_tag(None, actor_id, "Agua") == base.tag
    with pytest.raises(Conflict):
        version_service.create_tag(None, actor_id, "Agua")
    assert [(event.action, event.object_id) for event in base.events] == [
        ("tag.create", base.tag.id)
    ]
