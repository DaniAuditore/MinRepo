"""Step bodies shared by the CU-18 and CU-19 glue modules.

pytest-bdd registers a step as a fixture of the module that applies the
decorator, so each glue module decorates these plain functions itself.
"""

RB_V25 = "la resolución baja RB con su versión V25 Editable"
DENIED = "la operación es denegada"

from typing import Any
from uuid import UUID

from sqlalchemy import Engine

from tests.support.tasks import create_resolution


def resolution_rb(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    body = create_resolution(db_engine, accounts, ctx, "RB", "Ensayo Agua", "baja")
    ctx["objects"] = {
        "RB": ("resolution", body["id"]),
        "V25": ("version", body["versions"][0]["id"]),
    }


def denied(ctx: dict[str, Any]) -> None:
    assert ctx["response"].status_code == 403
