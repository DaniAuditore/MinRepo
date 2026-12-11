"""CU-04/CU-05 through HTTP, service and real PostgreSQL.

CP-04-01..04 (SRS pp. 57-58), CP-05-01..06 (pp. 58-60), CT-02 (p. 81),
D.5 atomicity (p. 90).
"""

import threading
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from app.core.actor import current_account_id
from app.core.database import get_engine
from app.main import app
from app.records import service
from app.records.domain import DecisionInput
from app.records.repository import SqlRecordsStore
from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions

CP_04_01 = {
    "name": "Ensayo Salud",
    "item": "III",
    "context": "Seguimiento académico",
    "reference": "SIM/REF/1",
}


@pytest.fixture
def sessions(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, UUID]:
    return seed_sessions(db_engine, accounts["D1"])


def submit(engine: Engine, account: UUID, **changes: object) -> dict:
    response = ApiAs(engine, account).post(
        "/api/classification-requests",
        json={"operation_key": str(uuid4()), **CP_04_01, **changes},
    )
    assert response.status_code == 201, response.text
    return response.json()


def approval(session_id: UUID, revision: int = 1) -> dict:
    return {
        "decision": "aprobar",
        "expected_revision": revision,
        "sensitivity": "baja",
        "year": 2025,
        "session_id": str(session_id),
    }


def request_state(engine: Engine, request_id: str) -> tuple[str, int, str]:
    with engine.connect() as connection:
        return tuple(
            connection.execute(
                text(
                    "SELECT status, revision, reference FROM classification_request "
                    "WHERE id = :id"
                ),
                {"id": request_id},
            ).one()
        )


def test_cp_04_01_submit_request_without_creating_resolution(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    assert q1["status"] == "Pendiente" and q1["revision"] == 1
    assert q1["year"] is None and q1["session_id"] is None
    assert q1["author_id"] == str(accounts["F1"])
    assert count(db_engine, "resolution") == 0
    assert count(db_engine, "resolution_version") == 0
    listed = ApiAs(db_engine, accounts["D1"]).get("/api/classification-requests")
    assert [r["id"] for r in listed.json()] == [q1["id"]]
    assert audit_actions(db_engine, "classification_request") == [
        "classification_request.submitted"
    ]


def test_cp_04_02_missing_reference_is_reported_and_nothing_stored(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    response = ApiAs(db_engine, accounts["F1"]).post(
        "/api/classification-requests",
        json={"operation_key": str(uuid4()), **CP_04_01, "reference": ""},
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"reference"}
    assert count(db_engine, "classification_request") == 0


def test_cp_04_03_intern_cannot_request(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    for actor in ("A1", "P1"):
        response = ApiAs(db_engine, accounts[actor]).post(
            "/api/classification-requests",
            json={"operation_key": str(uuid4()), **CP_04_01},
        )
        assert response.status_code == 403
    assert count(db_engine, "classification_request") == 0


def test_lost_response_retry_with_same_key_is_not_duplicated(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    body = {"operation_key": str(uuid4()), **CP_04_01}
    f1 = ApiAs(db_engine, accounts["F1"])
    first = f1.post("/api/classification-requests", json=body)
    again = f1.post("/api/classification-requests", json=body)
    assert (first.status_code, again.status_code) == (201, 200)
    assert again.json()["id"] == first.json()["id"]
    assert count(db_engine, "classification_request") == 1


def test_cp_04_04_correct_returned_request_and_deny_pending_edit(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    f1 = ApiAs(db_engine, accounts["F1"])
    q1 = submit(db_engine, accounts["F1"])
    returned = ApiAs(db_engine, accounts["D1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json={
            "decision": "devolver",
            "expected_revision": 1,
            "observation": "Referencia insuficiente",
        },
    )
    assert returned.status_code == 200
    corrected = f1.put(
        f"/api/classification-requests/{q1['id']}",
        json={**CP_04_01, "reference": "SIM/REF/3", "expected_revision": 1},
    )
    assert corrected.status_code == 200
    assert (corrected.json()["id"], corrected.json()["status"]) == (
        q1["id"],
        "Pendiente",
    )
    again = f1.put(
        f"/api/classification-requests/{q1['id']}",
        json={**CP_04_01, "reference": "SIM/REF/4", "expected_revision": 2},
    )
    assert again.status_code == 409
    assert request_state(db_engine, q1["id"]) == ("Pendiente", 2, "SIM/REF/3")
    detail = f1.get(f"/api/classification-requests/{q1['id']}").json()
    assert [r["reference"] for r in detail["revisions"]] == ["SIM/REF/1", "SIM/REF/3"]
    assert detail["decisions"][0]["observation"] == "Referencia insuficiente"
    assert count(db_engine, "resolution") == 0


def test_cp_05_01_approve_creates_resolution_version_and_link_atomically(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    response = ApiAs(db_engine, accounts["D1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json=approval(sessions["S25"]),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["request"]["status"] == "Aprobada" and body["replayed"] is False
    with db_engine.connect() as connection:
        resolution = connection.execute(
            text("SELECT id, request_id, sensitivity, item FROM resolution")
        ).one()
        version = connection.execute(
            text(
                "SELECT id, resolution_id, year, session_id, work_state "
                "FROM resolution_version"
            )
        ).one()
        decision = connection.execute(
            text("SELECT decision, decided_by FROM classification_decision")
        ).one()
        revisions = connection.execute(
            text("SELECT number FROM version_revision WHERE version_id = :v"),
            {"v": version.id},
        ).scalars()
        assert list(revisions) == [1]
    assert str(resolution.id) == body["resolution_id"]
    assert (str(resolution.request_id), resolution.sensitivity, resolution.item) == (
        q1["id"],
        "baja",
        "III",
    )
    assert str(version.id) == body["version_id"]
    assert (version.resolution_id, version.year, version.session_id) == (
        resolution.id,
        2025,
        sessions["S25"],
    )
    assert version.work_state == "Editable"
    assert (decision.decision, decision.decided_by) == ("Aprobada", accounts["D1"])
    assert audit_actions(db_engine, "resolution") == ["resolution.created"]
    assert audit_actions(db_engine, "resolution_version") == [
        "resolution_version.created"
    ]


def test_ct_02_repeated_approval_returns_the_same_registration(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    d1 = ApiAs(db_engine, accounts["D1"])
    url = f"/api/classification-requests/{q1['id']}/decision"
    first = d1.post(url, json=approval(sessions["S25"])).json()
    again = d1.post(url, json=approval(sessions["S25"])).json()
    assert again["replayed"] is True
    assert (again["resolution_id"], again["version_id"]) == (
        first["resolution_id"],
        first["version_id"],
    )
    changes = {**approval(sessions["S25"]), "sensitivity": "alta"}
    assert d1.post(url, json=changes).status_code == 409
    changes = {**approval(sessions["S24"]), "year": 2024}
    assert d1.post(url, json=changes).status_code == 409
    assert count(db_engine, "resolution") == 1
    assert count(db_engine, "resolution_version") == 1
    assert count(db_engine, "classification_decision") == 1


def _waiting_on_lock(engine: Engine) -> bool:
    with engine.connect() as connection:
        return bool(
            connection.execute(
                text(
                    "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock' "
                    "AND datname = current_database()"
                )
            ).scalar_one()
        )


def test_ct_02_concurrent_approvals_create_one_resolution(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    """Two independent transactions: the second waits on the row lock, then replays."""
    q1 = UUID(submit(db_engine, accounts["F1"])["id"])
    data = DecisionInput(
        "aprobar", 1, sensitivity="baja", year=2025, session_id=sessions["S25"]
    )
    results: list[service.DecisionResult] = []
    errors: list[Exception] = []

    def second() -> None:
        try:
            with db_engine.begin() as connection:
                results.append(
                    service.decide_request(
                        SqlRecordsStore(connection), accounts["D2"], q1, data
                    )
                )
        except Exception as error:  # noqa: BLE001 - re-raised by the assertion below
            errors.append(error)

    with db_engine.connect() as connection:
        transaction = connection.begin()
        first = service.decide_request(
            SqlRecordsStore(connection), accounts["D1"], q1, data
        )
        worker = threading.Thread(target=second)
        worker.start()
        for _ in range(200):
            if _waiting_on_lock(db_engine):
                break
            threading.Event().wait(0.02)
        else:
            pytest.fail("second approval never waited on the request lock")
        transaction.commit()
    worker.join(timeout=10)
    assert not errors and len(results) == 1
    assert results[0].replayed and results[0].resolution_id == first.resolution_id
    assert count(db_engine, "resolution") == 1
    assert count(db_engine, "resolution_version") == 1
    assert count(db_engine, "classification_decision") == 1


def test_failure_before_commit_leaves_no_partial_registration(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    original = SqlRecordsStore.record

    def failing_record(self: SqlRecordsStore, actor_id: UUID, entry) -> None:  # type: ignore[no-untyped-def]
        if entry.action == "resolution_version.created":
            raise RuntimeError("simulated persistence failure")
        original(self, actor_id, entry)

    monkeypatch.setattr(SqlRecordsStore, "record", failing_record)
    app.dependency_overrides[get_engine] = lambda: db_engine
    app.dependency_overrides[current_account_id] = lambda: lambda _: accounts["D1"]
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            response = client.post(
                f"/api/classification-requests/{q1['id']}/decision",
                json=approval(sessions["S25"]),
            )
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 500
    assert request_state(db_engine, q1["id"])[0] == "Pendiente"
    assert count(db_engine, "resolution") == 0
    assert count(db_engine, "resolution_version") == 0
    assert count(db_engine, "classification_decision") == 0
    assert audit_actions(db_engine, "resolution") == []


def test_cp_05_02_return_without_observation_changes_nothing(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    response = ApiAs(db_engine, accounts["D1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json={"decision": "devolver", "expected_revision": 1, "observation": ""},
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"observation"}
    assert request_state(db_engine, q1["id"]) == ("Pendiente", 1, "SIM/REF/1")
    assert count(db_engine, "classification_decision") == 0


def test_cp_05_03_funcionario_cannot_approve(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    response = ApiAs(db_engine, accounts["F1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json=approval(sessions["S25"]),
    )
    assert response.status_code == 403
    assert request_state(db_engine, q1["id"])[0] == "Pendiente"
    assert count(db_engine, "resolution") == 0


def test_cp_05_04_and_05_return_and_reject_keep_reason_without_resolution(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    d1 = ApiAs(db_engine, accounts["D1"])
    returned = submit(db_engine, accounts["F1"])
    rejected = submit(db_engine, accounts["F1"], name="Ensayo Agua")
    for request, kind, reason, status in (
        (returned, "devolver", "Completar referencia", "Devuelta"),
        (rejected, "rechazar", "Fuera del alcance del repositorio", "Rechazada"),
    ):
        response = d1.post(
            f"/api/classification-requests/{request['id']}/decision",
            json={"decision": kind, "expected_revision": 1, "observation": reason},
        )
        assert response.status_code == 200
        assert response.json()["resolution_id"] is None
        assert request_state(db_engine, request["id"])[0] == status
        assert (
            count(
                db_engine,
                "audit_event",
                "object_id = :id AND reason = :reason",
                id=request["id"],
                reason=reason,
            )
            == 1
        )
    assert count(db_engine, "resolution") == 0


def test_cp_05_06_approval_without_session_is_rejected(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    response = ApiAs(db_engine, accounts["D1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json={
            "decision": "aprobar",
            "expected_revision": 1,
            "sensitivity": "baja",
            "year": 2025,
        },
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"session_id"}
    assert request_state(db_engine, q1["id"])[0] == "Pendiente"
    assert count(db_engine, "resolution") == 0


def test_request_detail_is_hidden_from_other_accounts(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    for outsider in ("F2", "A1"):
        response = ApiAs(db_engine, accounts[outsider]).get(
            f"/api/classification-requests/{q1['id']}"
        )
        assert response.status_code == 404
    assert ApiAs(db_engine, None).get("/api/classification-requests").status_code == 401


def test_database_rejects_two_resolutions_for_one_request(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    q1 = submit(db_engine, accounts["F1"])
    ApiAs(db_engine, accounts["D1"]).post(
        f"/api/classification-requests/{q1['id']}/decision",
        json=approval(sessions["S25"]),
    )
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO resolution (request_id, name, item, context, reference, "
                "sensitivity, created_by) SELECT id, name, item, context, reference, "
                "'baja', author_id FROM classification_request WHERE id = :id"
            ),
            {"id": q1["id"]},
        )
    assert count(db_engine, "resolution") == 1
