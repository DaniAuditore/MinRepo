import pytest

from tests.db_target import isolated_target

TARGET = "postgresql+psycopg://psmr_test@127.0.0.1:55432/psmr_test"


def test_accepts_dedicated_local_target() -> None:
    assert str(isolated_target(TARGET)) == TARGET


@pytest.mark.parametrize(
    "value",
    [
        TARGET.replace("127.0.0.1", "example.invalid"),
        TARGET.replace(":55432", ":5432"),
        TARGET.replace("/psmr_test", "/developer"),
        TARGET.replace("psmr_test@", "developer@"),
        TARGET.replace("postgresql+psycopg", "sqlite"),
        TARGET + "?hostaddr=192.0.2.1",
    ],
)
def test_rejects_other_targets_without_echoing_url(value: str) -> None:
    with pytest.raises(ValueError, match="^Refusing non-isolated TEST_DATABASE_URL$"):
        isolated_target(value)


def test_rejects_malformed_input_without_echoing_value() -> None:
    with pytest.raises(ValueError, match="^Invalid TEST_DATABASE_URL$"):
        isolated_target("not a URL")
