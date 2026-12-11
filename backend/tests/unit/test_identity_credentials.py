from secrets import token_urlsafe

import pytest
from pydantic import ValidationError

from app.identity.browser import secure_cookie
from app.identity.credentials import hash_password, token_digest, verify_password
from app.identity.input import NewCredentials


def test_passwords_are_salted_and_unknown_credentials_never_verify():
    password = "synthetic-unit-password"
    stored = hash_password(password)
    assert stored.startswith("$argon2id$")
    assert stored != hash_password(password)
    assert verify_password(password, stored)
    assert not verify_password("incorrect", stored)
    assert not verify_password(password, None)
    assert not verify_password(password, "invalid-encoded-hash")


def test_session_digest_rejects_missing_or_malformed_cookies():
    token = token_urlsafe(32)
    assert len(token_digest(token)) == 32
    assert token_digest(None) is None
    assert token_digest("short") is None
    assert token_digest("¡" * 43) is None


@pytest.mark.parametrize(
    ("origin", "opt_in", "secure"),
    [
        ("http://127.0.0.1:5173", None, True),
        ("http://127.0.0.1:5173", "1", False),
        ("http://localhost:5173", "1", False),
        ("http://psmr.test", "1", True),
        ("https://localhost:5173", "1", True),
    ],
)
def test_insecure_cookie_is_explicit_and_loopback_only(
    monkeypatch, origin, opt_in, secure
):
    monkeypatch.setenv("PSMR_TRUSTED_ORIGIN", origin)
    if opt_in is None:
        monkeypatch.delenv("PSMR_ALLOW_LOOPBACK_HTTP", raising=False)
    else:
        monkeypatch.setenv("PSMR_ALLOW_LOOPBACK_HTTP", opt_in)
    assert secure_cookie() is secure


def test_invalid_bootstrap_input_does_not_echo_the_password():
    with pytest.raises(ValidationError) as error:
        NewCredentials(identifier="D\x001", password="sensitive")
    assert "sensitive" not in str(error.value)
