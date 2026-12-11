from datetime import UTC, datetime

import pytest

from app.core.errors import Forbidden, ValidationFailed


def test_account_scope_and_valid_period():
    from app.traceability.service import require_auditor, validate_period

    require_auditor("Dirección")
    with pytest.raises(Forbidden):
        require_auditor("Funcionario")
    now = datetime.now(UTC)
    validate_period(now, now)
    with pytest.raises(ValidationFailed):
        validate_period(now, datetime(2020, 1, 1, tzinfo=UTC))
    with pytest.raises(ValidationFailed):
        validate_period(datetime(2020, 1, 1), now)


def test_changes_use_a_sanitized_public_projection():
    from app.traceability.projection import public_changes

    assert public_changes(
        "account.create", {"role": "ACADE", "active": True, "password_hash": "fixture"}
    ) == {
        "role": "ACADE",
        "active": True,
    }
    assert public_changes("unrecognized.action", {"token": "fixture"}) == {}
    assert public_changes(
        "resolution_version.edited",
        {
            "fields": {
                "password": {"before": "secret", "after": "secret"},
                "summary": {
                    "before": "Anterior",
                    "after": "Actual",
                    "token": "fixture",
                },
            }
        },
    ) == {"fields": {"summary": {"before": "Anterior", "after": "Actual"}}}
