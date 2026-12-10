from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError


def isolated_target(value: str) -> URL:
    """Allow only the dedicated CI/local endpoint; never echo connection strings."""
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        raise ValueError("Invalid TEST_DATABASE_URL") from None

    if (
        url.drivername != "postgresql+psycopg"
        or url.host != "127.0.0.1"
        or url.port != 55432
        or url.database != "psmr_test"
        or url.username != "psmr_test"
        or url.query
    ):
        raise ValueError("Refusing non-isolated TEST_DATABASE_URL")
    return url
