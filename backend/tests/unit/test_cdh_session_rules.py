"""CU-16 pure rules. RF-16.1/16.2 (SRS p. 16); CP-16-01, 02, 04 (pp. 71-72)."""

from dataclasses import replace
from datetime import date
from uuid import uuid4

import pytest

from app.cdh_sessions.domain import (
    CdhSession,
    SessionInput,
    can_manage_sessions,
    dates_confirmed,
    validate_session,
)
from app.core.errors import ValidationFailed

S26 = SessionInput(
    kind="Extraordinaria",
    number=1,
    year=2026,
    topic="Ensayo",
    date_status="Por confirmar",
)
ORDINARY = SessionInput(
    kind="Ordinaria",
    number=2,
    year=2026,
    date_status="Confirmadas",
    starts_on=date(2026, 10, 9),
    ends_on=date(2026, 10, 10),
)


def fields_of(data: SessionInput) -> dict[str, str]:
    with pytest.raises(ValidationFailed) as error:
        validate_session(data)
    return error.value.fields


def test_cp_16_01_future_extraordinary_session_keeps_dates_unconfirmed() -> None:
    draft = validate_session(S26)
    assert (draft.kind, draft.number, draft.year, draft.topic) == (
        "Extraordinaria",
        1,
        2026,
        "Ensayo",
    )
    assert draft.date_status == "Por confirmar"
    assert draft.starts_on is None and draft.ends_on is None


def test_cp_16_02_end_before_start_is_rejected() -> None:
    data = replace(ORDINARY, starts_on=date(2026, 10, 10), ends_on=date(2026, 10, 9))
    assert set(fields_of(data)) == {"ends_on"}


def test_single_day_session_is_a_valid_range() -> None:
    data = replace(ORDINARY, ends_on=ORDINARY.starts_on)
    assert validate_session(data).ends_on == date(2026, 10, 9)


def test_cp_16_04_extraordinary_session_requires_topic() -> None:
    assert set(fields_of(replace(S26, topic="   "))) == {"topic"}
    assert set(fields_of(replace(S26, topic=None))) == {"topic"}


def test_ordinary_topic_is_optional_and_trimmed() -> None:
    assert validate_session(ORDINARY).topic is None
    assert validate_session(replace(ORDINARY, topic="  Agua ")).topic == "Agua"


def test_tentative_dates_are_accepted_as_future_dates() -> None:
    draft = validate_session(replace(ORDINARY, date_status="Tentativas"))
    assert draft.date_status == "Tentativas"


def test_every_missing_mandatory_field_is_reported() -> None:
    assert set(fields_of(SessionInput())) == {
        "kind",
        "number",
        "year",
        "date_status",
    }


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"kind": "Especial"}, "kind"),
        ({"number": 0}, "number"),
        ({"year": 1899}, "year"),
        ({"year": 2101}, "year"),
        ({"date_status": "Quizá"}, "date_status"),
    ],
)
def test_out_of_catalogue_values_are_rejected(
    change: dict[str, object], field: str
) -> None:
    assert field in fields_of(replace(ORDINARY, **change))


def test_dated_status_requires_both_dates() -> None:
    assert set(fields_of(replace(ORDINARY, starts_on=None))) == {"starts_on"}
    assert set(fields_of(replace(ORDINARY, ends_on=None))) == {"ends_on"}


def test_unconfirmed_dates_cannot_carry_invented_dates() -> None:
    data = replace(S26, starts_on=date(2026, 1, 1), ends_on=date(2026, 1, 2))
    assert set(fields_of(data)) == {"starts_on", "ends_on"}


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        ("Dirección", True),
        ("Funcionario", True),
        ("ACADE", False),
        ("Pregrado", False),
    ],
)
def test_cp_16_03_only_direccion_and_funcionario_manage(
    role: str, allowed: bool
) -> None:
    assert can_manage_sessions(role) is allowed  # type: ignore[arg-type]


def test_rf_16_3_only_confirmed_dates_allow_historical_certification() -> None:
    session = CdhSession(
        id=uuid4(),
        kind="Ordinaria",
        number=1,
        year=2025,
        topic=None,
        date_status="Confirmadas",
        starts_on=date(2025, 4, 1),
        ends_on=date(2025, 4, 5),
        revision=1,
    )
    assert dates_confirmed(session)
    assert not dates_confirmed(replace(session, date_status="Tentativas"))
    assert not dates_confirmed(
        replace(session, date_status="Por confirmar", starts_on=None, ends_on=None)
    )
