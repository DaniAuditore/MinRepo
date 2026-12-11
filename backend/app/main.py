from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from app.cdh_sessions.api import router as cdh_sessions_router
from app.core.errors import DomainError, domain_error_response
from app.records.api import router as records_router
from app.tasks.api import router as tasks_router

app = FastAPI()
app.add_exception_handler(DomainError, domain_error_response)
app.include_router(cdh_sessions_router)
app.include_router(records_router)
app.include_router(tasks_router)


class Health(BaseModel):
    status: Literal["ok"]


@app.get("/api/health")
def health() -> Health:
    return Health(status="ok")
