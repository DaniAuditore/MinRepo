"""CU-16 through HTTP, service and real PostgreSQL. CP-16-01..04 (SRS pp. 71-72).

CP-16-05 (certified counts) is not covered: certification (CU-09/11) does not
exist yet, so CU-16 remains partial.
"""

from uuid import UUID

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count

S26 = {
    "kind": "Extraordinaria",
    "number": 1,
    "year": 2026,
    "topic": "Ensayo",
    "date_status": "Por confirmar",
}
ORDINARY_02_2026 = {
    "kind": "Ordinaria",
    "number": 2,
    "year": 2026,
    "date_status": "Confirmadas",
    "starts_on": "2026-10-10",
    "ends_on": "2026-10-09",
}


def test_cp_16_01_register_future_session_and_show_it_unconfirmed(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    f1 = ApiAs(db_engine, accounts["F1"])
    created = f1.post("/api/cdh-sessions", json=S26)
    assert created.status_code == 201
    body = created.json()
    assert body["kind"] == "Extraordinaria" and body["topic"] == "Ensayo"
    assert (body["number"], body["year"], body["revision"]) == (1, 2026, 1)

    listed = f1.get("/api/cdh-sessions", params={"year": 2026})
    assert listed.status_code == 200
    [session] = listed.json()
    assert session["date_status"] == "Por confirmar"
    assert session["starts_on"] is None and session["ends_on"] is None
    assert audit_actions(db_engine, "cdh_session") == ["cdh_session.created"]


def test_cp_16_02_inverted_range_is_rejected_without_a_session(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    response = ApiAs(db_engine, accounts["F1"]).post(
        "/api/cdh-sessions", json=ORDINARY_02_2026
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"ends_on"}
    assert count(db_engine, "cdh_session") == 0
    assert count(db_engine, "audit_event") == 0


def test_cp_16_03_intern_cannot_register(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    for intern in ("A1", "P1"):
        response = ApiAs(db_engine, accounts[intern]).post(
            "/api/cdh-sessions", json=S26
        )
        assert response.status_code == 403
    assert count(db_engine, "cdh_session") == 0


def test_cp_16_04_extraordinary_without_topic_is_rejected(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    response = ApiAs(db_engine, accounts["F1"]).post(
        "/api/cdh-sessions", json={**S26, "topic": " "}
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"topic"}
    assert count(db_engine, "cdh_session") == 0


def test_unauthenticated_and_deactivated_accounts_are_rejected(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    assert ApiAs(db_engine, None).post("/api/cdh-sessions", json=S26).status_code == 401
    assert ApiAs(db_engine, None).get("/api/cdh-sessions?year=2026").status_code == 401
    x1 = ApiAs(db_engine, accounts["X1"])
    assert x1.post("/api/cdh-sessions", json=S26).status_code == 401
    assert count(db_engine, "cdh_session") == 0


def test_duplicate_session_key_is_a_conflict(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    d1 = ApiAs(db_engine, accounts["D1"])
    assert d1.post("/api/cdh-sessions", json=S26).status_code == 201
    assert d1.post("/api/cdh-sessions", json=S26).status_code == 409
    assert count(db_engine, "cdh_session") == 1


def test_maintain_session_with_expected_revision(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    f1 = ApiAs(db_engine, accounts["F1"])
    session = f1.post("/api/cdh-sessions", json=S26).json()
    confirmed = {
        **S26,
        "date_status": "Confirmadas",
        "starts_on": "2026-06-01",
        "ends_on": "2026-06-03",
        "expected_revision": 1,
    }
    updated = f1.put(f"/api/cdh-sessions/{session['id']}", json=confirmed)
    assert updated.status_code == 200
    assert updated.json()["revision"] == 2
    assert updated.json()["starts_on"] == "2026-06-01"

    stale = f1.put(
        f"/api/cdh-sessions/{session['id']}", json={**confirmed, "topic": "Pisar"}
    )
    assert stale.status_code == 409
    listed = f1.get("/api/cdh-sessions", params={"year": 2026}).json()
    assert listed[0]["topic"] == "Ensayo"
    assert audit_actions(db_engine, "cdh_session") == [
        "cdh_session.created",
        "cdh_session.updated",
    ]
    missing = f1.put(
        "/api/cdh-sessions/00000000-0000-0000-0000-000000000000", json=confirmed
    )
    assert missing.status_code == 404


def test_calendar_filters_by_year_and_orders_sessions(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    d1 = ApiAs(db_engine, accounts["D1"])
    later = {**ORDINARY_02_2026, "starts_on": "2026-10-09", "ends_on": "2026-10-10"}
    earlier = {**later, "number": 1, "starts_on": "2026-03-02", "ends_on": "2026-03-06"}
    for payload in (S26, later, earlier, {**S26, "year": 2027}):
        assert d1.post("/api/cdh-sessions", json=payload).status_code == 201
    calendar = ApiAs(db_engine, accounts["P1"]).get("/api/cdh-sessions?year=2026")
    assert [(s["kind"], s["number"]) for s in calendar.json()] == [
        ("Ordinaria", 1),
        ("Ordinaria", 2),
        ("Extraordinaria", 1),
    ]


@pytest.mark.parametrize(
    "values",
    [
        "'Extraordinaria', 1, 2026, NULL, 'Por confirmar', NULL, NULL",
        "'Ordinaria', 1, 2026, NULL, 'Confirmadas', '2026-01-02', '2026-01-01'",
        "'Ordinaria', 1, 2026, NULL, 'Por confirmar', '2026-01-01', NULL",
        "'Ordinaria', 1, 2026, NULL, 'Confirmadas', NULL, NULL",
        "'Ordinaria', 0, 2026, NULL, 'Por confirmar', NULL, NULL",
    ],
)
def test_database_enforces_session_invariants(
    db_engine: Engine, accounts: dict[str, UUID], values: str
) -> None:
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO cdh_session (kind, number, year, topic, date_status, "
                f"starts_on, ends_on, created_by) VALUES ({values}, :actor)"
            ),
            {"actor": accounts["D1"]},
        )
    assert count(db_engine, "cdh_session") == 0
