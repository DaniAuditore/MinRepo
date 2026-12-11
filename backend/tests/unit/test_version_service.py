"""CU-08 application rules with an in-memory store (CP-08-01..06)."""

from uuid import UUID, uuid4

import pytest

from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.versions.domain import SaveInput
from app.versions.service import (
    create_tag,
    list_tags,
    revision,
    save_revision,
    version_detail,
)
from tests.unit.version_fakes import FakeVersionsStore


@pytest.fixture
def store() -> FakeVersionsStore:
    return FakeVersionsStore()


@pytest.fixture
def team(store: FakeVersionsStore) -> dict[str, UUID]:
    ids = {
        name: store.add(role)
        for name, role in (
            ("D1", "Dirección"),
            ("F1", "Funcionario"),
            ("F2", "Funcionario"),
            ("A1", "ACADE"),
            ("P1", "Pregrado"),
        )
    }
    ids["X1"] = store.add("Funcionario", active=False)
    ids["V25"] = store.add_version(author=ids["D1"])
    return ids


def save(
    expected: int = 1,
    key: UUID | None = None,
    tags: tuple[UUID, ...] = (),
    **content: object,
) -> SaveInput:
    return SaveInput(
        operation_key=key or uuid4(),
        expected_revision=expected,
        content=content or {"resumen": "Resumen corregido de ensayo"},
        tag_ids=tags,
    )


def test_cp_08_01_saves_a_new_revision_with_author_and_keeps_r1(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["F1"])
    saved = save_revision(store, team["F1"], team["V25"], save())
    assert not saved.replayed
    current = saved.detail.current
    assert (current.number, current.author_id) == (2, team["F1"])
    assert current.content["resumen"] == "Resumen corregido de ensayo"
    assert saved.detail.version.work_state == "Editable"
    assert [r.number for r in saved.detail.history] == [1, 2]
    assert revision(store, team["F1"], team["V25"], 1).content == {}
    assert store.locked == [team["V25"]]
    _, entry = store.audit[-1]
    assert (entry.action, entry.object_id) == ("version.revision_saved", team["V25"])
    assert entry.changes == {"revision": 2, "fields": ["resumen"], "tags": []}


def test_cp_08_02_stale_revision_is_a_conflict_and_keeps_uno(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    """Annex C @CU08 @CT01: F1 and F2 open r1; F1 saves Uno; F2 proposes Dos."""
    store.give_task(team["V25"], team["F1"])
    store.give_task(team["V25"], team["F2"])
    save_revision(store, team["F1"], team["V25"], save(resumen="Uno"))
    audit_before = len(store.audit)
    with pytest.raises(Conflict):
        save_revision(store, team["F2"], team["V25"], save(resumen="Dos"))
    detail = version_detail(store, team["F1"], team["V25"])
    assert (detail.current.number, detail.current.content["resumen"]) == (2, "Uno")
    assert len(store.audit) == audit_before


def test_cp_08_03_without_active_task_nothing_changes(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(Forbidden, match="tarea activa"):
        save_revision(store, team["F1"], team["V25"], save())
    for status in ("Pendiente de revisión", "Completada", "Suspendida"):
        store.give_task(team["V25"], team["F1"], status)
        with pytest.raises(Forbidden):
            save_revision(store, team["F1"], team["V25"], save())
    assert [r.number for r in store.revisions(team["V25"])] == [1]
    assert store.audit == []


def test_direccion_also_needs_a_task_and_can_edit_with_one(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    """T-D (F-T): Dirección prepares its own content with a task."""
    with pytest.raises(Forbidden):
        save_revision(store, team["D1"], team["V25"], save())
    store.give_task(team["V25"], team["D1"])
    assert (
        save_revision(store, team["D1"], team["V25"], save()).detail.current.number == 2
    )


def test_practicantes_edit_assigned_compatible_versions(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["P1"])
    saved = save_revision(store, team["P1"], team["V25"], save())
    assert saved.detail.current.author_id == team["P1"]


def test_sensitivity_raised_after_assignment_denies_edit(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    high = store.add_version(sensitivity="alta")
    store.give_task(high, team["A1"])
    with pytest.raises(NotFound):
        save_revision(store, team["A1"], high, save())


def test_non_editable_or_blocked_versions_reject_saving(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    for version_id in (
        store.add_version(work_state="Pendiente de Validación"),
        store.add_version(work_state="Certificada"),
        store.add_version(blocked=True),
    ):
        store.give_task(version_id, team["F1"])
        with pytest.raises(Conflict):
            save_revision(store, team["F1"], version_id, save())
        assert len(store.revisions(version_id)) == 1


def test_unknown_or_invisible_version_is_not_found(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(NotFound):
        save_revision(store, team["F1"], uuid4(), save())
    with pytest.raises(NotFound):
        version_detail(store, team["P1"], team["V25"])
    with pytest.raises(NotFound):
        revision(store, team["F1"], team["V25"], 9)


def test_inactive_account_is_rejected(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["X1"])
    with pytest.raises(Exception) as failure:
        save_revision(store, team["X1"], team["V25"], save())
    assert type(failure.value).__name__ == "NotAuthenticated"


def test_f1_invalid_fields_are_reported_without_saving(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["F1"])
    with pytest.raises(ValidationFailed) as failure:
        save_revision(
            store, team["F1"], team["V25"], save(adopcion="Votación", voto="No aplica")
        )
    assert "voto_motivo" in failure.value.fields
    with pytest.raises(ValidationFailed) as failure:
        save_revision(store, team["F1"], team["V25"], save(tags=(uuid4(),)))
    assert "tag_ids" in failure.value.fields
    assert len(store.revisions(team["V25"])) == 1


def test_f3_retry_with_same_key_does_not_duplicate(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["F1"])
    store.give_task(team["V25"], team["F2"])
    key = uuid4()
    first = save_revision(store, team["F1"], team["V25"], save(key=key))
    again = save_revision(store, team["F1"], team["V25"], save(key=key))
    assert again.replayed
    assert again.detail.current.number == first.detail.current.number == 2
    assert len(store.revisions(team["V25"])) == 2
    with pytest.raises(Conflict):
        save_revision(store, team["F2"], team["V25"], save(key=key, expected=2))


def test_cp_08_05_applies_an_existing_tag_to_the_working_revision(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    agua = store.add_tag("Agua")
    store.give_task(team["V25"], team["F1"])
    saved = save_revision(store, team["F1"], team["V25"], save(tags=(agua, agua)))
    assert [tag.name for tag in saved.detail.current.tags] == ["Agua"]
    assert revision(store, team["F1"], team["V25"], 1).tags == ()
    assert store.audit[-1][1].changes["tags"] == ["Agua"]


def test_cp_08_04_direccion_creates_a_tag_available_for_selection(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    tag = create_tag(store, team["D1"], " Salud ")
    assert tag.name == "Salud"
    assert [t.name for t in list_tags(store, team["F1"])] == ["Salud"]
    _, entry = store.audit[-1]
    assert (entry.action, entry.object_id) == ("tag.created", tag.id)
    with pytest.raises(Conflict):
        create_tag(store, team["D1"], "salud")


def test_cp_08_06_funcionario_cannot_add_to_the_catalog(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    for name in ("F1", "A1", "P1"):
        with pytest.raises(Forbidden):
            create_tag(store, team[name], "Salud")
    assert store.catalog == {}
    assert store.audit == []


def test_invalid_tag_name_is_reported(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    with pytest.raises(ValidationFailed):
        create_tag(store, team["D1"], "  ")


def test_detail_says_whether_the_reader_may_edit(
    store: FakeVersionsStore, team: dict[str, UUID]
) -> None:
    store.give_task(team["V25"], team["F1"])
    assert version_detail(store, team["F1"], team["V25"]).editable_by_me
    assert not version_detail(store, team["F2"], team["V25"]).editable_by_me
    store.give_task(team["V25"], team["P1"], "Pendiente de revisión")
    detail = version_detail(store, team["P1"], team["V25"])
    assert not detail.editable_by_me
