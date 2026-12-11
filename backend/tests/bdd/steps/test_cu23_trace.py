from pytest_bdd import given, scenarios, then, when

from tests.identity_support import browser, identity_db, login
from tests.integration.test_tasks import task_context

__all__ = ["browser", "identity_db", "task_context"]

scenarios("../features/traceability.feature")


@given("que existe una resolución baja y F1 inició sesión", target_fixture="resolution")
def login_staff(browser, task_context):
    _, resolution, _ = task_context
    assert login(browser, "F1").status_code == 200
    return resolution


@when("F1 consulta auditoría global", target_fixture="global_access")
def global_access(browser):
    return browser.get("/api/audit")


@then("PSMR deniega la vista global pero muestra el historial de esa resolución")
def history(browser, resolution, global_access):
    assert global_access.status_code == 403
    result = browser.get(f"/api/history/resolution/{resolution['id']}")
    assert result.status_code == 200
    events = result.json()["events"]
    assert any(
        event["object_id"] == resolution["versions"][0]["id"] for event in events
    )
    assert all(event["actor"] == "D1" for event in events)
