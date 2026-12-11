import pytest

from app.core.errors import Forbidden


@pytest.mark.parametrize(
    ("role", "responsible", "same_account", "sensitivity"),
    [
        ("Funcionario", "Funcionario", False, "baja"),
        ("ACADE", "ACADE", True, "baja"),
        ("Dirección", "Pregrado", False, "media"),
        ("Dirección", "ACADE", False, "alta"),
        ("Dirección", "Pregrado", False, None),
    ],
)
def test_assignment_requires_role_and_sensitivity_compatibility(
    role, responsible, same_account, sensitivity
):
    from app.tasks.domain import authorize_assignment

    with pytest.raises(Forbidden):
        authorize_assignment(role, responsible, same_account, sensitivity)


@pytest.mark.parametrize(
    ("role", "responsible", "same_account", "sensitivity"),
    [
        ("Funcionario", "Funcionario", True, "alta"),
        ("Funcionario", "ACADE", False, "media"),
        ("Dirección", "Pregrado", False, "baja"),
        ("Dirección", "Funcionario", False, None),
    ],
)
def test_assignment_accepts_compatible_work(
    role, responsible, same_account, sensitivity
):
    from app.tasks.domain import authorize_assignment

    authorize_assignment(role, responsible, same_account, sensitivity)
