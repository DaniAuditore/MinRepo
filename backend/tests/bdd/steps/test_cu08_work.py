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


@when(
    "F1 guarda y vuelve a consultar su revisión de trabajo",
    target_fixture="saved_revision",
)
def save_and_open(browser, opened):
    assert login(browser, "F1").status_code == 200
    previous = browser.get(opened).json()
    saved = save(
        browser, opened, previous["number"], summary="Resumen corregido de ensayo"
    )
    assert saved.status_code == 200
    assert browser.get(opened).json() == saved.json()
    return previous, saved.json()


@then("V25 sigue Editable y conserva la revisión original y el cambio de F1")
def new_revision_is_attributed(identity_db, task_context, saved_revision):
    accounts, _, assignment = task_context
    previous, saved = saved_revision
    assert saved["number"] == 2
    assert saved["author_id"] == accounts["F1"]
    assert saved["content"]["summary"] == "Resumen corregido de ensayo"
    with identity_db.connect() as db:
        assert db.execute(
            text("""SELECT v.work_state, r.content FROM resolution_version v
                JOIN version_revision r ON r.version_id = v.id
                WHERE v.id = :version AND r.number = 1"""),
            {"version": assignment["version_id"]},
        ).one() == ("Editable", previous["content"])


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
    "que F1 puede leer RB pero no tiene tarea sobre V25", target_fixture="unassigned"
)
def access_without_assignment(identity_db, browser, task_context):
    _, resolution, assignment = task_context
    assert login(browser, "F1").status_code == 200
    assert browser.get(f"/api/resolutions/{resolution['id']}").status_code == 200
    return work_path(assignment), revision_rows(identity_db, assignment["version_id"])


@when("F1 intenta guardar sobre la revisión original", target_fixture="denied")
def save_without_assignment(browser, unassigned):
    path, _ = unassigned
    return save(browser, path, 1, summary="Cambio sin tarea")


@then("se deniega el guardado y la revisión original queda intacta")
def original_work_is_unchanged(identity_db, task_context, denied, unassigned):
    assert denied.status_code == 403
    assert revision_rows(identity_db, task_context[2]["version_id"]) == unassigned[1]


def revision_rows(engine, version):
    with engine.connect() as db:
        return db.execute(
            text(
                "SELECT * FROM version_revision WHERE version_id = :version ORDER BY number"
            ),
            {"version": version},
        ).all()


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
    "que F1 tiene tarea activa sobre V25 y Agua existe en el catálogo",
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


@when("F1 intenta crear Salud", target_fixture="denied_tag")
def staff_creates_tag(browser):
    assert login(browser, "F1").status_code == 200
    return browser.post("/api/tags", headers=MUTATION, json={"name": "Salud"})


@then("se deniega el alta y solo Agua permanece en el catálogo")
def catalog_unchanged(browser, denied_tag, water_tag):
    assert denied_tag.status_code == 403
    assert browser.get("/api/tags").json() == [water_tag]
