"""Synthetic setup through the same ASGI and database fixtures as the existing suite."""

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
from tests.support.database import seed_sessions
from tests.support.records import REQUEST

__all__ = ["browser", "identity_db"]


@pytest.fixture
def director(identity_db, browser):
    owner = bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    return owner.id


@pytest.fixture
def sessions(identity_db, director):
    return seed_sessions(identity_db, director)


@pytest.fixture
def staff(browser, director):
    assert create_account(browser, "F1", "Funcionario").status_code == 201
    with TestClient(app, base_url=ORIGIN) as client:
        assert login(client, "F1").status_code == 200
        yield client


@pytest.fixture
def pending(staff, sessions):
    response = staff.post(
        "/api/classification-requests",
        json={**REQUEST, "operation_key": str(uuid4())},
        headers=MUTATION,
    )
    assert response.status_code == 201
    assert response.json()["status"] == "Pendiente"
    return f"/api/classification-requests/{response.json()['id']}/decision", {
        "decision": "aprobar",
        "expected_revision": 1,
        "sensitivity": "alta",
        "year": 2025,
        "session_id": str(sessions["S25"]),
    }


@pytest.fixture
def resolution(browser, sessions):
    result = browser.post(
        "/api/resolutions",
        headers=MUTATION,
        json={
            **REQUEST,
            "operation_key": str(uuid4()),
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(sessions["S25"]),
        },
    )
    assert result.status_code == 201
    return result.json()


@pytest.fixture
def assigned(browser, staff, resolution):
    version = resolution["versions"][0]["id"]
    owner = staff.get("/api/auth/me").json()["id"]
    task = {
        "title": "Completar ficha",
        "description": "Revisar campos",
        "priority": "alta",
        "version_id": version,
        "assignee_id": owner,
        "operation_key": str(uuid4()),
    }
    created = browser.post("/api/tasks", headers=MUTATION, json=task)
    assert created.status_code == 201
    assert created.json()["state"] == "En curso"
    return task


@pytest.fixture
def failed_commit(identity_db):
    # nextval is nontransactional, so it can attest that the deferred trigger ran.
    with identity_db.begin() as db:
        db.exec_driver_sql("CREATE SEQUENCE session_commit_attempt")
        db.exec_driver_sql("""
            CREATE FUNCTION reject_session() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                PERFORM nextval('session_commit_attempt');
                RAISE EXCEPTION 'synthetic commit refusal';
            END
            $$
        """)
        db.exec_driver_sql("""
            CREATE CONSTRAINT TRIGGER deny_session AFTER INSERT ON auth_session
            DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION reject_session()
        """)
    try:
        yield
    finally:
        with identity_db.begin() as db:
            db.exec_driver_sql("DROP TRIGGER deny_session ON auth_session")
            db.exec_driver_sql("DROP FUNCTION reject_session()")
            db.exec_driver_sql("DROP SEQUENCE session_commit_attempt")
