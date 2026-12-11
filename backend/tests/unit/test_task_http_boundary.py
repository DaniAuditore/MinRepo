"""HTTP mapping of F04/F06 routes without PostgreSQL.

Added after the GREEN cycles to unit-test request parsing, status codes and
response shapes. Rules run in production services; only persistence is the
in-memory double. Real PostgreSQL behaviour lives in tests/integration.
"""

from collections.abc import Iterator
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.main import app
from app.tasks.api import tasks_transactor
from tests.unit.task_fakes import FakeTasksStore


class Client:
    def __init__(self, store: FakeTasksStore) -> None:
        self.store = store

    def call(
        self, account: UUID | None, method: str, url: str, **kwargs: Any
    ) -> Response:
        """Replace only the authenticated transactor; rules run in services.

        Without an account the real session dependency runs and answers 401.
        """
        if account is not None:
            app.dependency_overrides[tasks_transactor] = lambda: (
                lambda work: work(self.store, account)
            )
        try:
            with TestClient(app) as client:
                return client.request(method, url, **kwargs)
        finally:
            app.dependency_overrides.clear()


@pytest.fixture
def client() -> Iterator[Client]:
    yield Client(FakeTasksStore())


def body(assignee: UUID, object_id: UUID, **changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "operation_key": str(uuid4()),
        "title": "Completar ficha",
        "description": "Revisar campos del período",
        "priority": "alta",
        "assignee_id": str(assignee),
        "object_type": "version",
        "object_id": str(object_id),
    }
    data.update(changes)
    return data


def test_unauthenticated_requests_are_rejected(client: Client) -> None:
    assert client.call(None, "GET", "/api/tasks").status_code == 401


def test_create_replay_list_and_detail(client: Client) -> None:
    store = client.store
    f1, a1 = store.add("Funcionario"), store.add("ACADE")
    v25 = store.add_object("version", "baja")
    payload = body(a1, v25, due_date="2026-12-31")
    created = client.call(f1, "POST", "/api/tasks", json=payload)
    assert created.status_code == 201
    task = created.json()
    assert (task["status"], task["due_date"], task["assignee_role"]) == (
        "En curso",
        "2026-12-31",
        "ACADE",
    )
    assert "sensitivity" not in task
    assert client.call(f1, "POST", "/api/tasks", json=payload).status_code == 200
    listed = client.call(a1, "GET", "/api/tasks").json()
    assert [t["id"] for t in listed] == [task["id"]]
    detail = client.call(f1, "GET", f"/api/tasks/{task['id']}").json()
    assert detail["assignments"][0]["assigned_by"] == str(f1)
    assert detail["status_changes"][0]["to_status"] == "En curso"
    assert detail["progress"] == []


def test_errors_map_to_status_codes(client: Client) -> None:
    store = client.store
    f1, f2, a1 = store.add("Funcionario"), store.add("Funcionario"), store.add("ACADE")
    v25 = store.add_object("version", "baja")
    invalid = client.call(f1, "POST", "/api/tasks", json=body(a1, v25, title=" "))
    assert invalid.status_code == 422
    assert invalid.json()["detail"]["fields"] == {"title": "El título es obligatorio"}
    assert client.call(f1, "POST", "/api/tasks", json=body(f2, v25)).status_code == 403
    assert client.call(f1, "GET", f"/api/tasks/{uuid4()}").status_code == 404


def test_progress_review_and_close_routes(client: Client) -> None:
    store = client.store
    f1, a1 = store.add("Funcionario"), store.add("ACADE")
    v25 = store.add_object("version", "baja")
    t_a = client.call(f1, "POST", "/api/tasks", json=body(a1, v25)).json()["id"]
    url = f"/api/tasks/{t_a}"
    progress = client.call(
        a1, "POST", f"{url}/progress", json={"expected_revision": 1, "note": "Avance"}
    )
    assert progress.json()["revision"] == 2
    stale = client.call(
        a1, "POST", f"{url}/progress", json={"expected_revision": 1, "note": "Otra"}
    )
    assert stale.status_code == 409
    reported = client.call(
        a1, "POST", f"{url}/completion-report", json={"expected_revision": 2}
    )
    assert reported.json()["status"] == "Pendiente de revisión"
    approved = client.call(
        f1,
        "POST",
        f"{url}/review",
        json={"expected_revision": 3, "decision": "aprobar"},
    )
    assert approved.json()["status"] == "Completada"

    t_f = client.call(f1, "POST", "/api/tasks", json=body(f1, v25)).json()["id"]
    closed = client.call(
        f1, "POST", f"/api/tasks/{t_f}/close", json={"expected_revision": 1}
    )
    assert closed.json()["status"] == "Completada"
