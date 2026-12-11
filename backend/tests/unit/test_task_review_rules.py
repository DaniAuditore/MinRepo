"""CU-19 pure rules. RF-19 (SRS pp. 17-18), RN-11 (p. 20), CP-19-01..05 (pp. 74-75)."""

from uuid import uuid4

import pytest

from app.core.actor import Actor
from app.core.errors import ValidationFailed
from app.tasks.domain import (
    Task,
    can_close_own,
    can_report_completion,
    can_review,
    validate_review,
)

D1 = Actor(uuid4(), "Dirección")
F1 = Actor(uuid4(), "Funcionario")
F2 = Actor(uuid4(), "Funcionario")
A1 = Actor(uuid4(), "ACADE")
P1 = Actor(uuid4(), "Pregrado")


def task_of(assignee: Actor, status: str = "En curso") -> Task:
    return Task(
        id=uuid4(),
        title="Completar ficha",
        description="Revisar campos del período",
        priority="alta",
        due_date=None,
        assignee_id=assignee.id,
        assignee_role=assignee.role,
        object_type="version",
        object_id=uuid4(),
        sensitivity="baja",
        status=status,  # type: ignore[arg-type]
        revision=1,
        created_by=F1.id,
    )


def test_rf_19_1_practicante_reports_end_of_own_task_in_course() -> None:
    assert can_report_completion(A1, task_of(A1))
    assert can_report_completion(P1, task_of(P1))
    assert not can_report_completion(A1, task_of(P1)), "only one's own task"
    assert not can_report_completion(A1, task_of(A1, "Pendiente de revisión"))
    assert not can_report_completion(A1, task_of(A1, "Suspendida"))


def test_funcionario_and_direccion_do_not_report_they_close_their_own() -> None:
    assert not can_report_completion(F1, task_of(F1))
    assert not can_report_completion(D1, task_of(D1))


def test_rf_19_2_any_funcionario_reviews_practicante_tasks() -> None:
    assert can_review(F1, task_of(A1)) and can_review(F2, task_of(P1))


def test_review_is_not_open_to_practicantes_or_direccion_on_others() -> None:
    """CU-19 actors: Funcionario; Dirección only on its own tasks."""
    assert not can_review(A1, task_of(A1)) and not can_review(P1, task_of(A1))
    assert not can_review(D1, task_of(A1))
    assert not can_review(F2, task_of(F1)), (
        "funcionario tasks are closed by their owner"
    )


def test_rf_19_3_own_closure_by_funcionario_and_direccion() -> None:
    assert can_close_own(F1, task_of(F1)) and can_close_own(D1, task_of(D1))
    assert not can_close_own(F2, task_of(F1))
    assert not can_close_own(D1, task_of(F1))


def test_cp_19_02_practicante_never_closes_directly() -> None:
    assert not can_close_own(A1, task_of(A1))
    assert not can_close_own(P1, task_of(P1))


def test_review_decisions() -> None:
    assert validate_review("aprobar", None) == ("aprobar", None)
    assert validate_review("devolver", "  Completar resumen ") == (
        "devolver",
        "Completar resumen",
    )


@pytest.mark.parametrize("observation", [None, "", "   "])
def test_cp_19_03_returning_requires_an_observation(observation: str | None) -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_review("devolver", observation)
    assert set(error.value.fields) == {"observation"}


def test_unknown_decision_is_rejected() -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_review("certificar", None)
    assert set(error.value.fields) == {"decision"}
