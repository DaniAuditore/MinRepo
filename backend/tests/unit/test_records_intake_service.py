"""CU-04/CU-05 orchestration with a persistence double.

CP-04-01..04 (SRS pp. 57-58), CP-05-01..06 (pp. 58-60), CT-02 (p. 81).
"""

from dataclasses import replace
from uuid import UUID, uuid4

import pytest

from app.core.errors import (
    Conflict,
    Forbidden,
    NotAuthenticated,
    NotFound,
    ValidationFailed,
)
from app.records.domain import DecisionInput, RequestInput
from app.records.service import (
    correct_request,
    decide_request,
    list_requests,
    request_detail,
    submit_request,
)
from tests.unit.fakes import FakeRecordsStore

CP_04_01 = RequestInput(
    name="Ensayo Salud",
    item="III",
    context="Seguimiento académico",
    reference="SIM/REF/1",
)


@pytest.fixture
def store() -> FakeRecordsStore:
    return FakeRecordsStore()


def pending(store: FakeRecordsStore, author: UUID) -> UUID:
    return submit_request(store, author, uuid4(), CP_04_01).request.id


def approve(year: int | None, session: UUID | None, revision: int = 1) -> DecisionInput:
    return DecisionInput(
        "aprobar", revision, sensitivity="baja", year=year, session_id=session
    )


def test_cp_04_01_funcionario_submits_without_creating_resolution(
    store: FakeRecordsStore,
) -> None:
    f1 = store.add("Funcionario")
    submitted = submit_request(store, f1, uuid4(), CP_04_01)
    assert submitted.request.status == "Pendiente" and not submitted.replayed
    assert submitted.request.author_id == f1
    assert not store.resolutions
    assert store.actions() == ["classification_request.submitted"]


def test_cp_04_02_incomplete_request_is_not_stored(store: FakeRecordsStore) -> None:
    f1 = store.add("Funcionario")
    with pytest.raises(ValidationFailed):
        submit_request(store, f1, uuid4(), replace(CP_04_01, reference=""))
    assert not store.requests and not store.audit


@pytest.mark.parametrize("role", ["ACADE", "Pregrado", "Dirección"])
def test_cp_04_03_only_funcionario_requests(store: FakeRecordsStore, role: str) -> None:
    actor = store.add(role)
    with pytest.raises(Forbidden):
        submit_request(store, actor, uuid4(), CP_04_01)
    assert not store.requests


def test_inactive_account_cannot_submit(store: FakeRecordsStore) -> None:
    x1 = store.add("Funcionario", active=False)
    with pytest.raises(NotAuthenticated):
        submit_request(store, x1, uuid4(), CP_04_01)


def test_retry_with_same_operation_key_does_not_duplicate(
    store: FakeRecordsStore,
) -> None:
    f1, f2 = store.add("Funcionario"), store.add("Funcionario")
    key = uuid4()
    first = submit_request(store, f1, key, CP_04_01)
    again = submit_request(store, f1, key, CP_04_01)
    assert again.replayed and again.request.id == first.request.id
    assert len(store.requests) == 1
    with pytest.raises(Conflict):
        submit_request(store, f1, key, replace(CP_04_01, name="Otro"))
    with pytest.raises(Conflict):
        submit_request(store, f2, key, CP_04_01)


def test_session_must_exist_and_match_year(store: FakeRecordsStore) -> None:
    f1 = store.add("Funcionario")
    s25 = store.add_session(2025)
    with pytest.raises(ValidationFailed) as error:
        submit_request(store, f1, uuid4(), replace(CP_04_01, session_id=uuid4()))
    assert set(error.value.fields) == {"session_id"}
    with pytest.raises(ValidationFailed) as error:
        submit_request(store, f1, uuid4(), replace(CP_04_01, year=2024, session_id=s25))
    assert set(error.value.fields) == {"year"}
    derived = submit_request(store, f1, uuid4(), replace(CP_04_01, session_id=s25))
    assert derived.request.year == 2025


def test_cp_04_04_author_corrects_returned_request_keeping_identity(
    store: FakeRecordsStore,
) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    decide_request(
        store, d1, q1, DecisionInput("devolver", 1, "Referencia insuficiente")
    )
    corrected = correct_request(
        store, f1, q1, 1, replace(CP_04_01, reference="SIM/REF/3")
    )
    assert (corrected.id, corrected.status, corrected.revision) == (q1, "Pendiente", 2)
    assert corrected.reference == "SIM/REF/3"
    assert not store.resolutions
    with pytest.raises(Conflict):  # pending revision cannot be edited again
        correct_request(store, f1, q1, 2, replace(CP_04_01, reference="SIM/REF/4"))
    detail = request_detail(store, f1, q1)
    assert [r.reference for r in detail.revisions] == ["SIM/REF/1", "SIM/REF/3"]
    assert [d.decision for d in detail.decisions] == ["Devuelta"]
    assert store.actions()[-1] == "classification_request.resubmitted"


def test_pending_request_cannot_be_modified(store: FakeRecordsStore) -> None:
    f1 = store.add("Funcionario")
    q1 = pending(store, f1)
    with pytest.raises(Conflict):
        correct_request(store, f1, q1, 1, replace(CP_04_01, reference="SIM/REF/3"))
    assert store.requests[q1].reference == "SIM/REF/1"


def test_only_author_corrects_and_with_current_revision(
    store: FakeRecordsStore,
) -> None:
    f1, f2, d1 = (
        store.add("Funcionario"),
        store.add("Funcionario"),
        store.add("Dirección"),
    )
    q1 = pending(store, f1)
    decide_request(store, d1, q1, DecisionInput("devolver", 1, "Completar referencia"))
    with pytest.raises(NotFound):
        correct_request(store, f2, q1, 1, CP_04_01)
    with pytest.raises(Forbidden):
        correct_request(store, d1, q1, 1, CP_04_01)
    with pytest.raises(Conflict):
        correct_request(store, f1, q1, 7, CP_04_01)
    with pytest.raises(ValidationFailed):
        correct_request(store, f1, q1, 1, replace(CP_04_01, context=""))
    with pytest.raises(NotFound):
        correct_request(store, f1, uuid4(), 1, CP_04_01)


def test_cp_05_01_approval_creates_resolution_and_editable_version(
    store: FakeRecordsStore,
) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    s25 = store.add_session(2025)
    q1 = pending(store, f1)
    result = decide_request(store, d1, q1, approve(2025, s25))
    assert result.request.status == "Aprobada" and not result.replayed
    [resolution] = store.resolutions.values()
    assert result.resolution_id == resolution.id
    assert resolution.request_id == q1 and resolution.sensitivity == "baja"
    assert [(v.year, v.session_id, v.work_state) for v in resolution.versions] == [
        (2025, s25, "Editable")
    ]
    assert result.version_id == resolution.versions[0].id
    assert store.actions()[-3:] == [
        "classification_request.approved",
        "resolution.created",
        "resolution_version.created",
    ]


def test_ct_02_repeated_approval_returns_existing_result(
    store: FakeRecordsStore,
) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    s25 = store.add_session(2025)
    q1 = pending(store, f1)
    first = decide_request(store, d1, q1, approve(2025, s25))
    again = decide_request(store, d1, q1, approve(2025, s25))
    assert again.replayed
    assert (again.resolution_id, again.version_id) == (
        first.resolution_id,
        first.version_id,
    )
    assert len(store.resolutions) == 1
    with pytest.raises(Conflict):
        decide_request(store, d1, q1, DecisionInput("rechazar", 1, "Tarde"))
    with pytest.raises(Conflict):
        decide_request(store, d1, q1, replace(approve(2025, s25), sensitivity="alta"))
    assert len(store.decisions[q1]) == 1


def test_approval_uses_year_and_session_from_request(store: FakeRecordsStore) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    s25 = store.add_session(2025)
    q1 = submit_request(
        store, f1, uuid4(), replace(CP_04_01, session_id=s25)
    ).request.id
    result = decide_request(store, d1, q1, approve(None, None))
    assert result.request.status == "Aprobada"


def test_cp_05_02_return_without_observation_keeps_pending(
    store: FakeRecordsStore,
) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    with pytest.raises(ValidationFailed):
        decide_request(store, d1, q1, DecisionInput("devolver", 1, ""))
    assert store.requests[q1].status == "Pendiente"
    assert not store.resolutions and not store.decisions


def test_cp_05_03_funcionario_cannot_decide(store: FakeRecordsStore) -> None:
    f1 = store.add("Funcionario")
    s25 = store.add_session(2025)
    q1 = pending(store, f1)
    with pytest.raises(Forbidden):
        decide_request(store, f1, q1, approve(2025, s25))
    assert store.requests[q1].status == "Pendiente" and not store.resolutions


def test_cp_05_04_return_with_observation(store: FakeRecordsStore) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    result = decide_request(
        store, d1, q1, DecisionInput("devolver", 1, "Completar referencia")
    )
    assert result.request.status == "Devuelta" and result.resolution_id is None
    assert store.decisions[q1][0].observation == "Completar referencia"
    assert store.audit[-1][1].reason == "Completar referencia"
    assert not store.resolutions


def test_cp_05_05_reject_with_observation_is_final(store: FakeRecordsStore) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    reason = "Fuera del alcance del repositorio"
    result = decide_request(store, d1, q1, DecisionInput("rechazar", 1, reason))
    assert result.request.status == "Rechazada" and not store.resolutions
    with pytest.raises(Conflict):
        correct_request(store, f1, q1, 1, CP_04_01)
    assert store.actions()[-1] == "classification_request.rejected"


def test_cp_05_06_approval_requires_session(store: FakeRecordsStore) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    with pytest.raises(ValidationFailed) as error:
        decide_request(store, d1, q1, approve(2025, None))
    assert set(error.value.fields) == {"session_id"}
    assert store.requests[q1].status == "Pendiente" and not store.resolutions


def test_approval_reports_every_missing_classification_fact(
    store: FakeRecordsStore,
) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    q1 = pending(store, f1)
    with pytest.raises(ValidationFailed) as error:
        decide_request(store, d1, q1, DecisionInput("aprobar", 1))
    assert set(error.value.fields) == {"sensitivity", "year", "session_id"}


def test_stale_or_absent_request_is_not_decided(store: FakeRecordsStore) -> None:
    f1, d1 = store.add("Funcionario"), store.add("Dirección")
    s25 = store.add_session(2025)
    q1 = pending(store, f1)
    with pytest.raises(Conflict):
        decide_request(store, d1, q1, approve(2025, s25, revision=2))
    with pytest.raises(NotFound):
        decide_request(store, d1, uuid4(), approve(2025, s25))
    decide_request(store, d1, q1, DecisionInput("devolver", 1, "Completar referencia"))
    with pytest.raises(Conflict):  # returned: awaits the author's correction
        decide_request(store, d1, q1, approve(2025, s25))


def test_request_visibility(store: FakeRecordsStore) -> None:
    f1, f2 = store.add("Funcionario"), store.add("Funcionario")
    d1, a1 = store.add("Dirección"), store.add("ACADE")
    q1 = pending(store, f1)
    pending(store, f2)
    assert [r.id for r in list_requests(store, f1)] == [q1]
    assert len(list_requests(store, d1)) == 2
    with pytest.raises(Forbidden):
        list_requests(store, a1)
    assert request_detail(store, d1, q1).request.id == q1
    for outsider in (f2, a1):
        with pytest.raises(NotFound):
            request_detail(store, outsider, q1)
