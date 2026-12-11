"""PostgreSQL store for F05 (CU-08). RED placeholder."""

from sqlalchemy import Connection

from app.core.audit import write_audit

__all__ = ["SqlVersionsStore", "write_audit"]


class SqlVersionsStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection
