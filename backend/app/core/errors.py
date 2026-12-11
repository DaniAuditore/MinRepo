"""Domain failures and their single HTTP translation (ADR 007 status codes)."""

from fastapi import Request
from fastapi.responses import JSONResponse


class DomainError(Exception):
    status_code = 400
    default_message = "Operación rechazada"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)

    def body(self) -> dict[str, object]:
        return {"message": self.message}


class NotAuthenticated(DomainError):
    status_code = 401
    default_message = "Autenticación requerida"


class Forbidden(DomainError):
    status_code = 403
    default_message = "Operación no permitida para la cuenta actual"


class NotFound(DomainError):
    status_code = 404
    default_message = "Recurso no encontrado"


class Conflict(DomainError):
    status_code = 409
    default_message = "La operación entra en conflicto con el estado actual"


class ValidationFailed(DomainError):
    status_code = 422
    default_message = "Datos incompletos o incompatibles"

    def __init__(self, fields: dict[str, str], message: str | None = None) -> None:
        super().__init__(message)
        self.fields = dict(fields)

    def body(self) -> dict[str, object]:
        return {"message": self.message, "fields": self.fields}


def domain_error_response(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, DomainError)
    return JSONResponse(status_code=error.status_code, content={"detail": error.body()})
