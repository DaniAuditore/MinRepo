from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import MUTATION, ORIGIN, browser, identity_db, login
from tests.integration.test_task_review import finish, new_task, review
from tests.integration.test_tasks import task_context
from tests.integration.test_version_work import save, work_path

__all__ = ["browser", "identity_db", "task_context"]


def test_global_filters_and_authorized_resolution_history(
    identity_db, browser, task_context
):
    accounts, resolution, assignment = task_context
    path = f"/api/history/resolution/{resolution['id']}"
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as academic,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(academic, "A1").status_code == 200
        new_task(staff, assignment, accounts["F1"])
        assert (
            save(
                staff, work_path(assignment), 1, summary="Cambio confirmado"
            ).status_code
            == 200
        )
        assert staff.get("/api/audit").status_code == 403
        assert staff.get("/api/audit", params={"limit": 0}).status_code in (403, 422)
        events = staff.get(path).json()["events"]
        assert any(event["action"] == "resolution_version.edited" for event in events)
        assert (
            academic.get(f"/api/history/resolution/{accounts['F2']}").status_code == 404
        )
        with identity_db.connect() as db:
            audit_row = db.execute(
                text("""SELECT id, occurred_at, changes FROM audit_event
                WHERE action = 'resolution_version.edited' AND object_id = :version"""),
                {"version": assignment["version_id"]},
            ).one()
        boundary = audit_row.occurred_at.isoformat()
        filtered = browser.get(
            "/api/audit",
            params={
                "actor_id": accounts["F1"],
                "object_id": assignment["version_id"],
                "object_type": "resolution_version",
                "from": boundary,
                "to": boundary,
            },
        )
        assert filtered.status_code == 200
        (event,) = filtered.json()["events"]
        assert event["id"] == audit_row.id
        assert event["actor"] == "F1"
        assert event["action"] == "resolution_version.edited"
        assert event["object_id"] == assignment["version_id"]
        assert event["changes"]["revision"] == 2
        assert event["changes"]["fields"]["summary"]["after"] == "Cambio confirmado"
        assert staff.delete(path, headers=MUTATION).status_code == 405
        with identity_db.connect() as db:
            assert (
                db.execute(
                    text(
                        "SELECT id, occurred_at, changes FROM audit_event WHERE id = :id"
                    ),
                    {"id": audit_row.id},
                ).one()
                == audit_row
            )
    first = browser.get("/api/audit", params={"limit": 1}).json()
    second = browser.get(
        "/api/audit", params={"limit": 1, "before": first["next_before"]}
    ).json()
    assert first["events"][0]["id"] > second["events"][0]["id"]


def test_assignment_loss_blocks_history_and_high_resolution_is_hidden(
    identity_db, browser, task_context
):
    accounts, resolution, assignment = task_context
    path = f"/api/history/resolution/{resolution['id']}"
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as intern,
        TestClient(app, base_url=ORIGIN) as academic,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(intern, "P1").status_code == 200
        assert login(academic, "A1").status_code == 200
        assert intern.get(path).status_code == 404
        task = new_task(staff, assignment, accounts["P1"])
        assert intern.get(path).status_code == 200
        assert finish(intern, task).status_code == 200
        assert review(staff, task, "approve").status_code == 200
        assert intern.get(path).status_code == 404
        with identity_db.begin() as db:
            db.execute(
                text("UPDATE resolution SET sensitivity='alta' WHERE id=:id"),
                {"id": resolution["id"]},
            )
        denied = academic.get(path)
        assert denied.status_code == 404
        assert (
            denied.json()
            == academic.get(f"/api/history/resolution/{accounts['F2']}").json()
        )
        assert staff.get(path).status_code == 200
        assert (
            browser.post(
                f"/api/accounts/{accounts['F1']}/deactivate", headers=MUTATION
            ).status_code
            == 200
        )
        assert staff.get(path).status_code == 401
