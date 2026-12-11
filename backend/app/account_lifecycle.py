"""Coordinate identity and task state in the account deactivation transaction."""

from uuid import UUID

from fastapi import APIRouter, Depends

from app.identity.api import Database, Session
from app.identity.browser import require_trusted_mutation
from app.identity.service import deactivate_account
from app.identity.store import Account
from app.tasks.repository import suspend_open_tasks

router = APIRouter(prefix="/api/accounts")


@router.post("/{target}/deactivate", dependencies=[Depends(require_trusted_mutation)])
def deactivate(target: UUID, digest: Session, engine: Database) -> Account:
    return deactivate_account(engine, digest, target, suspend_open_tasks)
