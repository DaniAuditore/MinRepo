import pytest

from app.core.errors import ValidationFailed
from app.records.version_content import merge_content


@pytest.mark.parametrize(
    "changes",
    [
        {"chile_vote": "A favor"},
        {"adoption": "Votación", "chile_vote": "No aplica"},
        {
            "adoption": "Votación",
            "chile_vote": "Abstención",
            "vote_reason": "No participó",
        },
    ],
)
def test_incompatible_vote_data_is_rejected(changes):
    with pytest.raises(ValidationFailed):
        merge_content({}, changes)


def test_editable_allows_incomplete_fields_and_consensus_removes_current_vote():
    previous = {"adoption": "Votación", "chile_vote": "A favor", "summary": "Ensayo"}
    current = merge_content(previous, {"adoption": "Consenso"})
    assert current["summary"] == "Ensayo"
    assert current.get("chile_vote") is None
    assert previous["chile_vote"] == "A favor"
    assert merge_content({}, {"adoption": "Votación"})["adoption"] == "Votación"


@pytest.mark.parametrize(
    ("field", "reason"),
    [
        ("historical_draft", "historical_draft_reason"),
        ("institutional_dialogue", "institutional_dialogue_reason"),
    ],
)
def test_unavailable_content_requires_reason_and_available_content_clears_it(
    field, reason
):
    unavailable = {field: "No disponible"}
    with pytest.raises(ValidationFailed) as error:
        merge_content({}, unavailable)
    assert set(error.value.fields) == {reason}

    previous = {**unavailable, reason: "Antecedente pendiente"}
    assert merge_content(previous, {}) == previous
    assert merge_content(previous, {field: "Disponible"}) == {field: "Disponible"}
    assert previous == {**unavailable, reason: "Antecedente pendiente"}
