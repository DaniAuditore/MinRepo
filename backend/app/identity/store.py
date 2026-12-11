from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from sqlalchemy import Connection, text

Role = Literal["Dirección", "Funcionario", "ACADE", "Pregrado"]
_ACCOUNT_FIELDS = "id, identifier, role, active, created_at"


@dataclass(frozen=True)
class Account:
    id: UUID
    identifier: str
    role: Role
    active: bool
    created_at: datetime


def lifecycle_lock(db: Connection) -> None:
    db.execute(text("SELECT pg_advisory_xact_lock(605280076, 1)"))


def lock_accounts(
    db: Connection, ids: set[UUID], *, exclusive: bool
) -> dict[UUID, Account]:
    lock = "UPDATE" if exclusive else "SHARE"
    rows = db.execute(
        text(
            f"SELECT {_ACCOUNT_FIELDS} FROM account WHERE id = ANY(:ids) ORDER BY id FOR {lock}"
        ),
        {"ids": sorted(ids)},
    ).mappings()
    return {row["id"]: Account(**row) for row in rows}


def insert_account(
    db: Connection, identifier: str, role: Role, password_hash: str
) -> Account | None:
    row = (
        db.execute(
            text(f"""INSERT INTO account (identifier, role, password_hash)
            VALUES (:identifier, :role, :password_hash)
            ON CONFLICT (identifier) DO NOTHING RETURNING {_ACCOUNT_FIELDS}"""),
            {"identifier": identifier, "role": role, "password_hash": password_hash},
        )
        .mappings()
        .one_or_none()
    )
    return Account(**row) if row is not None else None


def list_accounts(db: Connection) -> list[Account]:
    rows = db.execute(
        text(f"SELECT {_ACCOUNT_FIELDS} FROM account ORDER BY identifier")
    ).mappings()
    return [Account(**row) for row in rows]


def credential(db: Connection, identifier: str):
    return db.execute(
        text("SELECT id, password_hash FROM account WHERE identifier = :identifier"),
        {"identifier": identifier},
    ).one_or_none()


def session_owner(db: Connection, digest: bytes) -> UUID | None:
    return db.execute(
        text("SELECT account_id FROM auth_session WHERE digest = :digest"),
        {"digest": digest},
    ).scalar_one_or_none()


def valid_locked_session(
    db: Connection, digest: bytes, owner: UUID, *, exclusive: bool
) -> bool:
    lock = "UPDATE" if exclusive else "SHARE"
    row = db.execute(
        text(f"""SELECT expires_at, revoked_at FROM auth_session
            WHERE digest = :digest AND account_id = :owner FOR {lock}"""),
        {"digest": digest, "owner": owner},
    ).one_or_none()
    if row is None or row.revoked_at is not None:
        return False
    return row.expires_at > db.execute(text("SELECT clock_timestamp()")).scalar_one()


def insert_session(db: Connection, digest: bytes, owner: UUID, duration: int) -> None:
    db.execute(
        text("""INSERT INTO auth_session (digest, account_id, issued_at, expires_at)
            SELECT :digest, :owner, issued, issued + :duration * interval '1 second'
            FROM (SELECT clock_timestamp() AS issued) AS issue"""),
        {"digest": digest, "owner": owner, "duration": duration},
    )


def revoke_session(db: Connection, digest: bytes) -> None:
    db.execute(
        text(
            "UPDATE auth_session SET revoked_at = clock_timestamp() WHERE digest = :digest"
        ),
        {"digest": digest},
    )


def deactivate_account(db: Connection, target: UUID) -> Account:
    row = (
        db.execute(
            text(
                f"UPDATE account SET active = false WHERE id = :id RETURNING {_ACCOUNT_FIELDS}"
            ),
            {"id": target},
        )
        .mappings()
        .one()
    )
    db.execute(
        text("""UPDATE auth_session SET revoked_at = clock_timestamp()
            WHERE account_id = :id AND revoked_at IS NULL"""),
        {"id": target},
    )
    return Account(**row)
