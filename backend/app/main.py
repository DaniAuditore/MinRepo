from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.account_lifecycle import router as account_lifecycle_router
from app.cdh_sessions.api import router as cdh_sessions_router
from app.core.errors import DomainError, domain_error_response
from app.identity.api import router as identity_router
from app.records.api import router as records_router
from app.records.version_api import router as version_router
from app.tasks.api import router as tasks_router
from app.traceability.api import router as traceability_router

app = FastAPI()
app.add_exception_handler(DomainError, domain_error_response)
app.include_router(identity_router)
app.include_router(account_lifecycle_router)
app.include_router(cdh_sessions_router)
app.include_router(records_router)
app.include_router(version_router)
app.include_router(tasks_router)
app.include_router(traceability_router)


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
