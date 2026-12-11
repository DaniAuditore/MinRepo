"""Task helpers shared by integration and BDD glue (F-T, SRS p. 53)."""

from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Engine

from tests.support.records import as_


def create_resolution(
    engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    label: str,
    name: str,
    sensitivity: str,
) -> dict[str, Any]:
    """Direct creation by D1 through the real F03 API (year 2025, S25)."""
    response = as_(engine, accounts, "D1").post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": name,
            "item": "III",
            "context": "Seguimiento académico",
            "reference": f"SIM/REF/{label}",
            "sensitivity": sensitivity,
            "year": 2025,
            "session_id": str(ctx["sessions"]["S25"]),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def task_body(
    assignee_id: UUID, object_type: str, object_id: str, **changes: Any
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "operation_key": str(uuid4()),
        "title": "Completar ficha",
        "description": "Revisar campos del período",
        "priority": "alta",
        "assignee_id": str(assignee_id),
        "object_type": object_type,
        "object_id": str(object_id),
    }
    body.update(changes)
    return body
