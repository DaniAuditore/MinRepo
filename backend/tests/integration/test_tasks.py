from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.identity_support import (
    MUTATION,
    ORIGIN,
    bootstrap,
    browser,
    create_account,
    identity_db,
    login,
)
from tests.support.database import count, seed_sessions
from tests.support.records import REQUEST

__all__ = ["browser", "identity_db"]


@pytest.fixture
def task_context(identity_db, browser):
    director = bootstrap(identity_db)
    session = seed_sessions(identity_db, director.id)["S25"]
    assert login(browser, "D1").status_code == 200
    accounts = {}
    for identifier, role in (
        ("F1", "Funcionario"),
        ("F2", "Funcionario"),
        ("A1", "ACADE"),
        ("P1", "Pregrado"),
    ):
        created = create_account(browser, identifier, role)
        assert created.status_code == 201
        accounts[identifier] = created.json()["id"]
    result = browser.post(
        "/api/resolutions",
        headers=MUTATION,
        json={
            **REQUEST,
            "operation_key": str(uuid4()),
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(session),
        },
    )
    assert result.status_code == 201
    resolution = result.json()
    return (
        accounts,
        resolution,
        {
            "operation_key": str(uuid4()),
            "title": "Completar ficha",
            "description": "Revisar campos",
            "priority": "alta",
            "assignee_id": accounts["A1"],
            "version_id": resolution["versions"][0]["id"],
        },
    )


def test_assignment_progress_and_scope(identity_db, task_context):
    accounts, _, data = task_context
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as intern,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(intern, "A1").status_code == 200
        for changes, status in [
            ({"title": ""}, 422),
            ({"assignee_id": accounts["F2"]}, 403),
            ({"resolution_id": str(uuid4())}, 422),
            ({"version_id": str(uuid4())}, 404),
        ]:
            assert (
                staff.post(
                    "/api/tasks", json={**data, **changes}, headers=MUTATION
                ).status_code
                == status
            )
        assert intern.post("/api/tasks", json=data, headers=MUTATION).status_code == 403
        assert count(identity_db, "task") == 0
        assigned = staff.post("/api/tasks", json=data, headers=MUTATION)
        assert assigned.status_code == 201
        assert assigned.json()["state"] == "En curso"
        assert assigned.json()["supervisor_id"] == accounts["F1"]
        assert staff.post("/api/tasks", json=data, headers=MUTATION).status_code == 200
        assert count(identity_db, "task") == 1
        task_id = assigned.json()["id"]
        progress = {"note": "Revisé nomenclatura"}
        assert (
            intern.post(
                f"/api/tasks/{task_id}/progress", json=progress, headers=MUTATION
            ).status_code
            == 201
        )
        history = staff.get(f"/api/tasks/{task_id}").json()["history"]
        assert [event["action"] for event in history] == [
            "task.assign",
            "task.progress",
        ]
        assert history[1]["actor_id"] == accounts["A1"]
        assert history[1]["reason"] == progress["note"]
        assert login(staff, "F2").status_code == 200
        assert staff.get(f"/api/tasks/{task_id}").status_code == 404
        mine = staff.post(
            "/api/tasks",
            headers=MUTATION,
            json={
                **data,
                "operation_key": str(uuid4()),
                "assignee_id": accounts["F2"],
            },
        )
        assert mine.status_code == 201
        assert mine.json()["assignee_id"] == accounts["F2"]


def test_pregrado_visibility_is_scoped_and_deactivation_suspends_open_work(
    identity_db, browser, task_context
):
    accounts, resolution, data = task_context
    with TestClient(app, base_url=ORIGIN) as intern:
        assert login(intern, "P1").status_code == 200
        path = f"/api/resolutions/{resolution['id']}"
        assert intern.get(path).status_code == 404
        assigned = browser.post(
            "/api/tasks",
            headers=MUTATION,
            json={
                **data,
                "assignee_id": accounts["P1"],
                "supervisor_id": accounts["F1"],
            },
        )
        assert assigned.status_code == 201
        assert intern.get(path).status_code == 200
        task_id = assigned.json()["id"]
        assert (
            intern.post(
                f"/api/tasks/{task_id}/progress",
                headers=MUTATION,
                json={"note": "Avance"},
            ).status_code
            == 201
        )
        assert (
            browser.post(
                f"/api/accounts/{accounts['P1']}/deactivate", headers=MUTATION
            ).status_code
            == 200
        )
        assert intern.get(path).status_code == 401
        detail = browser.get(f"/api/tasks/{task_id}").json()
        assert detail["task"]["state"] == "Suspendida"
        assert [item["action"] for item in detail["history"]] == [
            "task.assign",
            "task.progress",
            "task.suspend",
        ]
