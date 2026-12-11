"""Authenticated actor contract shared by business modules.

Contract for F01 integration: ``current_account_id`` is the only HTTP
dependency business routers use. F01 replaces its body with the session-cookie
lookup (ADR 007). Until then it denies every request: there is no permissive
stub. Business services never trust a role from the client; they reload the
account inside their own transaction with ``require_actor``.
"""

from dataclasses import dataclass
from typing import Literal, Protocol
from uuid import UUID

from app.core.errors import NotAuthenticated

Role = Literal["Dirección", "Funcionario", "ACADE", "Pregrado"]


@dataclass(frozen=True)
class Actor:
    id: UUID
    role: Role


class ActorSource(Protocol):
    def load_active_actor(self, account_id: UUID) -> Actor | None: ...


def current_account_id() -> UUID:
    raise NotAuthenticated()


def require_actor(source: ActorSource, account_id: UUID) -> Actor:
    actor = source.load_active_actor(account_id)
    if actor is None:
        raise NotAuthenticated()
    return actor
