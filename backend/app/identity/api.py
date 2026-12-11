from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from sqlalchemy import Engine

from app.core.database import get_engine
from app.identity import service
from app.identity.browser import (
    SESSION_COOKIE,
    require_trusted_mutation,
    secure_cookie,
    session_digest,
)
from app.identity.credentials import SESSION_SECONDS
from app.identity.input import Credentials, NewAccount
from app.identity.store import Account

router = APIRouter(prefix="/api")
Database = Annotated[Engine, Depends(get_engine)]
Session = Annotated[bytes, Depends(session_digest)]
_MUTATION = [Depends(require_trusted_mutation)]


@router.post("/auth/login", dependencies=_MUTATION)
def login(data: Credentials, response: Response, engine: Database) -> Account:
    secure = secure_cookie()
    account, token = service.login(
        engine, data.identifier, data.password.get_secret_value()
    )
    response.set_cookie(
        SESSION_COOKIE, token, max_age=SESSION_SECONDS, secure=secure, httponly=True
    )
    response.headers["Cache-Control"] = "no-store"
    return account


@router.get("/auth/me")
def current_account(digest: Session, response: Response, engine: Database) -> Account:
    with engine.begin() as connection:
        account = service.require_session(connection, digest)
    response.headers["Cache-Control"] = "no-store"
    return account


@router.post("/auth/logout", status_code=204, dependencies=_MUTATION)
def logout(digest: Session, engine: Database) -> Response:
    secure = secure_cookie()
    service.logout(engine, digest)
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, secure=secure, httponly=True)
    return response


@router.get("/accounts")
def accounts(digest: Session, response: Response, engine: Database) -> list[Account]:
    response.headers["Cache-Control"] = "no-store"
    return service.list_accounts(engine, digest)


@router.post("/accounts", status_code=201, dependencies=_MUTATION)
def create_account(data: NewAccount, digest: Session, engine: Database) -> Account:
    return service.create_account(
        engine, digest, data.identifier, data.role, data.password.get_secret_value()
    )


@router.post("/accounts/{target}/deactivate", dependencies=_MUTATION)
def deactivate_account(target: UUID, digest: Session, engine: Database) -> Account:
    return service.deactivate_account(engine, digest, target)
