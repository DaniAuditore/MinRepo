import os
from functools import lru_cache

from sqlalchemy import Engine, create_engine


def database_engine() -> Engine:
    return create_engine(os.environ["DATABASE_URL"], hide_parameters=True)


@lru_cache(maxsize=1)
def _application_engine() -> Engine:
    return database_engine()


def get_engine() -> Engine:
    """FastAPI dependency: one pooled engine per process, created on first use."""
    return _application_engine()
