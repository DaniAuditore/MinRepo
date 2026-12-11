from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from tests.identity_support import MUTATION, browser, identity_db, login
from tests.integration.test_tasks import task_context
from tests.integration.test_version_work import grant, save, work_path
from tests.support.certified_work import certified_history, certified_work

__all__ = ["browser", "certified_work", "identity_db", "task_context"]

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


@given(
    "que V25 conserva un certificado vigente y una copia Editable",
    target_fixture="previous_certificate",
)
def previous_certificate(identity_db, certified_work):
    snapshot = certified_history(identity_db, certified_work)
    (state, reference), [(certificate, _, revision)], _ = snapshot
    assert state == "Editable"
    assert str(reference) == certificate["id"]
    assert revision["number"] == 2
    return snapshot


@when("Dirección crea Salud y consulta el catálogo", target_fixture="catalog")
def create_health_tag(browser):
    created = browser.post("/api/tags", headers=MUTATION, json={"name": "Salud"})
    assert created.status_code == 201
    return created.json(), browser.get("/api/tags")


@then("Salud está disponible para selección")
def health_available(catalog):
    created, listed = catalog
    assert listed.status_code == 200
    assert created["name"] == "Salud"
    assert created in listed.json()


@given(
    "F1 tiene tarea activa sobre V25 y Agua existe en el catálogo",
    target_fixture="water_tag",
)
def assign_work_and_create_tag(browser, task_context):
    accounts, _, assignment = task_context
    grant(browser, assignment, accounts["F1"])
    created = browser.post("/api/tags", headers=MUTATION, json={"name": "Agua"})
    assert created.status_code == 201
    return created.json()


@when(
    "F1 abre la copia, aplica Agua y guarda con la revisión esperada",
    target_fixture="tagged_work",
)
def tag_work(browser, task_context, water_tag):
    _, _, assignment = task_context
    assert login(browser, "F1").status_code == 200
    path = work_path(assignment)
    opened = browser.get(path)
    assert opened.status_code == 200
    assert opened.json()["number"] == 3
    assert not opened.json()["content"].get("tags")
    saved = save(browser, path, opened.json()["number"], tag_ids=[water_tag["id"]])
    assert saved.status_code == 200
    assert browser.get(path).json() == saved.json()
    return saved.json()


@then("la nueva revisión de trabajo de F1 contiene Agua")
def water_saved(tagged_work, task_context, water_tag):
    assert tagged_work["number"] == 4
    assert tagged_work["author_id"] == task_context[0]["F1"]
    assert tagged_work["content"]["tags"] == [water_tag]


@then("el certificado vigente y su historial permanecen intactos")
def certificate_preserved(identity_db, certified_work, previous_certificate):
    assert certified_history(identity_db, certified_work) == previous_certificate
