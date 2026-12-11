"""CU-19 orchestration. CP-19-01..05 (SRS pp. 74-75); CU-19 A1-A4 (p. 47)."""

from uuid import UUID, uuid4

import pytest

from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.tasks.domain import TaskInput
from app.tasks.service import (
    close_own_task,
    create_task,
    report_completion,
    report_progress,
    review_task,
)
from tests.unit.task_fakes import FakeTasksStore


@pytest.fixture
def store() -> FakeTasksStore:
    return FakeTasksStore()


@pytest.fixture
def team(store: FakeTasksStore) -> dict[str, UUID]:
    return {
        "D1": store.add("Dirección"),
        "F1": store.add("Funcionario"),
        "F2": store.add("Funcionario"),
        "A1": store.add("ACADE"),
        "P1": store.add("Pregrado"),
        "V25": store.add_object("version", "baja"),
    }


def assign(store: FakeTasksStore, team: dict[str, UUID], by: str, to: str) -> UUID:
    data = TaskInput(
        title="Completar ficha",
        description="Revisar campos del período",
        priority="alta",
        assignee_id=team[to],
        object_type="version",
        object_id=team["V25"],
    )
    return create_task(store, team[by], uuid4(), data).task.id


def statuses(store: FakeTasksStore, task_id: UUID) -> list[tuple]:
    return [(c.from_status, c.to_status) for c in store.changes[task_id]]


def test_cp_19_01_practicante_reports_and_funcionario_approves(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_a = assign(store, team, "F1", "A1")
    report_progress(store, team["A1"], t_a, 1, "Ficha revisada")
    reported = report_completion(store, team["A1"], t_a, 2)
    assert reported.status == "Pendiente de revisión"
    closed = review_task(store, team["F1"], t_a, 3, "aprobar", None)
    assert closed.status == "Completada"
    assert closed.assignee_id == team["A1"], "authorship of the work is kept"
    last = store.changes[t_a][-1]
    assert (last.to_status, last.actor_id) == ("Completada", team["F1"])
    assert [p.author_id for p in store.notes[t_a]] == [team["A1"]]
    assert store.actions()[-2:] == ["task.completion_reported", "task.closed"]


def test_cp_19_02_practicante_cannot_close_directly(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_a = assign(store, team, "F1", "A1")
    with pytest.raises(Forbidden):
        close_own_task(store, team["A1"], t_a, 1)
    assert store.tasks[t_a].status == "En curso"
    assert statuses(store, t_a) == [(None, "En curso")]


def test_cp_19_03_return_without_observation_changes_nothing(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_a = assign(store, team, "F1", "A1")
    report_completion(store, team["A1"], t_a, 1)
    with pytest.raises(ValidationFailed) as error:
        review_task(store, team["F1"], t_a, 2, "devolver", "  ")
    assert set(error.value.fields) == {"observation"}
    assert store.tasks[t_a].status == "Pendiente de revisión"
    assert store.tasks[t_a].revision == 2


def test_cp_19_04_returned_task_keeps_progress_and_reason(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_a = assign(store, team, "F1", "A1")
    report_progress(store, team["A1"], t_a, 1, "Primer avance")
    report_completion(store, team["A1"], t_a, 2)
    returned = review_task(store, team["F2"], t_a, 3, "devolver", "Completar resumen")
    assert returned.status == "En curso"
    last = store.changes[t_a][-1]
    assert (last.from_status, last.to_status, last.observation) == (
        "Pendiente de revisión",
        "En curso",
        "Completar resumen",
    )
    assert [p.note for p in store.notes[t_a]] == ["Primer avance"]
    assert store.audit[-1][1].reason == "Completar resumen"
    report_progress(store, team["A1"], t_a, 4, "Resumen completado")


def test_cp_19_05_funcionario_closes_own_task_without_a_peer(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_f = assign(store, team, "F1", "F1")
    closed = close_own_task(store, team["F1"], t_f, 1)
    assert closed.status == "Completada"
    last = store.changes[t_f][-1]
    assert (last.actor_id, last.to_status) == (team["F1"], "Completada")
    assert store.actions()[-1] == "task.closed"


def test_direccion_closes_own_task_but_not_others(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_d = assign(store, team, "D1", "D1")
    assert close_own_task(store, team["D1"], t_d, 1).status == "Completada"
    t_f = assign(store, team, "F1", "F1")
    with pytest.raises(Forbidden):
        close_own_task(store, team["D1"], t_f, 1)


def test_review_denials_and_wrong_states(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_a = assign(store, team, "F1", "A1")
    with pytest.raises(Conflict):
        review_task(store, team["F1"], t_a, 1, "aprobar", None)
    report_completion(store, team["A1"], t_a, 1)
    with pytest.raises(Forbidden):
        review_task(store, team["D1"], t_a, 2, "aprobar", None)
    with pytest.raises(Forbidden):
        review_task(store, team["A1"], t_a, 2, "aprobar", None)
    with pytest.raises(Conflict):
        review_task(store, team["F1"], t_a, 1, "aprobar", None)
    with pytest.raises(Conflict):
        report_completion(store, team["A1"], t_a, 2)
    with pytest.raises(NotFound):
        review_task(store, team["F1"], uuid4(), 1, "aprobar", None)
    assert store.tasks[t_a].status == "Pendiente de revisión"


def test_completed_or_suspended_tasks_do_not_move(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_f = assign(store, team, "F1", "F1")
    close_own_task(store, team["F1"], t_f, 1)
    with pytest.raises(Conflict):
        close_own_task(store, team["F1"], t_f, 2)
    t_a = assign(store, team, "F1", "A1")
    store.change_status(t_a, "Suspendida", team["D1"], None)
    with pytest.raises(Conflict):
        report_completion(store, team["A1"], t_a, 2)
    with pytest.raises(Forbidden):
        report_progress(store, team["A1"], t_a, 2, "Tras suspensión")


def test_owner_reports_nothing_and_other_practicante_is_denied(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    t_f = assign(store, team, "F1", "F1")
    with pytest.raises(Forbidden):
        report_completion(store, team["F1"], t_f, 1)
    t_p = assign(store, team, "F1", "P1")
    with pytest.raises(NotFound):
        report_completion(store, team["A1"], t_p, 1)
