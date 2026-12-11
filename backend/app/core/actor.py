"""Authenticate browser requests inside the business transaction (ADR 007)."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Protocol
from uuid import UUID

from fastapi import Depends, Request
from sqlalchemy import Connection

from app.core.errors import NotAuthenticated
from app.identity.browser import require_trusted_mutation, session_digest
from app.identity.service import require_session
from app.identity.store import Role

AccountAuthorization = Callable[[Connection], UUID]


@dataclass(frozen=True)
class Actor:
    id: UUID
    role: Role


class ActorSource(Protocol):
    def load_active_actor(self, account_id: UUID) -> Actor | None: ...


def current_account_id(request: Request) -> AccountAuthorization:
    digest = session_digest(request)
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        require_trusted_mutation(request)
    return lambda transaction: require_session(transaction, digest).id


Authorization = Annotated[AccountAuthorization, Depends(current_account_id)]


def run_authorized[T](
    connection: Connection, authorize: AccountAuthorization, work: Callable[[UUID], T]
) -> T:
    actor = authorize(connection)
    result = work(actor)
    # Locks retain revocation/role ordering, but time can pass during an object lock.
    if authorize(connection) != actor:
        raise NotAuthenticated()
    return result


def require_actor(source: ActorSource, account_id: UUID) -> Actor:
    actor = source.load_active_actor(account_id)
    if actor is None:
        raise NotAuthenticated()
    return actor
