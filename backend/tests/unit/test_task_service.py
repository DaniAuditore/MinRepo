"""CU-18 orchestration. CP-18-01..04 (SRS pp. 73-74); CU-18 A1-A3, F1-F3 (p. 46)."""

from dataclasses import replace
from uuid import UUID, uuid4

import pytest

from app.core.errors import (
    Conflict,
    Forbidden,
    NotAuthenticated,
    NotFound,
    ValidationFailed,
)
from app.tasks.domain import TaskInput
from app.tasks.service import (
    assignable_accounts,
    create_task,
    list_tasks,
    report_progress,
    task_detail,
)
from tests.unit.task_fakes import FakeTasksStore


@pytest.fixture
def store() -> FakeTasksStore:
    return FakeTasksStore()


@pytest.fixture
def team(store: FakeTasksStore) -> dict[str, UUID]:
    """F-D (SRS p. 53) plus V25 (low version), RM (medium) and S26 objects."""
    return {
        "D1": store.add("Dirección"),
        "F1": store.add("Funcionario"),
        "F2": store.add("Funcionario"),
        "A1": store.add("ACADE"),
        "P1": store.add("Pregrado"),
        "X1": store.add("Funcionario", active=False),
        "V25": store.add_object("version", "baja"),
        "RM": store.add_object("resolution", "media"),
        "RA": store.add_object("resolution", "alta"),
        "S26": store.add_object("session", None),
    }


def f_t(team: dict[str, UUID], assignee: str, **changes: object) -> TaskInput:
    """F-T (SRS p. 53): Completar ficha / Revisar campos del período / alta."""
    data: dict[str, object] = {
        "title": "Completar ficha",
        "description": "Revisar campos del período",
        "priority": "alta",
        "assignee_id": team[assignee],
        "object_type": "version",
        "object_id": team["V25"],
    }
    data.update(changes)
    return TaskInput(**data)  # type: ignore[arg-type]


def test_cp_18_01_assign_version_task_and_follow_progress(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(ValidationFailed) as error:
        create_task(store, team["F1"], uuid4(), f_t(team, "A1", title=None))
    assert set(error.value.fields) == {"title"}
    assert not store.tasks and not store.audit

    created = create_task(store, team["F1"], uuid4(), f_t(team, "A1"))
    task = created.task
    assert not created.replayed
    assert (task.assignee_id, task.object_type, task.object_id) == (
        team["A1"],
        "version",
        team["V25"],
    )
    assert (task.status, task.due_date, task.revision) == ("En curso", None, 1)
    assert store.actions() == ["task.created"]

    updated = report_progress(store, team["A1"], task.id, 1, "Resumen completado")
    assert updated.revision == 2
    detail = task_detail(store, team["F1"], task.id)
    assert [(a.assignee_id, a.assigned_by) for a in detail.assignments] == [
        (team["A1"], team["F1"])
    ]
    assert [p.note for p in detail.progress] == ["Resumen completado"]
    assert [p.author_id for p in detail.progress] == [team["A1"]]
    assert store.actions() == ["task.created", "task.progress_reported"]


def test_cp_18_02_funcionario_delegation_is_denied(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(Forbidden):
        create_task(store, team["F1"], uuid4(), f_t(team, "F2"))
    assert not store.tasks and not store.audit


def test_cp_18_03_practicante_self_assignment_is_denied(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(Forbidden):
        create_task(store, team["A1"], uuid4(), f_t(team, "A1"))
    assert not store.tasks and not store.audit


def test_cp_18_04_self_assignment_is_traceable(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    task = create_task(store, team["F1"], uuid4(), f_t(team, "F1")).task
    assert task.assignee_id == task.created_by == team["F1"]
    detail = task_detail(store, team["F1"], task.id)
    assert [(a.assignee_id, a.assigned_by) for a in detail.assignments] == [
        (team["F1"], team["F1"])
    ]
    assert store.actions() == ["task.created"]


def test_direccion_assigns_to_a_funcionario_on_a_session(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    task = create_task(
        store,
        team["D1"],
        uuid4(),
        f_t(team, "F2", object_type="session", object_id=team["S26"]),
    ).task
    assert (task.assignee_id, task.object_type, task.sensitivity) == (
        team["F2"],
        "session",
        None,
    )


def test_inactive_or_unknown_responsible_is_reported_as_field(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    for assignee_id in (team["X1"], uuid4()):
        with pytest.raises(ValidationFailed) as error:
            create_task(
                store, team["D1"], uuid4(), f_t(team, "A1", assignee_id=assignee_id)
            )
        assert set(error.value.fields) == {"assignee_id"}
    assert not store.tasks


def test_incompatible_sensitivity_is_rejected(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    cases = [
        ("P1", "resolution", team["RM"]),
        ("A1", "resolution", team["RA"]),
    ]
    for who, object_type, object_id in cases:
        with pytest.raises(ValidationFailed) as error:
            create_task(
                store,
                team["D1"],
                uuid4(),
                f_t(team, who, object_type=object_type, object_id=object_id),
            )
        assert set(error.value.fields) == {"assignee_id"}
    assert not store.tasks


def test_missing_or_mistyped_object_is_reported(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    for object_type, object_id in (("version", uuid4()), ("session", team["V25"])):
        with pytest.raises(ValidationFailed) as error:
            create_task(
                store,
                team["D1"],
                uuid4(),
                f_t(team, "A1", object_type=object_type, object_id=object_id),
            )
        assert set(error.value.fields) == {"object_id"}
    assert not store.tasks


def test_blocked_object_accepts_no_new_task(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    blocked = store.add_object("version", "baja", blocked=True)
    with pytest.raises(Conflict):
        create_task(store, team["D1"], uuid4(), f_t(team, "A1", object_id=blocked))
    assert not store.tasks


def test_inactive_actor_is_not_authenticated(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(NotAuthenticated):
        create_task(store, team["X1"], uuid4(), f_t(team, "X1"))


def test_f3_retry_with_same_identity_does_not_duplicate(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    key = uuid4()
    first = create_task(store, team["F1"], key, f_t(team, "A1"))
    again = create_task(store, team["F1"], key, f_t(team, "A1"))
    assert again.replayed and again.task.id == first.task.id
    assert len(store.tasks) == 1 and store.actions() == ["task.created"]
    with pytest.raises(Conflict):
        create_task(store, team["D1"], key, f_t(team, "A1"))


def test_progress_denials_keep_the_task_unchanged(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    task = create_task(store, team["F1"], uuid4(), f_t(team, "A1")).task
    with pytest.raises(Forbidden):
        report_progress(store, team["F1"], task.id, 1, "No soy responsable")
    with pytest.raises(ValidationFailed):
        report_progress(store, team["A1"], task.id, 1, "  ")
    with pytest.raises(Conflict):
        report_progress(store, team["A1"], task.id, 7, "Revisión antigua")
    with pytest.raises(NotFound):
        report_progress(store, team["P1"], task.id, 1, "Ajena")
    with pytest.raises(NotFound):
        report_progress(store, team["A1"], uuid4(), 1, "No existe")
    assert store.tasks[task.id].revision == 1 and not store.notes[task.id]


def test_closed_or_suspended_task_accepts_no_progress(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    task = create_task(store, team["F1"], uuid4(), f_t(team, "A1")).task
    store.change_status(task.id, "Suspendida", team["D1"], None)
    with pytest.raises(Forbidden):
        report_progress(store, team["A1"], task.id, 2, "Después de suspender")
    assert not store.notes[task.id]


def test_rf_18_3_listing_and_detail_are_filtered_on_the_server(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    of_a1 = create_task(store, team["F1"], uuid4(), f_t(team, "A1")).task
    of_f1 = create_task(store, team["F1"], uuid4(), f_t(team, "F1")).task
    of_p1 = create_task(store, team["D1"], uuid4(), f_t(team, "P1")).task

    def ids(who: str) -> set[UUID]:
        return {task.id for task in list_tasks(store, team[who])}

    assert ids("D1") == {of_a1.id, of_f1.id, of_p1.id}
    assert ids("F1") == {of_a1.id, of_f1.id, of_p1.id}
    assert ids("F2") == {of_a1.id, of_p1.id}
    assert ids("A1") == {of_a1.id}
    assert ids("P1") == {of_p1.id}
    with pytest.raises(NotFound):
        task_detail(store, team["P1"], of_a1.id)
    with pytest.raises(NotFound):
        task_detail(store, team["F2"], of_f1.id)


def test_current_sensitivity_prevails_over_the_assignment(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    """2.3: the current global sensitivity prevails over historical permissions."""
    task = create_task(store, team["D1"], uuid4(), f_t(team, "P1")).task
    key = ("version", team["V25"])
    store.objects[key] = replace(store.objects[key], sensitivity="media")
    store.tasks[task.id] = replace(store.tasks[task.id], sensitivity="media")
    assert list_tasks(store, team["P1"]) == []
    with pytest.raises(NotFound):
        report_progress(store, team["P1"], task.id, 1, "Sin acceso vigente")


def test_rf_18_1_assignable_accounts_follow_the_assignment_rule(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    """Offer only active accounts the actor may assign; X1 is inactive."""

    def offered(who: str) -> set[UUID]:
        return {ref.id for ref in assignable_accounts(store, team[who])}

    people = {team[name] for name in ("D1", "F1", "F2", "A1", "P1")}
    assert offered("D1") == people
    assert offered("F1") == {team["F1"], team["A1"], team["P1"]}
    with pytest.raises(Forbidden):
        assignable_accounts(store, team["A1"])
    refs = {ref.id: ref for ref in assignable_accounts(store, team["F1"])}
    assert (refs[team["A1"]].role, refs[team["A1"]].identifier) == ("ACADE", "ACADE-4")


def test_task_carries_the_responsible_identifier(
    store: FakeTasksStore, team: dict[str, UUID]
) -> None:
    task = create_task(store, team["F1"], uuid4(), f_t(team, "A1")).task
    assert task.assignee_identifier == "ACADE-4"
