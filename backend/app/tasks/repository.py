"""PostgreSQL store for F04/F06. Row locks serialize transitions on one task."""

from uuid import UUID

from sqlalchemy import Connection

from app.core.audit import write_audit

__all__ = ["suspend_open_tasks", "write_audit"]


def suspend_open_tasks(
    connection: Connection, account_id: UUID, actor_id: UUID
) -> list[UUID]:
    """RF-02.3 / RN-10 hook for F01 deactivation, inside its transaction."""
    raise NotImplementedError
