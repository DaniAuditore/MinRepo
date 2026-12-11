"""Pure CU-08 rules: ficha dependencies (3.2.26, RN-07), access and catalog."""

from uuid import uuid4

import pytest

from app.core.actor import Actor
from app.core.errors import ValidationFailed
from app.versions.domain import (
    WorkVersion,
    can_manage_tags,
    can_read_version,
    changed_fields,
    edit_denial,
    validate_content,
    validate_tag_name,
)

F_V = {
    "estado": "activa",
    "resumen": "Seguimiento académico del agua",
    "periodicidad": "anual",
    "chile_core_group": False,
    "composicion_core_group": "No aplica",
    "copatrocinio": False,
    "nomenclatura_adoptada": "SIM/RES/2025/1",
    "borrador": "SIM/L/2025/1",
    "adopcion": "Votación",
    "voto": "A favor",
    "dialogo": "Coordinación de ensayo",
}


def fields_of(raw: dict[str, object]) -> dict[str, str]:
    with pytest.raises(ValidationFailed) as failure:
        validate_content(raw)
    return failure.value.fields


def test_complete_f_v_record_is_accepted_and_trimmed() -> None:
    content = validate_content({**F_V, "resumen": "  Resumen corregido de ensayo  "})
    assert content["resumen"] == "Resumen corregido de ensayo"
    assert content["voto"] == "A favor"
    assert set(content) == set(F_V) | {"voto_motivo"}


def test_editable_record_accepts_incomplete_progress() -> None:
    """3.2.27: incomplete progress is allowed while Editable."""
    content = validate_content({"resumen": "Avance parcial"})
    assert content["resumen"] == "Avance parcial"
    assert content["adopcion"] is None
    assert content["chile_core_group"] is None


def test_blank_text_is_stored_as_missing() -> None:
    assert validate_content({"resumen": "   "})["resumen"] is None


def test_unknown_or_ill_typed_fields_are_reported() -> None:
    fields = fields_of(
        {"titulo": "x", "estado": "cerrada", "copatrocinio": "sí", "resumen": 4}
    )
    assert set(fields) == {"titulo", "estado", "copatrocinio", "resumen"}


def test_text_longer_than_limit_is_rejected() -> None:
    assert "resumen" in fields_of({"resumen": "x" * 10_001})


def test_rn07_consensus_withdraws_the_current_vote() -> None:
    """CT-07: changing Votación to Consenso leaves no applicable vote."""
    content = validate_content({**F_V, "adopcion": "Consenso"})
    assert content["voto"] is None
    assert content["voto_motivo"] is None


def test_rn07_vote_without_votacion_is_withdrawn() -> None:
    content = validate_content({"voto": "En contra"})
    assert content["voto"] is None


def test_rn07_no_aplica_requires_a_reason() -> None:
    assert "voto_motivo" in fields_of({"adopcion": "Votación", "voto": "No aplica"})
    content = validate_content(
        {
            "adopcion": "Votación",
            "voto": "No aplica",
            "voto_motivo": "Chile no participó",
        }
    )
    assert content["voto_motivo"] == "Chile no participó"


def test_rn07_reason_only_with_no_aplica() -> None:
    fields = fields_of(
        {"adopcion": "Votación", "voto": "A favor", "voto_motivo": "No corresponde"}
    )
    assert "voto_motivo" in fields


def test_tag_names() -> None:
    assert validate_tag_name("  Salud ") == "Salud"
    for bad in (None, "", "   ", "x" * 81):
        with pytest.raises(ValidationFailed) as failure:
            validate_tag_name(bad)
        assert "name" in failure.value.fields


def test_rf_08_4_only_direccion_maintains_the_catalog() -> None:
    assert can_manage_tags("Dirección")
    for role in ("Funcionario", "ACADE", "Pregrado"):
        assert not can_manage_tags(role)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("role", "sensitivity", "assigned", "expected"),
    [
        ("Dirección", "alta", False, True),
        ("Funcionario", "alta", False, True),
        ("ACADE", "media", False, True),
        ("ACADE", "alta", True, False),
        ("Pregrado", "baja", False, False),
        ("Pregrado", "baja", True, True),
        ("Pregrado", "media", True, False),
    ],
)
def test_consultation_scope(
    role: str, sensitivity: str, assigned: bool, expected: bool
) -> None:
    assert can_read_version(role, sensitivity, assigned) is expected  # type: ignore[arg-type]


def version(**changes: object) -> WorkVersion:
    base: dict[str, object] = {
        "id": uuid4(),
        "resolution_id": uuid4(),
        "resolution_name": "Ensayo Agua",
        "item": "III",
        "sensitivity": "baja",
        "blocked": False,
        "year": 2025,
        "session_label": "Ordinaria 01/2025",
        "work_state": "Editable",
    }
    base.update(changes)
    return WorkVersion(**base)  # type: ignore[arg-type]


def test_rf_08_1_edit_preconditions() -> None:
    f1 = Actor(uuid4(), "Funcionario")
    assert edit_denial(f1, version(), active_task=True) is None
    assert edit_denial(f1, version(), active_task=False) == "task"
    assert edit_denial(f1, version(work_state="Certificada"), True) == "state"
    assert (
        edit_denial(f1, version(work_state="Pendiente de Validación"), True) == "state"
    )
    assert edit_denial(f1, version(blocked=True), True) == "blocked"
    acade = Actor(uuid4(), "ACADE")
    assert edit_denial(acade, version(sensitivity="alta"), True) == "sensitivity"
    director = Actor(uuid4(), "Dirección")
    assert edit_denial(director, version(), active_task=False) == "task"


def test_changed_fields_lists_only_differences() -> None:
    before = validate_content(F_V)
    after = validate_content({**F_V, "resumen": "Resumen corregido de ensayo"})
    assert changed_fields(before, after) == ["resumen"]
    assert changed_fields({}, validate_content({"resumen": "x"})) == ["resumen"]
