from uuid import uuid4

from fastapi.testclient import TestClient
from pytest_bdd import given, scenarios, then, when

from app.main import app
from tests.identity_support import MUTATION, ORIGIN, browser, identity_db, login
from tests.integration.test_tasks import task_context

__all__ = ["browser", "identity_db", "task_context"]

scenarios("../features/tasks.feature")


@given(
    "que F1 puede asignar una versión Editable de sensibilidad baja a A1",
    target_fixture="assignment",
)
def available_task(browser, task_context):
    _, _, data = task_context
    assert login(browser, "F1").status_code == 200
    return data


@when(
    "F1 intenta asignarla sin título y después completa los datos",
    target_fixture="task_id",
)
def assign_task(browser, assignment):
    assert (
        browser.post(
            "/api/tasks", headers=MUTATION, json={**assignment, "title": ""}
        ).status_code
        == 422
    )
    created = browser.post("/api/tasks", headers=MUTATION, json=assignment)
    assert created.status_code == 201
    return created.json()["id"]


@when("A1 informa un avance")
def report_progress(task_id):
    with TestClient(app, base_url=ORIGIN) as intern:
        assert login(intern, "A1").status_code == 200
        assert (
            intern.post(
                f"/api/tasks/{task_id}/progress",
                headers={**MUTATION, "Idempotency-Key": str(uuid4())},
                json={"note": "Campos revisados"},
            ).status_code
            == 201
        )


@then("F1 consulta la tarea en curso y el avance de A1")
def check_progress(browser, task_id, assignment):
    detail = browser.get(f"/api/tasks/{task_id}")
    assert detail.status_code == 200
    assert detail.json()["task"]["state"] == "En curso"
    progress = detail.json()["history"][-1]
    assert progress["actor_id"] == assignment["assignee_id"]
    assert progress["reason"] == "Campos revisados"
