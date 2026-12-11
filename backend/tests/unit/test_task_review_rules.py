import pytest

from app.core.errors import Conflict, ValidationFailed


def test_reviewer_can_return_with_a_reason_and_close_only_reviewable_work():
    from app.tasks.domain import reviewed_state

    assert (
        reviewed_state("Pendiente de revisión", "return", False, "Corrección")
        == "En curso"
    )
    assert (
        reviewed_state("Pendiente de revisión", "approve", False, None) == "Completada"
    )
    assert reviewed_state("En curso", "approve", True, None) == "Completada"
    with pytest.raises(ValidationFailed):
        reviewed_state("Pendiente de revisión", "return", False, " ")
    with pytest.raises(Conflict):
        reviewed_state("En curso", "approve", False, None)
    with pytest.raises(Conflict):
        reviewed_state("Suspendida", "approve", True, None)
