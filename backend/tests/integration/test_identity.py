from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import (
    COOKIE,
    MUTATION,
    ORIGIN,
    PASSWORD,
    bootstrap,
    browser,
    create_account,
    identity_db,
    login,
)

__all__ = ["browser", "identity_db"]


def test_identity_routes_are_registered():
    with TestClient(app, base_url=ORIGIN) as client:
        assert client.get("/api/auth/me").status_code == 401
        assert client.get("/api/accounts").status_code == 401


def test_failed_session_commit_changes_neither_cookie_nor_server_state(identity_db):
    from tests.support.database import count

    bootstrap(identity_db)
    with identity_db.begin() as connection:
        connection.execute(
            text("""
            CREATE FUNCTION fail_session_commit() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'synthetic deferred commit failure';
            END
            $$;
        """)
        )
        connection.execute(
            text("""
            CREATE CONSTRAINT TRIGGER fail_session_commit
            AFTER INSERT OR UPDATE ON auth_session DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION fail_session_commit()
        """)
        )
    try:
        with TestClient(app, base_url=ORIGIN, raise_server_exceptions=False) as client:
            denied = login(client, "D1")
            assert denied.status_code == 500
            assert "set-cookie" not in denied.headers
            assert count(identity_db, "auth_session") == 0
            with identity_db.begin() as connection:
                connection.execute(
                    text("ALTER TABLE auth_session DISABLE TRIGGER fail_session_commit")
                )
            assert login(client, "D1").status_code == 200
            with identity_db.begin() as connection:
                connection.execute(
                    text("ALTER TABLE auth_session ENABLE TRIGGER fail_session_commit")
                )
            denied = client.post("/api/auth/logout", headers=MUTATION)
            assert denied.status_code == 500
            assert "set-cookie" not in denied.headers
            assert client.get("/api/auth/me").status_code == 200
            assert count(identity_db, "auth_session", "revoked_at IS NULL") == 1
    finally:
        with identity_db.begin() as connection:
            connection.execute(text("DROP TRIGGER fail_session_commit ON auth_session"))
            connection.execute(text("DROP FUNCTION fail_session_commit()"))


def test_bootstrap_has_local_provenance_and_only_runs_once(identity_db, browser):
    from app.core.errors import Conflict

    director = bootstrap(identity_db)
    with pytest.raises(Conflict):
        bootstrap(identity_db)
    with identity_db.connect() as connection:
        account = connection.execute(
            text("SELECT identifier, role, active, password_hash FROM account")
        ).one()
        event = connection.execute(
            text("SELECT actor_id, action, object_id, changes FROM audit_event")
        ).one()
    assert account[:3] == ("D1", "Dirección", True)
    assert account.password_hash.startswith("$argon2id$")
    assert event == (None, "account.bootstrap", director.id, {"source": "local_cli"})


def test_session_lifecycle_and_generic_denials(identity_db, browser):
    bootstrap(identity_db)
    for identifier, password in [("missing", PASSWORD), ("D1", "incorrect")]:
        denied = login(browser, identifier, password)
        assert denied.status_code == 401
        assert "set-cookie" not in denied.headers
    with identity_db.connect() as connection:
        assert (
            connection.execute(text("SELECT count(*) FROM auth_session")).scalar_one()
            == 0
        )
    response = login(browser, "D1")
    assert response.status_code == 200
    assert response.json()["role"] == "Dirección"
    cookie = response.headers["set-cookie"]
    for attribute in ("HttpOnly", "Secure", "SameSite=lax", "Path=/"):
        assert attribute in cookie
    assert "Domain=" not in cookie
    token = browser.cookies[COOKIE]
    with identity_db.connect() as connection:
        session = connection.execute(
            text(
                "SELECT digest, extract(epoch from expires_at-issued_at) FROM auth_session"
            )
        ).one()
    assert session == (sha256(token.encode()).digest(), 8 * 60 * 60)
    assert browser.get("/api/auth/me").json()["identifier"] == "D1"
    assert browser.post("/api/auth/logout").status_code == 403
    assert browser.get("/api/auth/me").status_code == 200
    closed = browser.post("/api/auth/logout", headers=MUTATION)
    assert closed.status_code == 204
    assert "Max-Age=0" in closed.headers["set-cookie"]
    assert (
        browser.get("/api/auth/me", headers={"Cookie": f"{COOKIE}={token}"}).status_code
        == 401
    )


def test_csrf_expiry_and_redacted_validation(identity_db, browser):
    bootstrap(identity_db)
    for headers in (
        {},
        {"Origin": ORIGIN},
        {**MUTATION, "Origin": "null"},
        {**MUTATION, "Origin": ORIGIN + ".invalid"},
    ):
        assert login(browser, "D1", headers=headers).status_code == 403
    invalid = browser.post(
        "/api/auth/login", json={"password": PASSWORD}, headers=MUTATION
    )
    assert invalid.status_code == 422
    assert PASSWORD not in invalid.text
    assert login(browser, "D1").status_code == 200
    with identity_db.begin() as connection:
        connection.execute(
            text("""UPDATE auth_session
            SET issued_at = clock_timestamp() - interval '2 hours',
                expires_at = clock_timestamp() - interval '1 hour'""")
        )
    assert browser.get("/api/auth/me").status_code == 401
    assert browser.post("/api/auth/logout", headers=MUTATION).status_code == 401


def test_account_creation_denial_and_deactivation_preserve_audit(identity_db, browser):
    bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    created = create_account(browser, "F1", "Funcionario")
    assert created.status_code == 201
    account = created.json()
    assert account["active"] and account["role"] == "Funcionario"
    assert account in browser.get("/api/accounts").json()
    assert create_account(browser, "F1", "Funcionario").status_code == 409
    with TestClient(app, base_url=ORIGIN) as staff:
        assert login(staff, "F1").status_code == 200
        assert create_account(staff, "A2", "ACADE").status_code == 403
        assert staff.get("/api/accounts").status_code == 403
        path = f"/api/accounts/{account['id']}/deactivate"
        assert browser.post(path).status_code == 403
        assert browser.post(path, headers=MUTATION).json()["active"] is False
        assert staff.get("/api/auth/me").status_code == 401
        inactive = login(staff, "F1")
        assert inactive.status_code == 401
        assert "set-cookie" not in inactive.headers
        assert inactive.json() == login(staff, "missing").json()
    with identity_db.connect() as connection:
        events = connection.execute(
            text("""SELECT a.identifier, e.action
            FROM audit_event e JOIN account a ON a.id = e.actor_id
            WHERE e.object_id = :id ORDER BY e.id"""),
            {"id": account["id"]},
        ).all()
        assert events == [("D1", "account.create"), ("D1", "account.deactivate")]
        assert (
            connection.execute(text("SELECT count(*) FROM account")).scalar_one() == 2
        )
        assert connection.execute(
            text("""SELECT bool_and(s.revoked_at IS NOT NULL)
            FROM auth_session s WHERE s.account_id = :id"""),
            {"id": account["id"]},
        ).scalar_one()
        assert (
            connection.execute(
                text("SELECT active FROM account WHERE id = :id"), {"id": account["id"]}
            ).scalar_one()
            is False
        )


def test_direction_creates_an_active_academic_account_with_timestamped_audit(
    identity_db, browser
):
    director = bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    created = create_account(browser, "A2", "ACADE")
    assert created.status_code == 201
    account = created.json()
    assert (account["identifier"], account["role"], account["active"]) == (
        "A2",
        "ACADE",
        True,
    )
    assert account in browser.get("/api/accounts").json()
    with identity_db.connect() as connection:
        actor, occurred_at = connection.execute(
            text("""SELECT actor_id, occurred_at FROM audit_event
            WHERE object_id = :id AND action = 'account.create'"""),
            {"id": account["id"]},
        ).one()
    assert actor == director.id
    assert occurred_at.utcoffset() is not None


def test_two_self_deactivations_leave_one_active_director(identity_db, browser):
    from threading import Barrier

    first = bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    second = create_account(browser, "D2", "Dirección")
    assert second.status_code == 201
    barrier = Barrier(2, timeout=10)

    def deactivate(identifier, account_id):
        with TestClient(app, base_url=ORIGIN) as client:
            assert login(client, identifier).status_code == 200
            barrier.wait()
            return client.post(
                f"/api/accounts/{account_id}/deactivate", headers=MUTATION
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        requests = [
            pool.submit(deactivate, "D1", first.id),
            pool.submit(deactivate, "D2", second.json()["id"]),
        ]
        assert sorted(request.result(timeout=15) for request in requests) == [200, 409]
    with identity_db.connect() as connection:
        assert (
            connection.execute(
                text("SELECT count(*) FROM account WHERE active")
            ).scalar_one()
            == 1
        )
        assert (
            connection.execute(
                text(
                    "SELECT count(*) FROM audit_event WHERE action='account.deactivate'"
                )
            ).scalar_one()
            == 1
        )
