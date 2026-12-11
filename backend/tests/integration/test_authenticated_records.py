from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from time import monotonic, sleep
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import (
    COOKIE,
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


def test_authenticated_intake_and_periods(identity_db, browser):
    director = bootstrap(identity_db)
    sessions = seed_sessions(identity_db, director.id)
    assert login(browser, "D1").status_code == 200
    assert create_account(browser, "F1", "Funcionario").status_code == 201
    assert create_account(browser, "A1", "ACADE").status_code == 201
    with (
        TestClient(app, base_url=ORIGIN) as staff,
        TestClient(app, base_url=ORIGIN) as academic,
    ):
        assert login(staff, "F1").status_code == 200
        assert login(academic, "A1").status_code == 200
        body = {**REQUEST, "operation_key": str(uuid4())}
        assert staff.post("/api/classification-requests", json=body).status_code == 403
        created = staff.post(
            "/api/classification-requests", json=body, headers=MUTATION
        )
        assert created.status_code == 201
        path = f"/api/classification-requests/{created.json()['id']}"
        decision = f"{path}/decision"
        returned = {
            "decision": "devolver",
            "expected_revision": 1,
            "observation": "Aclarar referencia",
        }
        assert staff.post(decision, json=returned, headers=MUTATION).status_code == 403
        assert (
            browser.post(decision, json=returned, headers=MUTATION).status_code == 200
        )
        correction = {**REQUEST, "reference": "SIM/REF/2", "expected_revision": 1}
        assert (
            staff.put(path, json=correction, headers=MUTATION).json()["revision"] == 2
        )
        period = {"year": 2025, "session_id": str(sessions["S25"])}
        approve = {
            "decision": "aprobar",
            "expected_revision": 2,
            "sensitivity": "alta",
            **period,
        }
        approved = browser.post(decision, json=approve, headers=MUTATION)
        assert approved.status_code == 200
        resolution = approved.json()["resolution_id"]
        replay = browser.post(decision, json=approve, headers=MUTATION).json()
        assert replay["replayed"] and replay["resolution_id"] == resolution
        assert staff.get(f"/api/resolutions/{resolution}").status_code == 200
        assert academic.get(f"/api/resolutions/{resolution}").status_code == 404
        direct_body = {**body, **period, "sensitivity": "baja"}
        assert (
            staff.post(
                "/api/resolutions", json=direct_body, headers=MUTATION
            ).status_code
            == 403
        )
        direct = browser.post("/api/resolutions", json=direct_body, headers=MUTATION)
        assert direct.status_code == 201
        version_path = f"/api/resolutions/{direct.json()['id']}/versions"
        next_period = {"year": 2024, "session_id": str(sessions["S24"])}
        assert (
            staff.post(version_path, json=next_period, headers=MUTATION).status_code
            == 201
        )
        assert (
            staff.post(version_path, json=next_period, headers=MUTATION).status_code
            == 409
        )
        assert staff.post("/api/auth/logout", headers=MUTATION).status_code == 204
        assert staff.get("/api/resolutions").status_code == 401
    assert count(identity_db, "resolution") == 2
    assert count(identity_db, "resolution_version") == 3
    assert count(identity_db, "audit_event", "object_type = 'resolution_version'") == 3


def test_expiry_during_business_lock_rolls_back_the_version(identity_db, browser):
    director = bootstrap(identity_db)
    sessions = seed_sessions(identity_db, director.id)
    assert login(browser, "D1").status_code == 200
    direct_body = {
        **REQUEST,
        "operation_key": str(uuid4()),
        "sensitivity": "baja",
        "year": 2025,
        "session_id": str(sessions["S25"]),
    }
    created = browser.post("/api/resolutions", json=direct_body, headers=MUTATION)
    assert created.status_code == 201
    resolution = created.json()["id"]
    digest = sha256(browser.cookies[COOKIE].encode()).digest()
    with identity_db.begin() as connection:
        expires = connection.execute(
            text("""UPDATE auth_session
            SET expires_at = clock_timestamp() + interval '3 seconds'
            WHERE digest = :digest RETURNING expires_at"""),
            {"digest": digest},
        ).scalar_one()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with identity_db.begin() as lock:
            lock.execute(
                text("SELECT id FROM resolution WHERE id = :id FOR UPDATE"),
                {"id": resolution},
            )
            queued = pool.submit(
                browser.post,
                f"/api/resolutions/{resolution}/versions",
                json={"year": 2024, "session_id": str(sessions["S24"])},
                headers=MUTATION,
            )
            deadline = monotonic() + 2
            while monotonic() < deadline and not queued.done():
                waiting = lock.execute(
                    text("""SELECT EXISTS (
                    SELECT 1 FROM pg_stat_activity WHERE pg_backend_pid() = ANY(pg_blocking_pids(pid))
                )""")
                ).scalar_one()
                if waiting:
                    break
                sleep(0.02)
            else:
                raise AssertionError(
                    "Version request never waited on the resolution lock"
                )
            lock.execute(text("SELECT pg_sleep_until(:expires)"), {"expires": expires})
        assert queued.result(timeout=5).status_code == 401
    assert count(identity_db, "resolution_version") == 1
    assert count(identity_db, "audit_event", "object_type = 'resolution_version'") == 1
