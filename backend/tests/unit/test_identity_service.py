from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.errors import Conflict, Forbidden, NotAuthenticated, NotFound
from app.identity import service
from app.identity.credentials import SESSION_SECONDS, hash_password, token_digest
from app.identity.store import Account


@pytest.fixture
def identity_store(monkeypatch):
    director = Account(uuid4(), "D1", "Dirección", True, datetime.now(UTC))
    intern = Account(uuid4(), "A1", "ACADE", True, datetime.now(UTC))
    users = {actor.id: actor for actor in (director, intern)}
    events = []
    sessions = {}
    revoked = []
    owner = {b"director": director.id, b"intern": intern.id}

    def insert_account(db, identifier, role, password_hash):
        if any(actor.identifier == identifier for actor in users.values()):
            return None
        account = Account(uuid4(), identifier, role, True, datetime.now(UTC))
        users[account.id] = account
        return account

    def deactivate(db, target):
        users[target] = replace(users[target], active=False)
        return users[target]

    def scalar(statement):
        active_directors = sum(
            actor.active and actor.role == "Dirección" for actor in users.values()
        )
        return SimpleNamespace(scalar_one=lambda: active_directors)

    monkeypatch.setattr(
        service.store, "session_owner", lambda db, digest: owner.get(digest)
    )
    monkeypatch.setattr(
        service.store,
        "lock_accounts",
        lambda db, ids, *, exclusive: {key: users[key] for key in ids & users.keys()},
    )
    monkeypatch.setattr(
        service.store,
        "valid_locked_session",
        lambda db, digest, owner, *, exclusive: digest not in revoked,
    )
    monkeypatch.setattr(
        service.store, "revoke_session", lambda db, digest: revoked.append(digest)
    )
    monkeypatch.setattr(service.store, "lifecycle_lock", lambda db: None)
    monkeypatch.setattr(service.store, "list_accounts", lambda db: list(users.values()))
    monkeypatch.setattr(service.store, "insert_account", insert_account)
    monkeypatch.setattr(service.store, "deactivate_account", deactivate)
    monkeypatch.setattr(
        service.store,
        "insert_session",
        lambda db, digest, owner, duration: sessions.update(
            {digest: (owner, duration)}
        ),
    )
    monkeypatch.setattr(
        service, "write_audit", lambda db, actor, entry: events.append((actor, entry))
    )
    db = SimpleNamespace(execute=scalar)
    engine = SimpleNamespace(begin=lambda: nullcontext(db))
    return SimpleNamespace(
        director=director,
        intern=intern,
        users=users,
        events=events,
        sessions=sessions,
        db=db,
        engine=engine,
    )


def test_login_issues_only_a_digest_and_rejects_unusable_credentials(
    monkeypatch, identity_store
):
    env = identity_store
    password = "synthetic password for login"
    cred = SimpleNamespace(id=env.intern.id, password_hash=hash_password(password))
    monkeypatch.setattr(
        service.store, "credential", lambda db, name: cred if name == "A1" else None
    )

    for name, secret in [("missing", password), ("A1", "incorrect")]:
        with pytest.raises(NotAuthenticated):
            service.login(env.engine, name, secret)
        assert env.sessions == {}

    actor, token = service.login(env.engine, "A1", password)
    assert actor == env.intern
    assert env.sessions == {token_digest(token): (env.intern.id, SESSION_SECONDS)}
    env.users[env.intern.id] = replace(env.intern, active=False)
    with pytest.raises(NotAuthenticated):
        service.login(env.engine, "A1", password)
    assert len(env.sessions) == 1


def test_session_is_checked_on_access_and_after_revocation(identity_store):
    env = identity_store
    assert service.require_session(env.db, b"intern") == env.intern
    with pytest.raises(NotAuthenticated):
        service.require_session(env.db, b"unknown")
    service.logout(env.engine, b"intern")
    with pytest.raises(NotAuthenticated):
        service.require_session(env.db, b"intern")
    env.users[env.director.id] = replace(env.director, active=False)
    with pytest.raises(NotAuthenticated):
        service.require_session(env.db, b"director")


def test_account_creation_is_director_only_and_audited_once(identity_store):
    env = identity_store
    with pytest.raises(Forbidden):
        service.list_accounts(env.engine, b"intern")
    with pytest.raises(Forbidden):
        service.create_account(
            env.engine, b"intern", "P1", "Pregrado", "synthetic secret"
        )
    created = service.create_account(
        env.engine, b"director", "P1", "Pregrado", "synthetic secret"
    )
    with pytest.raises(Conflict):
        service.create_account(
            env.engine, b"director", "P1", "Pregrado", "synthetic secret"
        )
    assert service.list_accounts(env.engine, b"director") == [
        env.director,
        env.intern,
        created,
    ]
    [(actor, entry)] = env.events
    assert (actor, entry.action, entry.object_id, entry.changes) == (
        env.director.id,
        "account.create",
        created.id,
        {"role": "Pregrado", "active": True},
    )


def test_deactivation_protects_last_director_and_replays_without_another_event(
    identity_store,
):
    env = identity_store
    suspended = []

    def suspend(db, actor, target):
        suspended.append((actor, target))

    with pytest.raises(NotFound):
        service.deactivate_account(env.engine, b"director", uuid4(), suspend)
    with pytest.raises(Conflict):
        service.deactivate_account(env.engine, b"director", env.director.id, suspend)
    assert env.events == suspended == []
    first = service.deactivate_account(env.engine, b"director", env.intern.id, suspend)
    assert first.active is False
    assert (
        service.deactivate_account(env.engine, b"director", env.intern.id, suspend)
        == first
    )
    assert suspended == [(env.director.id, env.intern.id)]
    assert [(event.action, event.object_id) for _, event in env.events] == [
        ("account.deactivate", env.intern.id),
    ]
