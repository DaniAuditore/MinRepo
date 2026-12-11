from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import Response

from app.core.actor import Actor
from app.core.errors import Forbidden, NotAuthenticated, NotFound, ValidationFailed
from app.traceability import api, repository, service
from app.traceability.projection import public_changes
from app.traceability.repository import AuditFilter, EventPage


@pytest.fixture
def events(monkeypatch):
    read = Mock(return_value=EventPage([], None))
    monkeypatch.setattr(repository, "fetch_events", read)
    return read


@pytest.mark.parametrize("role", ["Funcionario", "ACADE", "Pregrado"])
def test_global_audit_denies_other_roles_before_querying(events, role):
    with pytest.raises(Forbidden):
        service.global_audit(object(), Actor(uuid4(), role), AuditFilter())
    events.assert_not_called()


def test_global_audit_preserves_all_filters_and_accepts_an_instant(events):
    moment = datetime.now(UTC)
    filters = AuditFilter(uuid4(), "task", uuid4(), moment, moment, 71, 2)
    db = object()
    assert service.global_audit(db, Actor(uuid4(), "Dirección"), filters) == EventPage(
        [], None
    )
    events.assert_called_once_with(db, filters)


@pytest.mark.parametrize("bound", ["start", "end", "reverse"])
def test_global_audit_rejects_ambiguous_or_inverted_periods(events, bound):
    moment = datetime.now(UTC)
    start, end = {
        "start": (moment.replace(tzinfo=None), None),
        "end": (None, moment.replace(tzinfo=None)),
        "reverse": (moment, moment - timedelta(seconds=1)),
    }[bound]
    with pytest.raises(ValidationFailed):
        service.global_audit(
            object(), Actor(uuid4(), "Dirección"), AuditFilter(start=start, end=end)
        )
    events.assert_not_called()


@pytest.mark.parametrize("kind", ["account", "thematic_tag", "cdh_session"])
def test_simple_history_scopes_existing_objects(events, monkeypatch, kind):
    lookup = Mock(return_value=True)
    monkeypatch.setattr(repository, "lock_scope_object", lookup)
    db, object_id = object(), uuid4()
    role = "Funcionario" if kind == "cdh_session" else "Dirección"
    filters = AuditFilter(before=71, limit=1)
    service.object_history(db, Actor(uuid4(), role), kind, object_id, filters)
    lookup.assert_called_once_with(db, kind, object_id)
    events.assert_called_once_with(db, filters, {kind: [object_id]})


@pytest.mark.parametrize("kind", ["account", "thematic_tag"])
def test_private_history_does_not_disclose_object_existence(events, monkeypatch, kind):
    lookup = Mock()
    monkeypatch.setattr(repository, "lock_scope_object", lookup)
    with pytest.raises(NotFound):
        service.object_history(
            object(), Actor(uuid4(), "Funcionario"), kind, uuid4(), AuditFilter()
        )
    lookup.assert_not_called()
    events.assert_not_called()


def test_nonexistent_session_has_no_history(events, monkeypatch):
    monkeypatch.setattr(repository, "lock_scope_object", Mock(return_value=False))
    with pytest.raises(NotFound):
        service.object_history(
            object(), Actor(uuid4(), "Dirección"), "cdh_session", uuid4(), AuditFilter()
        )
    events.assert_not_called()


@pytest.mark.parametrize("kind", ["resolution", "resolution_version"])
def test_history_queries_only_currently_visible_versions(events, monkeypatch, kind):
    resolution, allowed, hidden = uuid4(), uuid4(), uuid4()
    actor, db, filters = Actor(uuid4(), "Pregrado"), object(), AuditFilter()
    monkeypatch.setattr(
        repository, "resolution_for_version", Mock(return_value=resolution)
    )
    monkeypatch.setattr(repository, "lock_scope_object", Mock(return_value=True))
    assignments = Mock()
    monkeypatch.setattr(repository, "lock_assignments", assignments)
    monkeypatch.setattr(
        service.records,
        "resolution_detail",
        Mock(return_value=SimpleNamespace(versions=[SimpleNamespace(id=allowed)])),
    )

    if kind == "resolution":
        service.object_history(db, actor, kind, resolution, filters)
        events.assert_called_once_with(
            db, filters, {"resolution": [resolution], "resolution_version": [allowed]}
        )
    else:
        with pytest.raises(NotFound):
            service.object_history(db, actor, kind, hidden, filters)
        events.assert_not_called()
        service.object_history(db, actor, kind, allowed, filters)
        events.assert_called_once_with(db, filters, {kind: [allowed]})
    assignments.assert_called_with(db, resolution, actor.id)


def test_unlinked_version_is_hidden_before_querying_history(events, monkeypatch):
    monkeypatch.setattr(repository, "resolution_for_version", Mock(return_value=None))
    with pytest.raises(NotFound):
        service.object_history(
            object(),
            Actor(uuid4(), "Dirección"),
            "resolution_version",
            uuid4(),
            AuditFilter(),
        )
    events.assert_not_called()


@pytest.mark.parametrize(
    ("kind", "module", "name"),
    [
        ("task", service, "visible_task"),
        ("classification_request", service.records, "request_detail"),
        ("resolution", service.records, "resolution_detail"),
    ],
)
def test_denial_from_current_object_policy_prevents_event_query(
    events, monkeypatch, kind, module, name
):
    check_access = Mock(side_effect=NotFound())
    monkeypatch.setattr(module, name, check_access)
    monkeypatch.setattr(repository, "lock_scope_object", Mock(return_value=True))
    actor, db, object_id = Actor(uuid4(), "ACADE"), object(), uuid4()
    with pytest.raises(NotFound):
        service.object_history(db, actor, kind, object_id, AuditFilter())
    check_access.assert_called_once()
    if kind == "task":
        check_access.assert_called_once_with(db, actor, object_id, lock=True)
    events.assert_not_called()


def test_projection_preserves_local_provenance_but_hides_nonpublic_fields():
    assert public_changes(
        "account.bootstrap", {"source": "local_cli", "password": "private"}
    ) == {"source": "local_cli"}
    assert public_changes("unknown.action", {"source": "private"}) == {}


def test_projection_restricts_revision_diffs_and_nested_tags():
    changes = {
        "revision": 2,
        "fields": {
            "summary": {"before": "old", "after": {"unexpected": "private"}},
            "tags": {
                "before": [],
                "after": [
                    {"id": "tag", "name": "Demo", "unexpected": "private"},
                    {"id": 2, "name": "invalid"},
                    {"id": "invalid", "name": None},
                    "invalid",
                ],
            },
            "unexpected": {"before": None, "after": "private"},
            "state": ["malformed"],
        },
    }
    assert public_changes("resolution_version.edited", changes) == {
        "revision": 2,
        "fields": {
            "summary": {"before": "old", "after": None},
            "tags": {"before": [], "after": [{"id": "tag", "name": "Demo"}]},
        },
    }


def test_http_audit_maps_parameters_and_does_not_cache_authorized_history(
    events, monkeypatch
):
    account = Actor(uuid4(), "Dirección")
    db, object_id, moment = object(), uuid4(), datetime.now(UTC)
    engine = SimpleNamespace(begin=lambda: nullcontext(db))
    monkeypatch.setattr(api, "load_active_actor", Mock(return_value=account))
    monkeypatch.setattr(repository, "lock_scope_object", Mock(return_value=True))
    response = Response()
    authorize = Mock(return_value=account.id)

    api.audit(
        response,
        engine,
        authorize,
        account.id,
        "cdh_session",
        object_id,
        moment,
        moment,
        10,
        1,
    )
    assert response.headers["Cache-Control"] == "no-store"
    events.assert_called_once_with(
        db, AuditFilter(account.id, "cdh_session", object_id, moment, moment, 10, 1)
    )
    assert authorize.call_count == 2

    events.reset_mock()
    response = Response()
    api.history("cdh_session", object_id, response, engine, authorize, 10, 1)
    assert response.headers["Cache-Control"] == "no-store"
    events.assert_called_once_with(
        db, AuditFilter(before=10, limit=1), {"cdh_session": [object_id]}
    )


def test_http_audit_rejects_a_missing_active_actor(events, monkeypatch):
    engine = SimpleNamespace(begin=lambda: nullcontext(object()))
    monkeypatch.setattr(api, "load_active_actor", Mock(return_value=None))
    with pytest.raises(NotAuthenticated):
        api.audit(Response(), engine, Mock(return_value=uuid4()))
    events.assert_not_called()


from contextlib import nullcontext
