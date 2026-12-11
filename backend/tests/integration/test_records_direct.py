"""CU-06 and minimal authorized consultation with real PostgreSQL.

CP-06-01..03 (SRS p. 60); D.5: no partial registration (p. 90).
"""

from uuid import UUID, uuid4

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions


@pytest.fixture
def sessions(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, UUID]:
    return seed_sessions(db_engine, accounts["D1"])


def cp_06_01(sessions: dict[str, UUID], **changes: object) -> dict:
    return {
        "operation_key": str(uuid4()),
        "name": "Ensayo Salud",
        "item": "III",
        "context": "Seguimiento académico",
        "reference": "SIM/REF/2",
        "sensitivity": "media",
        "year": 2025,
        "session_id": str(sessions["S25"]),
        **changes,
    }


def test_cp_06_01_create_directly_without_request(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    response = ApiAs(db_engine, accounts["D1"]).post(
        "/api/resolutions", json=cp_06_01(sessions)
    )
    assert response.status_code == 201
    body = response.json()
    assert (body["sensitivity"], body["request_id"], body["lifecycle"]) == (
        "media",
        None,
        "Activa",
    )
    [version] = body["versions"]
    assert (version["year"], version["session_label"], version["work_state"]) == (
        2025,
        "Ordinaria 01/2025",
        "Editable",
    )
    assert count(db_engine, "classification_request") == 0
    assert count(db_engine, "version_revision", "number = 1") == 1
    assert audit_actions(db_engine, "resolution") == ["resolution.created"]
    assert audit_actions(db_engine, "resolution_version") == [
        "resolution_version.created"
    ]


def test_cp_06_02_unclassified_creation_stores_nothing(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    response = ApiAs(db_engine, accounts["D1"]).post(
        "/api/resolutions", json=cp_06_01(sessions, sensitivity=None)
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"sensitivity"}
    assert count(db_engine, "resolution") == 0
    assert count(db_engine, "resolution_version") == 0
    assert count(db_engine, "audit_event") == 0


def test_cp_06_03_funcionario_cannot_create_directly(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    for actor in ("F1", "A1", "P1"):
        response = ApiAs(db_engine, accounts[actor]).post(
            "/api/resolutions", json=cp_06_01(sessions)
        )
        assert response.status_code == 403
    assert count(db_engine, "resolution") == 0


def test_retry_with_same_key_does_not_duplicate(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    body = cp_06_01(sessions)
    d1 = ApiAs(db_engine, accounts["D1"])
    first, again = (
        d1.post("/api/resolutions", json=body),
        d1.post("/api/resolutions", json=body),
    )
    assert (first.status_code, again.status_code) == (201, 200)
    assert again.json()["id"] == first.json()["id"]
    version = d1.post(
        f"/api/resolutions/{first.json()['id']}/versions",
        json={"year": 2024, "session_id": str(sessions["S24"])},
    )
    assert version.status_code == 201
    assert d1.post("/api/resolutions", json=body).status_code == 200
    for change in (
        {"name": "Otro registro"},
        {"year": 2024, "session_id": str(sessions["S24"])},
    ):
        assert d1.post("/api/resolutions", json={**body, **change}).status_code == 409
    assert count(db_engine, "resolution") == 1
    assert count(db_engine, "resolution_version") == 2
    assert audit_actions(db_engine, "resolution") == ["resolution.created"]


def test_consultation_filters_by_role_and_sensitivity(
    db_engine: Engine, accounts: dict[str, UUID], sessions: dict[str, UUID]
) -> None:
    d1 = ApiAs(db_engine, accounts["D1"])
    ids = {
        level: d1.post(
            "/api/resolutions",
            json=cp_06_01(sessions, name=f"Ensayo {level}", sensitivity=level),
        ).json()["id"]
        for level in ("baja", "media", "alta")
    }

    def visible(who: str) -> set[str]:
        listed = ApiAs(db_engine, accounts[who]).get("/api/resolutions")
        assert listed.status_code == 200
        return {r["id"] for r in listed.json()}

    assert visible("F1") == set(ids.values())
    assert visible("A1") == {ids["baja"], ids["media"]}
    assert visible("P1") == set()
    a1 = ApiAs(db_engine, accounts["A1"])
    assert a1.get(f"/api/resolutions/{ids['media']}").status_code == 200
    assert a1.get(f"/api/resolutions/{ids['alta']}").status_code == 404
    assert ApiAs(db_engine, None).get("/api/resolutions").status_code == 401


def test_database_requires_exactly_one_origin(
    db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO resolution (name, item, context, reference, sensitivity, "
                "created_by) VALUES ('Ensayo', 'III', 'c', 'r', 'baja', :actor)"
            ),
            {"actor": accounts["D1"]},
        )
    assert count(db_engine, "resolution") == 0
