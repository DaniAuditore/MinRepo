"""CU-06 orchestration and authorized minimal consultation.

CP-06-01..03 (SRS p. 60); consultation scope SRS 2.3 / RF-03.2 (minimal list
needed to operate F03; it does not complete CU-03).
"""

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
from app.records.domain import DirectInput, validate_direct
from app.records.service import create_direct, list_resolutions, resolution_detail
from tests.unit.fakes import FakeRecordsStore


@pytest.fixture
def store() -> FakeRecordsStore:
    return FakeRecordsStore()


def cp_06_01(store: FakeRecordsStore) -> DirectInput:
    return DirectInput(
        name="Ensayo Salud",
        item="III",
        context="Seguimiento académico",
        reference="SIM/REF/2",
        sensitivity="media",
        year=2025,
        session_id=store.add_session(2025),
    )


def test_validate_direct_reports_every_missing_minimum() -> None:
    with pytest.raises(ValidationFailed) as error:
        validate_direct(DirectInput())
    assert set(error.value.fields) == {
        "name",
        "item",
        "context",
        "reference",
        "sensitivity",
    }


def test_cp_06_01_direct_creation_leaves_editable_uncertified_version(
    store: FakeRecordsStore,
) -> None:
    d1 = store.add("Dirección")
    data = cp_06_01(store)
    created = create_direct(store, d1, uuid4(), data)
    resolution = created.resolution
    assert not created.replayed
    assert (resolution.sensitivity, resolution.request_id) == ("media", None)
    [version] = resolution.versions
    assert (version.year, version.session_id, version.work_state) == (
        2025,
        data.session_id,
        "Editable",
    )
    assert version.session_label == "Ordinaria 01/2025"
    assert store.actions() == ["resolution.created", "resolution_version.created"]


def test_cp_06_02_missing_sensitivity_creates_nothing(store: FakeRecordsStore) -> None:
    d1 = store.add("Dirección")
    with pytest.raises(ValidationFailed) as error:
        create_direct(store, d1, uuid4(), replace(cp_06_01(store), sensitivity=None))
    assert set(error.value.fields) == {"sensitivity"}
    assert not store.resolutions and not store.audit


def test_direct_creation_requires_period(store: FakeRecordsStore) -> None:
    d1 = store.add("Dirección")
    data = replace(cp_06_01(store), year=None, session_id=None)
    with pytest.raises(ValidationFailed) as error:
        create_direct(store, d1, uuid4(), data)
    assert set(error.value.fields) == {"year", "session_id"}
    with pytest.raises(ValidationFailed) as error:
        create_direct(store, d1, uuid4(), replace(data, session_id=uuid4()))
    assert set(error.value.fields) == {"session_id"}
    assert not store.resolutions


@pytest.mark.parametrize("role", ["Funcionario", "ACADE", "Pregrado"])
def test_cp_06_03_only_direccion_creates_directly(
    store: FakeRecordsStore, role: str
) -> None:
    actor = store.add(role)
    with pytest.raises(Forbidden):
        create_direct(store, actor, uuid4(), cp_06_01(store))
    assert not store.resolutions


def test_inactive_direccion_is_rejected(store: FakeRecordsStore) -> None:
    x = store.add("Dirección", active=False)
    with pytest.raises(NotAuthenticated):
        create_direct(store, x, uuid4(), cp_06_01(store))


def test_retry_with_same_key_returns_the_same_resolution(
    store: FakeRecordsStore,
) -> None:
    d1, d2 = store.add("Dirección"), store.add("Dirección")
    data, key = cp_06_01(store), uuid4()
    first = create_direct(store, d1, key, data)
    again = create_direct(store, d1, key, data)
    assert again.replayed and again.resolution.id == first.resolution.id
    assert len(store.resolutions) == 1
    with pytest.raises(Conflict):
        create_direct(store, d2, key, data)
    with pytest.raises(Conflict):
        create_direct(store, d1, key, replace(data, name="Otro registro"))
    assert store.actions().count("resolution.created") == 1


def seeded(store: FakeRecordsStore) -> dict[str, UUID]:
    d1 = store.add("Dirección")
    base = cp_06_01(store)
    return {
        level: create_direct(
            store, d1, uuid4(), replace(base, name=f"Ensayo {level}", sensitivity=level)
        ).resolution.id
        for level in ("baja", "media", "alta")
    }


def test_consultation_is_limited_by_sensitivity(store: FakeRecordsStore) -> None:
    ids = seeded(store)
    f1, a1, p1 = store.add("Funcionario"), store.add("ACADE"), store.add("Pregrado")
    assert {r.id for r in list_resolutions(store, f1)} == set(ids.values())
    assert {r.id for r in list_resolutions(store, a1)} == {ids["baja"], ids["media"]}
    assert list_resolutions(store, p1) == []
    assert resolution_detail(store, a1, ids["media"]).id == ids["media"]
    for outsider, level in ((a1, "alta"), (p1, "baja")):
        with pytest.raises(NotFound):
            resolution_detail(store, outsider, ids[level])
    with pytest.raises(NotFound):
        resolution_detail(store, f1, uuid4())
