"""HTTP mapping of F02/F03 routes without PostgreSQL.

Added after the GREEN cycles to unit-test request parsing, status codes and
response shapes. Rules still run in production services; only persistence is
the in-memory double. Real PostgreSQL behaviour lives in tests/integration.
"""

from collections.abc import Callable, Iterator
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.cdh_sessions.api import session_transactor
from app.core.actor import current_account_id
from app.main import app
from app.records.api import records_transactor
from tests.unit.fakes import FakeRecordsStore, FakeSessionStore


class Client:
    def __init__(self, sessions: FakeSessionStore, records: FakeRecordsStore) -> None:
        self.sessions, self.records = sessions, records
        self.account: UUID | None = None

    def as_(self, account: UUID | None) -> "Client":
        self.account = account
        return self

    def call(self, method: str, url: str, **kwargs: Any):  # type: ignore[no-untyped-def]
        def run(store: object) -> Callable[[Callable[[Any], Any]], Any]:
            return lambda work: work(store)

        app.dependency_overrides[session_transactor] = lambda: run(self.sessions)
        app.dependency_overrides[records_transactor] = lambda: run(self.records)
        if self.account is not None:
            account = self.account
            app.dependency_overrides[current_account_id] = lambda: account
        try:
            with TestClient(app) as client:
                return client.request(method, url, **kwargs)
        finally:
            app.dependency_overrides.clear()


@pytest.fixture
def client() -> Iterator[Client]:
    records = FakeRecordsStore()
    sessions = FakeSessionStore()
    sessions.actors, sessions.inactive = records.actors, records.inactive
    yield Client(sessions, records)


REQUEST = {
    "name": "Ensayo Salud",
    "item": "III",
    "context": "Seguimiento académico",
    "reference": "SIM/REF/1",
}


def test_session_routes_map_success_validation_and_denial(client: Client) -> None:
    f1, a1 = client.records.add("Funcionario"), client.records.add("ACADE")
    body = {
        "kind": "Extraordinaria",
        "number": 1,
        "year": 2026,
        "topic": "Ensayo",
        "date_status": "Por confirmar",
    }
    created = client.as_(f1).call("POST", "/api/cdh-sessions", json=body)
    assert created.status_code == 201 and created.json()["revision"] == 1
    session_id = created.json()["id"]
    listed = client.as_(a1).call("GET", "/api/cdh-sessions", params={"year": 2026})
    assert [s["id"] for s in listed.json()] == [session_id]
    updated = client.as_(f1).call(
        "PUT",
        f"/api/cdh-sessions/{session_id}",
        json={**body, "topic": "Nuevo", "expected_revision": 1},
    )
    assert updated.status_code == 200 and updated.json()["topic"] == "Nuevo"
    invalid = client.as_(f1).call(
        "POST", "/api/cdh-sessions", json={**body, "topic": ""}
    )
    assert invalid.status_code == 422
    assert invalid.json()["detail"]["fields"] == {
        "topic": "El tema es obligatorio en una sesión extraordinaria"
    }
    assert (
        client.as_(a1).call("POST", "/api/cdh-sessions", json=body).status_code == 403
    )
    year_out_of_range = client.as_(f1).call("GET", "/api/cdh-sessions?year=1800")
    assert year_out_of_range.status_code == 422


def test_unauthenticated_requests_are_rejected_without_override(client: Client) -> None:
    response = client.as_(None).call("GET", "/api/resolutions")
    assert response.status_code == 401
    assert response.json() == {"detail": {"message": "Autenticación requerida"}}


def test_request_routes_cover_submit_replay_detail_correct_and_decide(
    client: Client,
) -> None:
    f1, d1 = client.records.add("Funcionario"), client.records.add("Dirección")
    s25 = client.records.add_session(2025)
    body = {"operation_key": str(uuid4()), **REQUEST}
    first = client.as_(f1).call("POST", "/api/classification-requests", json=body)
    again = client.as_(f1).call("POST", "/api/classification-requests", json=body)
    assert (first.status_code, again.status_code) == (201, 200)
    q1 = first.json()["id"]
    assert [
        r["id"]
        for r in client.as_(d1).call("GET", "/api/classification-requests").json()
    ] == [q1]

    returned = client.as_(d1).call(
        "POST",
        f"/api/classification-requests/{q1}/decision",
        json={
            "decision": "devolver",
            "expected_revision": 1,
            "observation": "Completar",
        },
    )
    assert returned.json()["request"]["status"] == "Devuelta"
    corrected = client.as_(f1).call(
        "PUT",
        f"/api/classification-requests/{q1}",
        json={**REQUEST, "reference": "SIM/REF/3", "expected_revision": 1},
    )
    assert corrected.json()["revision"] == 2
    detail = client.as_(f1).call("GET", f"/api/classification-requests/{q1}").json()
    assert [r["reference"] for r in detail["revisions"]] == ["SIM/REF/1", "SIM/REF/3"]
    assert detail["decisions"][0]["observation"] == "Completar"

    approved = client.as_(d1).call(
        "POST",
        f"/api/classification-requests/{q1}/decision",
        json={
            "decision": "aprobar",
            "expected_revision": 2,
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(s25),
        },
    )
    assert approved.status_code == 200
    assert approved.json()["replayed"] is False and approved.json()["version_id"]


def test_resolution_routes_cover_create_list_detail_and_periods(client: Client) -> None:
    d1, f1 = client.records.add("Dirección"), client.records.add("Funcionario")
    s25, s24 = client.records.add_session(2025), client.records.add_session(2024)
    body = {
        "operation_key": str(uuid4()),
        **REQUEST,
        "sensitivity": "media",
        "year": 2025,
        "session_id": str(s25),
    }
    created = client.as_(d1).call("POST", "/api/resolutions", json=body)
    replay = client.as_(d1).call("POST", "/api/resolutions", json=body)
    assert (created.status_code, replay.status_code) == (201, 200)
    resolution = created.json()
    assert resolution["versions"][0]["session_label"] == "Ordinaria 01/2025"
    assert [r["id"] for r in client.as_(f1).call("GET", "/api/resolutions").json()] == [
        resolution["id"]
    ]
    assert (
        client.as_(f1).call("GET", f"/api/resolutions/{resolution['id']}").status_code
        == 200
    )
    added = client.as_(f1).call(
        "POST",
        f"/api/resolutions/{resolution['id']}/versions",
        json={"year": 2024, "session_id": str(s24)},
    )
    assert added.status_code == 201 and added.json()["year"] == 2024
    duplicate = client.as_(f1).call(
        "POST",
        f"/api/resolutions/{resolution['id']}/versions",
        json={"year": 2024, "session_id": str(s24)},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["message"] == (
        "Ya existe una versión para esa resolución, año y sesión"
    )
