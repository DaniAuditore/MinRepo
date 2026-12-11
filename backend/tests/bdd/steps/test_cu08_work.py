from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from tests.identity_support import browser, identity_db, login
from tests.integration.test_tasks import task_context
from tests.integration.test_version_work import grant, save, work_path

__all__ = ["browser", "identity_db", "task_context"]

scenarios("../features/version_work.feature")


@given(
    "que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas",
    target_fixture="opened",
)
def open_work(browser, task_context):
    accounts, _, assignment = task_context
    path = work_path(assignment)
    for who in ("F1", "F2"):
        grant(browser, assignment, accounts[who])
    for who in ("F1", "F2"):
        assert login(browser, who).status_code == 200
        assert browser.get(path).json()["number"] == 1
    return path


@given("F1 guardó un cambio")
def first_save(browser, opened):
    assert login(browser, "F1").status_code == 200
    assert save(browser, opened, 1, summary="Uno").status_code == 200


@when("F2 intenta guardar sobre la revisión anterior", target_fixture="stale")
def stale_save(browser, opened):
    assert login(browser, "F2").status_code == 200
    return save(browser, opened, 1, summary="Dos")


@then("PSMR informa un conflicto")
def conflict(stale):
    assert stale.status_code == 409


@then("el cambio de F1 no es sobrescrito")
def preserved(identity_db, task_context):
    _, _, assignment = task_context
    with identity_db.connect() as db:
        rows = db.execute(
            text("""SELECT number, content->>'summary' AS summary
            FROM version_revision WHERE version_id=:id ORDER BY number"""),
            {"id": assignment["version_id"]},
        ).all()
    assert rows == [(1, None), (2, "Uno")]
