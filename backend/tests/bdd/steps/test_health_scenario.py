from fastapi.testclient import TestClient
from httpx2 import Response
from pytest_bdd import scenarios, then, when

from app.main import app

scenarios("../features/health.feature")


@when("consulto el recurso de salud de la API", target_fixture="response")
def request_health() -> Response:
    with TestClient(app) as client:
        return client.get("/api/health", follow_redirects=False)


@then("recibo el código HTTP 200")
def check_http_status(response: Response) -> None:
    assert response.status_code == 200


@then('el cuerpo JSON indica que el estado es "ok"')
def check_health_body(response: Response) -> None:
    assert response.json() == {"status": "ok"}
