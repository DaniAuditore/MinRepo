"""Business audit entries written in the same transaction as the change."""

from dataclasses import dataclass, field
from uuid import UUID

from sqlalchemy import Connection, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import bindparam


@dataclass(frozen=True)
class AuditEntry:
    action: str
    object_type: str
    object_id: UUID
    reason: str | None = None
    changes: dict[str, object] = field(default_factory=dict)
    operation_key: UUID | None = None


_INSERT = text(
    "INSERT INTO audit_event "
    "(actor_id, action, object_type, object_id, reason, changes, operation_key) "
    "VALUES (:actor_id, :action, :object_type, :object_id, :reason, :changes, :operation_key)"
).bindparams(bindparam("changes", type_=JSONB))


def write_audit(
    connection: Connection, actor_id: UUID | None, entry: AuditEntry
) -> None:
    connection.execute(
        _INSERT,
        {
            "actor_id": actor_id,
            "action": entry.action,
            "object_type": entry.object_type,
            "object_id": entry.object_id,
            "reason": entry.reason,
            "changes": entry.changes,
            "operation_key": entry.operation_key,
        },
    )
