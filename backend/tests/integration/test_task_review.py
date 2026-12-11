from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import MUTATION, ORIGIN, browser, identity_db, login
from tests.integration.test_tasks import task_context

__all__ = ["browser", "identity_db", "task_context"]


def review(client, task, decision, note=None):
    return client.post(
        f"/api/tasks/{task}/review",
        headers=MUTATION,
        json={"decision": decision, "note": note},
    )


def finish(client, task):
    return client.post(
        f"/api/tasks/{task}/finish",
        headers=MUTATION,
        json={"note": "Trabajo terminado"},
    )


def new_task(client, assignment, assignee=None):
    data = {**assignment, "operation_key": str(uuid4())}
    if assignee is not None:
        data["assignee_id"] = assignee
    result = client.post("/api/tasks", headers=MUTATION, json=data)
    assert result.status_code == 201
    return result.json()["id"]


def test_practitioner_reports_supervisor_returns_and_closes(identity_db, task_context):
    _, _, assignment = task_context
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as intern,
        TestClient(app, base_url=ORIGIN) as other,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(intern, "A1").status_code == 200
        assert login(other, "F2").status_code == 200
        task = new_task(staff, assignment)
        assert review(intern, task, "approve").status_code == 403
        assert intern.get(f"/api/tasks/{task}").json()["task"]["state"] == "En curso"
        assert (
            intern.post(
                f"/api/tasks/{task}/progress",
                headers={**MUTATION, "Idempotency-Key": str(uuid4())},
                json={"note": "Trabajo previo"},
            ).status_code
            == 201
        )
        assert finish(intern, task).json()["state"] == "Pendiente de revisión"
        assert review(other, task, "approve").status_code == 404
        assert review(staff, task, "return", " ").status_code == 422
        assert (
            staff.get(f"/api/tasks/{task}").json()["task"]["state"]
            == "Pendiente de revisión"
        )
        assert (
            review(staff, task, "return", "Completar resumen").json()["state"]
            == "En curso"
        )
        assert finish(intern, task).status_code == 200
        assert review(staff, task, "approve").json()["state"] == "Completada"
        events = staff.get(f"/api/tasks/{task}").json()["history"]
        assert [(event["actor"], event["action"]) for event in events] == [
            ("F1", "task.assign"),
            ("A1", "task.progress"),
            ("A1", "task.finish"),
            ("F1", "task.return"),
            ("A1", "task.finish"),
            ("F1", "task.close"),
        ]
        assert events[3]["reason"] == "Completar resumen"
    with identity_db.connect() as db:
        assert (
            db.execute(
                text("SELECT work_state FROM resolution_version WHERE id=:id"),
                {"id": assignment["version_id"]},
            ).scalar_one()
            == "Editable"
        )
        assert (
            db.execute(text("SELECT count(*) FROM version_revision")).scalar_one() == 1
        )


def test_staff_and_direction_can_close_their_own_task(
    identity_db, browser, task_context
):
    accounts, _, assignment = task_context
    director = browser.get("/api/auth/me").json()["id"]
    assert (
        review(browser, new_task(browser, assignment, director), "approve").json()[
            "state"
        ]
        == "Completada"
    )
    assert login(browser, "F1").status_code == 200
    task = new_task(browser, assignment, accounts["F1"])
    assert review(browser, task, "approve").json()["state"] == "Completada"
    history = browser.get(f"/api/tasks/{task}").json()["history"]
    assert [(event["actor"], event["action"]) for event in history] == [
        ("F1", "task.assign"),
        ("F1", "task.close"),
    ]
    with identity_db.connect() as db:
        assert (
            db.execute(
                text("SELECT work_state FROM resolution_version WHERE id=:id"),
                {"id": assignment["version_id"]},
            ).scalar_one()
            == "Editable"
        )
