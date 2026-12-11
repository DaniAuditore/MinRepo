"""CU-18 pure rules. RF-18 (SRS p. 17), 2.3 roles (p. 8), 3.2.26 (p. 21)."""

from datetime import date
from uuid import uuid4

import pytest

from app.core.actor import Actor
from app.core.errors import ValidationFailed
from app.tasks.domain import (
    Task,
    TaskInput,
    WorkObject,
    assignable_sensitivities,
    can_create_tasks,
    can_report_progress,
    can_view_task,
    is_compatible,
    may_assign,
    validate_note,
    validate_task,
)

D1 = Actor(uuid4(), "Dirección")
D2 = Actor(uuid4(), "Dirección")
F1 = Actor(uuid4(), "Funcionario")
F2 = Actor(uuid4(), "Funcionario")
A1 = Actor(uuid4(), "ACADE")
P1 = Actor(uuid4(), "Pregrado")

F_T = {
    "title": "Completar ficha",
    "description": "Revisar campos del período",
    "priority": "alta",
    "assignee_id": A1.id,
    "object_type": "version",
    "object_id": uuid4(),
}


def task_of(assignee: Actor, created_by: Actor, status: str = "En curso") -> Task:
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
        created_by=created_by.id,
    )


def test_cp_18_01_title_is_required() -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_task(TaskInput(**{**F_T, "title": None}))
    assert set(error.value.fields) == {"title"}


def test_every_missing_minimum_is_reported_together() -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_task(TaskInput())
    assert set(error.value.fields) == {
        "title",
        "description",
        "priority",
        "assignee_id",
        "object_type",
        "object_id",
    }


@pytest.mark.parametrize("blank", ["", "   "])
def test_blank_text_is_not_a_title_or_description(blank: str) -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_task(TaskInput(**{**F_T, "title": blank, "description": blank}))
    assert set(error.value.fields) == {"title", "description"}


def test_unknown_priority_and_object_type_are_rejected() -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_task(
            TaskInput(**{**F_T, "priority": "urgente", "object_type": "tarea"})
        )
    assert set(error.value.fields) == {"priority", "object_type"}


def test_cp_18_01_due_date_is_optional_and_text_is_trimmed() -> None:
    draft = validate_task(TaskInput(**{**F_T, "title": "  Completar ficha "}))
    assert draft.title == "Completar ficha"
    assert draft.due_date is None
    dated = validate_task(TaskInput(**F_T, due_date=date(2026, 12, 31)))
    assert dated.due_date == date(2026, 12, 31)


def test_progress_note_is_required() -> None:
    assert validate_note("  Avance  ") == "Avance"
    for note in (None, "", "  "):
        with pytest.raises(ValidationFailed) as error:
            validate_note(note)
        assert set(error.value.fields) == {"note"}


def test_only_direccion_and_funcionario_create_tasks() -> None:
    assert can_create_tasks("Dirección") and can_create_tasks("Funcionario")
    assert not can_create_tasks("ACADE") and not can_create_tasks("Pregrado")


@pytest.mark.parametrize("assignee", [D1, D2, F1, F2, A1, P1])
def test_direccion_assigns_to_the_whole_team(assignee: Actor) -> None:
    assert may_assign(D1, assignee)


def test_cp_18_02_funcionario_cannot_delegate_to_another_funcionario() -> None:
    assert not may_assign(F1, F2)
    assert not may_assign(F1, D1)


def test_cp_18_04_funcionario_assigns_himself_or_practicantes() -> None:
    assert may_assign(F1, F1)
    assert may_assign(F1, A1) and may_assign(F1, P1)


def test_cp_18_03_practicantes_never_assign_even_to_themselves() -> None:
    for practicante in (A1, P1):
        assert not may_assign(practicante, practicante)
        assert not may_assign(practicante, F1)


def test_assignable_sensitivities_follow_role_consultation() -> None:
    assert assignable_sensitivities("Dirección") == ("baja", "media", "alta")
    assert assignable_sensitivities("Funcionario") == ("baja", "media", "alta")
    assert assignable_sensitivities("ACADE") == ("baja", "media")
    assert assignable_sensitivities("Pregrado") == ("baja",)


def test_compatibility_uses_current_sensitivity_and_sessions_have_none() -> None:
    low = WorkObject("version", uuid4(), "baja", False)
    medium = WorkObject("resolution", uuid4(), "media", False)
    high = WorkObject("version", uuid4(), "alta", False)
    session = WorkObject("session", uuid4(), None, False)
    assert is_compatible("Pregrado", low) and not is_compatible("Pregrado", medium)
    assert is_compatible("ACADE", medium) and not is_compatible("ACADE", high)
    assert is_compatible("Funcionario", high)
    assert all(is_compatible(role, session) for role in ("ACADE", "Pregrado"))


def test_rf_18_3_task_visibility() -> None:
    of_a1 = task_of(A1, F1)
    assert can_view_task(D2, of_a1)
    assert can_view_task(A1, of_a1)
    assert can_view_task(F1, of_a1)
    assert can_view_task(F2, of_a1), "funcionarios supervise practicantes"
    assert not can_view_task(P1, of_a1)
    of_f1 = task_of(F1, F1)
    assert not can_view_task(F2, of_f1)
    assert not can_view_task(A1, of_f1)
    of_d1 = task_of(D1, D1)
    assert not can_view_task(F1, of_d1)
    assert can_view_task(D2, of_d1)


def test_rf_18_4_only_the_responsible_reports_progress_while_in_course() -> None:
    task = task_of(A1, F1)
    assert can_report_progress(A1, task)
    assert not can_report_progress(F1, task)
    for status in ("Pendiente de revisión", "Completada", "Suspendida"):
        assert not can_report_progress(A1, task_of(A1, F1, status))
