import os
from urllib.parse import urlsplit

from fastapi import Request

from app.core.errors import Forbidden, NotAuthenticated
from app.identity.credentials import token_digest

SESSION_COOKIE = "psmr_session"


def require_trusted_mutation(request: Request) -> None:
    origin = os.getenv("PSMR_TRUSTED_ORIGIN")
    if (
        not origin
        or origin == "null"
        or request.headers.getlist("origin") != [origin]
        or request.headers.getlist("x-psmr-request") != ["1"]
    ):
        raise Forbidden()


def secure_cookie() -> bool:
    if os.getenv("PSMR_ALLOW_LOOPBACK_HTTP") != "1":
        return True
    origin = urlsplit(os.getenv("PSMR_TRUSTED_ORIGIN", ""))
    return not (
        origin.scheme == "http"
        and origin.hostname in {"127.0.0.1", "::1", "localhost"}
        and not (origin.path or origin.query or origin.fragment or origin.username)
    )


def session_digest(request: Request) -> bytes:
    digest = token_digest(request.cookies.get(SESSION_COOKIE))
    if digest is None:
        raise NotAuthenticated()
    return digest
