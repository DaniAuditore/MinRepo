"""Shared BDD glue for F02/F03: real API, isolated PostgreSQL, synthetic data."""

from typing import Any
from uuid import UUID

import pytest
from pytest_bdd import given, then
from sqlalchemy import Engine

from tests.support.database import count, seed_sessions


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


@given("las cuentas sintéticas de ensayo F-D")
def synthetic_accounts(accounts: dict[str, UUID]) -> None:
    assert {"D1", "F1", "A1", "P1"} <= set(accounts)


@given("las sesiones sintéticas S24, S25 y S26")
def synthetic_sessions(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    ctx["sessions"] = seed_sessions(db_engine, accounts["D1"])


@then("no existe ninguna resolución ni versión")
def no_resolution(db_engine: Engine) -> None:
    assert count(db_engine, "resolution") == 0
    assert count(db_engine, "resolution_version") == 0
