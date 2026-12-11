from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.errors import DomainError, domain_error_response
from app.identity.api import router as identity_router

app = FastAPI()
app.add_exception_handler(DomainError, domain_error_response)
app.include_router(identity_router)


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, error: RequestValidationError) -> JSONResponse:
    fields = {
        ".".join(str(part) for part in item["loc"][1:]): "Valor inválido o requerido"
        for item in error.errors()
        if item["type"] not in {"extra_forbidden", "json_invalid"}
    }
    return JSONResponse(
        status_code=422,
        content={"detail": {"message": "Datos inválidos", "fields": fields}},
    )


class Health(BaseModel):
    status: Literal["ok"]


@app.get("/api/health")
def health() -> Health:
    return Health(status="ok")
