"""PostgreSQL store for F03 (not implemented yet)."""

from sqlalchemy import Connection


class SqlRecordsStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection
