from functools import lru_cache
from hashlib import sha256
from secrets import token_urlsafe

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

PASSWORD_MAX = 1024
NEW_PASSWORD_MIN = 12
SESSION_SECONDS = 8 * 60 * 60
_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    return hash_password(token_urlsafe(32))


def verify_password(password: str, stored_hash: str | None) -> bool:
    try:
        _hasher.verify(stored_hash or _dummy_hash(), password)
    except (InvalidHashError, VerificationError):
        return False
    return stored_hash is not None


def token_digest(token: str | None) -> bytes | None:
    if token is None or len(token) != 43 or not token.isascii():
        return None
    return sha256(token.encode("ascii")).digest()
