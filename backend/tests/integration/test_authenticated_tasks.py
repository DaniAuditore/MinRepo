"""CU-18/CU-19 through F01's real browser boundary (ADR 007).

No dependency is replaced: accounts log in with a session cookie, mutations
carry the exact Origin and the non-simple header, and the business operation
authenticates inside its own transaction. Added after the F01 integration to
verify the CP-18/CP-19 flow end to end; it is not a TDD cycle.
"""

from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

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

__all__ = ["browser", "identity_db"]


def _rb_v25(director, sessions) -> str:
    created = director.post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": "Ensayo Agua",
            "item": "III",
            "context": "Seguimiento académico del agua",
            "reference": "SIM/REF/RB",
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(sessions["S25"]),
        },
        headers=MUTATION,
    )
    assert created.status_code == 201, created.text
    return created.json()["versions"][0]["id"]


def _task(assignee: str, v25: str) -> dict:
    return {
        "operation_key": str(uuid4()),
        "title": "Completar ficha",
        "description": "Revisar campos del período",
        "priority": "alta",
        "assignee_id": assignee,
        "object_type": "version",
        "object_id": v25,
    }


def test_authenticated_assignment_review_and_closure(identity_db, browser):
    director = bootstrap(identity_db)
    sessions = seed_sessions(identity_db, director.id)
    assert login(browser, "D1").status_code == 200
    accounts = {
        name: create_account(browser, name, role).json()["id"]
        for name, role in (
            ("F1", "Funcionario"),
            ("F2", "Funcionario"),
            ("A1", "ACADE"),
        )
    }
    v25 = _rb_v25(browser, sessions)
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as academic,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(academic, "A1").status_code == 200

        body = _task(accounts["A1"], v25)
        assert staff.post("/api/tasks", json=body).status_code == 403, (
            "missing CSRF header"
        )
        assert (
            staff.post(
                "/api/tasks", json=_task(accounts["F2"], v25), headers=MUTATION
            ).status_code
            == 403
        ), "CP-18-02"
        assert (
            academic.post("/api/tasks", json=body, headers=MUTATION).status_code == 403
        ), "CP-18-03"
        created = staff.post("/api/tasks", json=body, headers=MUTATION)
        assert created.status_code == 201, created.text
        task = created.json()
        path = f"/api/tasks/{task['id']}"
        assert task["created_by"] == accounts["F1"]

        progress = academic.post(
            f"{path}/progress",
            json={"expected_revision": 1, "note": "Ficha revisada"},
            headers=MUTATION,
        )
        assert progress.status_code == 200
        assert (
            academic.post(
                f"{path}/close", json={"expected_revision": 2}, headers=MUTATION
            ).status_code
            == 403
        ), "CP-19-02"
        reported = academic.post(
            f"{path}/completion-report", json={"expected_revision": 2}, headers=MUTATION
        )
        assert reported.json()["status"] == "Pendiente de revisión"
        approved = staff.post(
            f"{path}/review",
            json={"expected_revision": 3, "decision": "aprobar"},
            headers=MUTATION,
        )
        assert approved.status_code == 200
        assert approved.json()["status"] == "Completada"

        assert [t["id"] for t in academic.get("/api/tasks").json()] == [task["id"]]
        assert browser.get(path).status_code == 200

    with identity_db.connect() as connection:
        actors = (
            connection.execute(
                text(
                    "SELECT actor_id::text FROM audit_event WHERE object_type = 'task' "
                    "ORDER BY id"
                )
            )
            .scalars()
            .all()
        )
        state = connection.execute(
            text("SELECT work_state FROM resolution_version WHERE id = :id"),
            {"id": v25},
        ).scalar_one()
    assert actors == [accounts["F1"], accounts["A1"], accounts["A1"], accounts["F1"]]
    assert state == "Editable", "closing a task never certifies (RN-11)"


def test_logged_out_session_cannot_operate_tasks(identity_db, browser):
    bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    assert browser.get("/api/tasks").status_code == 200
    assert browser.post("/api/auth/logout", headers=MUTATION).status_code in (200, 204)
    assert browser.get("/api/tasks").status_code == 401
    assert count(identity_db, "task") == 0
