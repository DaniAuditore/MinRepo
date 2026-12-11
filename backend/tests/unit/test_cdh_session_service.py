"""CU-16 orchestration: authorization before validation, audit, revisions."""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.cdh_sessions.domain import SessionInput
from app.cdh_sessions.service import calendar, register_session, update_session
from app.core.errors import (
    Conflict,
    Forbidden,
    NotAuthenticated,
    NotFound,
    ValidationFailed,
)
from tests.unit.fakes import FakeSessionStore

S26 = SessionInput(
    kind="Extraordinaria",
    number=1,
    year=2026,
    topic="Ensayo",
    date_status="Por confirmar",
)


@pytest.fixture
def store() -> FakeSessionStore:
    return FakeSessionStore()


def test_funcionario_registers_session_with_audit(store: FakeSessionStore) -> None:
    f1 = store.add("Funcionario")
    session = register_session(store, f1, S26)
    assert store.sessions[session.id] == session
    assert store.audit[0][0] == f1
    assert store.actions() == ["cdh_session.created"]
    assert store.audit[0][1].object_id == session.id


def test_cp_16_03_intern_is_denied_before_any_write(store: FakeSessionStore) -> None:
    a1 = store.add("ACADE")
    with pytest.raises(Forbidden):
        register_session(store, a1, S26)
    assert not store.sessions and not store.audit


def test_denial_precedes_validation(store: FakeSessionStore) -> None:
    p1 = store.add("Pregrado")
    with pytest.raises(Forbidden):
        register_session(store, p1, SessionInput())


def test_unknown_or_inactive_account_is_not_authenticated(
    store: FakeSessionStore,
) -> None:
    x1 = store.add("Funcionario", active=False)
    for account in (x1, uuid4()):
        with pytest.raises(NotAuthenticated):
            register_session(store, account, S26)
        with pytest.raises(NotAuthenticated):
            calendar(store, account, 2026)


def test_invalid_session_is_not_stored(store: FakeSessionStore) -> None:
    d1 = store.add("Dirección")
    with pytest.raises(ValidationFailed):
        register_session(store, d1, replace(S26, topic=None))
    assert not store.sessions and not store.audit


def test_duplicate_kind_number_year_is_a_conflict(store: FakeSessionStore) -> None:
    d1 = store.add("Dirección")
    register_session(store, d1, S26)
    with pytest.raises(Conflict):
        register_session(store, d1, replace(S26, topic="Otro"))
    assert len(store.sessions) == 1


def test_update_requires_expected_revision(store: FakeSessionStore) -> None:
    f1 = store.add("Funcionario")
    session = register_session(store, f1, S26)
    changed = replace(S26, topic="Ensayo actualizado")
    updated = update_session(store, f1, session.id, 1, changed)
    assert (updated.topic, updated.revision) == ("Ensayo actualizado", 2)
    with pytest.raises(Conflict):
        update_session(store, f1, session.id, 1, replace(S26, topic="Pisar"))
    assert store.sessions[session.id].topic == "Ensayo actualizado"
    assert store.actions() == ["cdh_session.created", "cdh_session.updated"]


def test_update_rejects_key_of_another_session(store: FakeSessionStore) -> None:
    f1 = store.add("Funcionario")
    register_session(store, f1, S26)
    other = register_session(store, f1, replace(S26, number=2))
    with pytest.raises(Conflict):
        update_session(store, f1, other.id, 1, S26)


def test_update_checks_permission_and_existence(store: FakeSessionStore) -> None:
    d1, a1 = store.add("Dirección"), store.add("ACADE")
    session = register_session(store, d1, S26)
    with pytest.raises(Forbidden):
        update_session(store, a1, session.id, 1, S26)
    with pytest.raises(NotFound):
        update_session(store, d1, uuid4(), 1, S26)


def test_calendar_is_readable_by_every_active_role(store: FakeSessionStore) -> None:
    d1, p1 = store.add("Dirección"), store.add("Pregrado")
    session = register_session(store, d1, S26)
    register_session(store, d1, replace(S26, year=2027))
    assert calendar(store, p1, 2026) == [session]
