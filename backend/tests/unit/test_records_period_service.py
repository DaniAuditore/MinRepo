"""CU-07 orchestration. CP-07-01..04 (SRS p. 61); RN-02, RN-10 (pp. 20-21)."""

from uuid import UUID, uuid4

import pytest

from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.records.domain import DirectInput
from app.records.service import add_period, create_direct
from tests.unit.fakes import FakeRecordsStore


@pytest.fixture
def store() -> FakeRecordsStore:
    return FakeRecordsStore()


@pytest.fixture
def rb(store: FakeRecordsStore) -> UUID:
    """F-R RB: low resolution Ensayo Agua, item III, with V25 (2025/S25)."""
    d1 = store.add("Dirección")
    store.s25 = store.add_session(2025)  # type: ignore[attr-defined]
    store.s24 = store.add_session(2024)  # type: ignore[attr-defined]
    data = DirectInput(
        name="Ensayo Agua",
        item="III",
        context="Seguimiento académico del agua",
        reference="SIM/REF/2",
        sensitivity="baja",
        year=2025,
        session_id=store.s25,  # type: ignore[attr-defined]
    )
    return create_direct(store, d1, uuid4(), data).resolution.id


def test_cp_07_01_funcionario_adds_period_without_touching_others(
    store: FakeRecordsStore, rb: UUID
) -> None:
    f1 = store.add("Funcionario")
    before = store.resolutions[rb].versions
    version = add_period(store, f1, rb, 2024, store.s24)  # type: ignore[attr-defined]
    assert (version.year, version.work_state) == (2024, "Editable")
    after = store.resolutions[rb].versions
    assert after[: len(before)] == before and len(after) == 2
    assert store.actions()[-1] == "resolution_version.created"


def test_direccion_may_add_period_and_year_comes_from_session(
    store: FakeRecordsStore, rb: UUID
) -> None:
    d2 = store.add("Dirección")
    version = add_period(store, d2, rb, None, store.s24)  # type: ignore[attr-defined]
    assert version.year == 2024


def test_cp_07_02_duplicate_period_is_rejected(
    store: FakeRecordsStore, rb: UUID
) -> None:
    f1 = store.add("Funcionario")
    with pytest.raises(Conflict):
        add_period(store, f1, rb, 2025, store.s25)  # type: ignore[attr-defined]
    assert len(store.resolutions[rb].versions) == 1


@pytest.mark.parametrize("role", ["ACADE", "Pregrado"])
def test_cp_07_03_interns_cannot_add_period(
    store: FakeRecordsStore, rb: UUID, role: str
) -> None:
    intern = store.add(role)
    with pytest.raises(Forbidden):
        add_period(store, intern, rb, 2024, store.s24)  # type: ignore[attr-defined]
    assert len(store.resolutions[rb].versions) == 1


def test_cp_07_04_nonexistent_session_is_rejected(
    store: FakeRecordsStore, rb: UUID
) -> None:
    f1 = store.add("Funcionario")
    with pytest.raises(ValidationFailed) as error:
        add_period(store, f1, rb, 2026, uuid4())
    assert set(error.value.fields) == {"session_id"}
    assert len(store.resolutions[rb].versions) == 1


def test_missing_session_or_mismatched_year_is_rejected(
    store: FakeRecordsStore, rb: UUID
) -> None:
    f1 = store.add("Funcionario")
    with pytest.raises(ValidationFailed) as error:
        add_period(store, f1, rb, 2024, None)
    assert set(error.value.fields) == {"session_id"}
    with pytest.raises(ValidationFailed) as error:
        add_period(store, f1, rb, 2023, store.s24)  # type: ignore[attr-defined]
    assert set(error.value.fields) == {"year"}


@pytest.mark.parametrize(
    "change", [{"locked": True}, {"lifecycle": "Inactiva"}], ids=["locked", "inactive"]
)
def test_blocked_resolution_rejects_new_period(
    store: FakeRecordsStore, rb: UUID, change: dict[str, object]
) -> None:
    f1 = store.add("Funcionario")
    store.set_resolution(rb, **change)
    with pytest.raises(Conflict):
        add_period(store, f1, rb, 2024, store.s24)  # type: ignore[attr-defined]
    assert len(store.resolutions[rb].versions) == 1


def test_unknown_resolution_is_not_found(store: FakeRecordsStore, rb: UUID) -> None:
    f1 = store.add("Funcionario")
    with pytest.raises(NotFound):
        add_period(store, f1, uuid4(), 2024, store.s24)  # type: ignore[attr-defined]
