import pytest

from app.core.errors import ValidationFailed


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
    from app.records.version_content import merge_content

    with pytest.raises(ValidationFailed):
        merge_content({}, changes)


def test_editable_allows_incomplete_fields_and_consensus_removes_current_vote():
    from app.records.version_content import merge_content

    previous = {"adoption": "Votación", "chile_vote": "A favor", "summary": "Ensayo"}
    current = merge_content(previous, {"adoption": "Consenso"})
    assert current["summary"] == "Ensayo"
    assert current.get("chile_vote") is None
    assert previous["chile_vote"] == "A favor"
    assert merge_content({}, {"adoption": "Votación"})["adoption"] == "Votación"
