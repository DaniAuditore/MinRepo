"""CU-07 with real PostgreSQL. CP-07-01..04 (SRS p. 61), RN-02 (p. 20)."""

from uuid import UUID, uuid4

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions


@pytest.fixture
def sessions(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, UUID]:
    return seed_sessions(db_engine, accounts["D1"])


@pytest.fixture
def rb(db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]) -> dict:
    """F-R RB (low, Ensayo Agua, item III) with V25 for 2025/S25."""
    response = ApiAs(db_engine, accounts["D1"]).post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": "Ensayo Agua",
            "item": "III",
            "context": "Seguimiento académico del agua",
            "reference": "SIM/REF/2",
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(sessions["S25"]),
        },
    )
    assert response.status_code == 201
    return response.json()


def versions(engine: Engine) -> list[tuple]:
    with engine.connect() as connection:
        return [
            tuple(row)
            for row in connection.execute(
                text(
                    "SELECT id, year, session_id, work_state, created_at "
                    "FROM resolution_version ORDER BY year"
                )
            )
        ]


def add(engine: Engine, account: UUID, rb: dict, year: int | None, session: object):  # type: ignore[no-untyped-def]
    return ApiAs(engine, account).post(
        f"/api/resolutions/{rb['id']}/versions",
        json={"year": year, "session_id": session and str(session)},
    )


def test_cp_07_01_add_period_preserving_history(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    [v25] = versions(db_engine)
    response = add(db_engine, accounts["F1"], rb, 2024, sessions["S24"])
    assert response.status_code == 201
    body = response.json()
    assert (body["year"], body["session_label"], body["work_state"]) == (
        2024,
        "Ordinaria 01/2024",
        "Editable",
    )
    current = versions(db_engine)
    assert len(current) == 2 and v25 in current
    assert count(db_engine, "version_revision", "number = 1") == 2
    assert audit_actions(db_engine, "resolution_version")[-1] == (
        "resolution_version.created"
    )
    detail = ApiAs(db_engine, accounts["F1"]).get(f"/api/resolutions/{rb['id']}")
    assert [v["year"] for v in detail.json()["versions"]] == [2024, 2025]


def test_cp_07_02_duplicate_period_keeps_a_single_version(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    response = add(db_engine, accounts["F1"], rb, 2025, sessions["S25"])
    assert response.status_code == 409
    assert count(db_engine, "resolution_version") == 1


def test_cp_07_03_intern_with_read_access_cannot_add(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    a1 = ApiAs(db_engine, accounts["A1"])
    assert a1.get(f"/api/resolutions/{rb['id']}").status_code == 200  # RB readable
    response = add(db_engine, accounts["A1"], rb, 2024, sessions["S24"])
    assert response.status_code == 403
    assert count(db_engine, "resolution_version") == 1


def test_cp_07_04_nonexistent_session_is_reported(
    db_engine: Engine, accounts: dict[str, UUID], rb: dict
) -> None:
    before = versions(db_engine)
    response = add(db_engine, accounts["F1"], rb, 2026, uuid4())
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"session_id"}
    assert versions(db_engine) == before


def test_blocked_resolution_rejects_new_period(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    with db_engine.begin() as connection:
        connection.execute(
            text("UPDATE resolution SET locked = true WHERE id = :id"), {"id": rb["id"]}
        )
    response = add(db_engine, accounts["F1"], rb, 2024, sessions["S24"])
    assert response.status_code == 409
    assert count(db_engine, "resolution_version") == 1


def test_database_enforces_unique_period_and_coherent_year(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    insert = text(
        "INSERT INTO resolution_version (resolution_id, year, session_id, created_by) "
        "VALUES (:r, :year, :session, :actor)"
    )
    for year, session in ((2025, sessions["S25"]), (2023, sessions["S24"])):
        with pytest.raises(IntegrityError), db_engine.begin() as connection:
            connection.execute(
                insert,
                {
                    "r": rb["id"],
                    "year": year,
                    "session": session,
                    "actor": accounts["F1"],
                },
            )
    assert count(db_engine, "resolution_version") == 1


def test_session_year_cannot_change_under_existing_versions(
    db_engine: Engine,
    accounts: dict[str, UUID],
    sessions: dict[str, UUID],
    rb: dict,
) -> None:
    response = ApiAs(db_engine, accounts["F1"]).put(
        f"/api/cdh-sessions/{sessions['S25']}",
        json={
            "kind": "Ordinaria",
            "number": 1,
            "year": 2027,
            "date_status": "Confirmadas",
            "starts_on": "2027-04-01",
            "ends_on": "2027-04-05",
            "expected_revision": 1,
        },
    )
    assert response.status_code == 409
    assert [v[1] for v in versions(db_engine)] == [2025]
