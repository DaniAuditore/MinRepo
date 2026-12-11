from collections.abc import Callable
from secrets import token_urlsafe
from uuid import UUID

from sqlalchemy import Connection, Engine, text

from app.core.audit import AuditEntry, write_audit
from app.core.errors import Conflict, Forbidden, NotAuthenticated, NotFound
from app.identity import store
from app.identity.credentials import (
    SESSION_SECONDS,
    hash_password,
    token_digest,
    verify_password,
)
from app.identity.store import Account, Role


def bootstrap_director(engine: Engine, identifier: str, password: str) -> Account:
    with engine.begin() as db:
        store.lifecycle_lock(db)
        if db.execute(text("SELECT EXISTS (SELECT 1 FROM account)")).scalar_one():
            raise Conflict("La provisión inicial requiere una base sin cuentas")
        account = store.insert_account(
            db, identifier, "Dirección", hash_password(password)
        )
        assert account is not None
        write_audit(
            db,
            None,
            AuditEntry(
                "account.bootstrap",
                "account",
                account.id,
                changes={"source": "local_cli"},
            ),
        )
    return account


def login(engine: Engine, identifier: str, password: str) -> tuple[Account, str]:
    with engine.begin() as db:
        credential = store.credential(db, identifier)
        if not verify_password(
            password, credential.password_hash if credential else None
        ):
            raise NotAuthenticated()
        account = store.lock_accounts(db, {credential.id}, exclusive=True).get(
            credential.id
        )
        if account is None or not account.active:
            raise NotAuthenticated()
        token = token_urlsafe(32)
        digest = token_digest(token)
        assert digest is not None
        store.insert_session(db, digest, account.id, SESSION_SECONDS)
    return account, token


def _locked_session(
    db: Connection, digest: bytes, *, target: UUID | None = None, logout: bool = False
) -> tuple[Account, Account | None]:
    owner = store.session_owner(db, digest)
    if owner is None:
        raise NotAuthenticated()
    account_ids = {owner} if target is None else {owner, target}
    accounts = store.lock_accounts(db, account_ids, exclusive=target is not None)
    actor = accounts.get(owner)
    if (
        actor is None
        or not actor.active
        or not store.valid_locked_session(db, digest, owner, exclusive=logout)
    ):
        raise NotAuthenticated()
    return actor, accounts.get(target) if target is not None else None


def require_session(db: Connection, digest: bytes) -> Account:
    actor, _ = _locked_session(db, digest)
    return actor


def logout(engine: Engine, digest: bytes) -> None:
    with engine.begin() as db:
        _locked_session(db, digest, logout=True)
        store.revoke_session(db, digest)


def _require_director(actor: Account) -> None:
    if actor.role != "Dirección":
        raise Forbidden()


def list_accounts(engine: Engine, digest: bytes) -> list[Account]:
    with engine.begin() as db:
        _require_director(require_session(db, digest))
        return store.list_accounts(db)


def create_account(
    engine: Engine, digest: bytes, identifier: str, role: Role, password: str
) -> Account:
    with engine.begin() as db:
        store.lifecycle_lock(db)
        actor = require_session(db, digest)
        _require_director(actor)
        account = store.insert_account(db, identifier, role, hash_password(password))
        if account is None:
            raise Conflict("Ya existe una cuenta con ese identificador")
        write_audit(
            db,
            actor.id,
            AuditEntry(
                "account.create",
                "account",
                account.id,
                changes={"role": role, "active": True},
            ),
        )
    return account


def deactivate_account(
    engine: Engine,
    digest: bytes,
    target: UUID,
    suspend_work: Callable[[Connection, UUID, UUID], None],
) -> Account:
    with engine.begin() as db:
        store.lifecycle_lock(db)
        actor, account = _locked_session(db, digest, target=target)
        _require_director(actor)
        if account is None:
            raise NotFound()
        if not account.active:
            return account
        if (
            account.role == "Dirección"
            and db.execute(
                text("SELECT count(*) FROM account WHERE active AND role = 'Dirección'")
            ).scalar_one()
            <= 1
        ):
            raise Conflict(
                "No se puede desactivar la última cuenta activa de Dirección"
            )
        account = store.deactivate_account(db, target)
        suspend_work(db, actor.id, target)
        write_audit(
            db,
            actor.id,
            AuditEntry(
                "account.deactivate", "account", target, changes={"active": False}
            ),
        )
    return account
