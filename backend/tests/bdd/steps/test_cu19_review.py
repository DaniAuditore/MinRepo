from pytest_bdd import given, scenarios, then, when

from tests.identity_support import browser, identity_db, login
from tests.integration.test_task_review import finish, new_task, review
from tests.integration.test_tasks import task_context

__all__ = ["browser", "identity_db", "task_context"]

scenarios("../features/task_review.feature")


@given("una tarea En curso asignada a A1", target_fixture="task_id")
def assigned(browser, task_context):
    _, _, assignment = task_context
    assert login(browser, "F1").status_code == 200
    return new_task(browser, assignment)


@when("A1 reporta que terminó el trabajo", target_fixture="report")
def report_finished(browser, task_id):
    assert login(browser, "A1").status_code == 200
    return finish(browser, task_id)


@then("la tarea queda Pendiente de revisión")
def pending(report):
    assert report.status_code == 200
    assert report.json()["state"] == "Pendiente de revisión"


@then("no queda Completada hasta la validación del funcionario")
def actual_review(browser, task_id):
    assert review(browser, task_id, "approve").status_code == 403
    assert login(browser, "F1").status_code == 200
    assert (
        browser.get(f"/api/tasks/{task_id}").json()["task"]["state"]
        == "Pendiente de revisión"
    )
    assert review(browser, task_id, "approve").json()["state"] == "Completada"
