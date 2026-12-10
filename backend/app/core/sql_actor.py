"""PostgreSQL actor lookup shared by business stores."""

from uuid import UUID

from sqlalchemy import Connection, text

from app.core.actor import Actor

# FOR SHARE serializes with F01 account deactivation (FOR UPDATE, ADR 007):
# a concurrent deactivation either commits first (actor rejected) or waits.
_ACTIVE_ACTOR = text("SELECT id, role FROM account WHERE id = :id AND active FOR SHARE")


def load_active_actor(connection: Connection, account_id: UUID) -> Actor | None:
    row = connection.execute(_ACTIVE_ACTOR, {"id": account_id}).one_or_none()
    return None if row is None else Actor(id=row.id, role=row.role)
