"""F03 pure rules: request minimums, decisions and role policies.

RF-04.1/04.2, RF-05.2/05.3 (SRS pp. 11-12); dictionary 3.2.26 (p. 21).
"""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.core.errors import ValidationFailed
from app.records.domain import (
    DecisionInput,
    RequestInput,
    Resolution,
    approval_sensitivity,
    can_add_period,
    can_create_directly,
    can_decide_classification,
    can_request_classification,
    is_blocked,
    validate_decision,
    validate_request,
    visible_sensitivities,
)

CP_04_01 = RequestInput(
    name="Ensayo Salud",
    item="III",
    context="Seguimiento académico",
    reference="SIM/REF/1",
)


def failed_fields(call, *args) -> set[str]:  # type: ignore[no-untyped-def]
    with pytest.raises(ValidationFailed) as error:
        call(*args)
    return set(error.value.fields)


def test_cp_04_01_request_minimums_without_year_or_session() -> None:
    draft = validate_request(CP_04_01)
    assert (draft.name, draft.item, draft.context, draft.reference) == (
        "Ensayo Salud",
        "III",
        "Seguimiento académico",
        "SIM/REF/1",
    )
    assert draft.year is None and draft.session_id is None


def test_cp_04_02_missing_reference_is_reported() -> None:
    assert failed_fields(validate_request, replace(CP_04_01, reference="  ")) == {
        "reference"
    }


def test_all_request_minimums_are_reported_together() -> None:
    assert failed_fields(validate_request, RequestInput()) == {
        "name",
        "item",
        "context",
        "reference",
    }


def test_item_must_be_one_of_i_to_x_and_year_in_range() -> None:
    assert failed_fields(validate_request, replace(CP_04_01, item="XI")) == {"item"}
    assert failed_fields(validate_request, replace(CP_04_01, year=1800)) == {"year"}


def test_request_text_is_trimmed() -> None:
    draft = validate_request(replace(CP_04_01, name="  Ensayo Salud "))
    assert draft.name == "Ensayo Salud"


def test_decision_kind_must_be_known() -> None:
    assert validate_decision(DecisionInput("aprobar", 1)) == "aprobar"
    assert failed_fields(validate_decision, DecisionInput("archivar", 1)) == {
        "decision"
    }
    assert failed_fields(validate_decision, DecisionInput(None, 1)) == {"decision"}


@pytest.mark.parametrize("kind", ["devolver", "rechazar"])
def test_cp_05_02_return_and_reject_require_observation(kind: str) -> None:
    assert failed_fields(validate_decision, DecisionInput(kind, 1, " ")) == {
        "observation"
    }
    assert validate_decision(DecisionInput(kind, 1, "Completar referencia")) == kind


def test_approval_requires_known_sensitivity() -> None:
    assert approval_sensitivity(DecisionInput("aprobar", 1, sensitivity="baja")) == (
        "baja"
    )
    for value in (None, "secreta"):
        assert failed_fields(
            approval_sensitivity, DecisionInput("aprobar", 1, sensitivity=value)
        ) == {"sensitivity"}


@pytest.mark.parametrize(
    ("role", "request_", "decide", "direct", "period"),
    [
        ("Dirección", False, True, True, True),
        ("Funcionario", True, False, False, True),
        ("ACADE", False, False, False, False),
        ("Pregrado", False, False, False, False),
    ],
)
def test_role_policies(
    role: str, request_: bool, decide: bool, direct: bool, period: bool
) -> None:
    assert can_request_classification(role) is request_  # type: ignore[arg-type]
    assert can_decide_classification(role) is decide  # type: ignore[arg-type]
    assert can_create_directly(role) is direct  # type: ignore[arg-type]
    assert can_add_period(role) is period  # type: ignore[arg-type]


def test_sensitivity_visibility_by_role() -> None:
    assert visible_sensitivities("Dirección") == ("baja", "media", "alta")
    assert visible_sensitivities("Funcionario") == ("baja", "media", "alta")
    assert visible_sensitivities("ACADE") == ("baja", "media")
    # Pregrado reads only assigned low records; assignment arrives with F04.
    assert visible_sensitivities("Pregrado") == ()


def test_locked_or_inactive_resolution_is_blocked() -> None:
    resolution = Resolution(
        id=uuid4(),
        name="Ensayo Agua",
        item="III",
        context="c",
        reference="r",
        sensitivity="baja",
        lifecycle="Activa",
        locked=False,
        request_id=None,
        versions=(),
    )
    assert not is_blocked(resolution)
    assert is_blocked(replace(resolution, locked=True))
    assert is_blocked(replace(resolution, lifecycle="Inactiva"))
