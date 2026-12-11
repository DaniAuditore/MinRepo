"""Glue for CU-08 (CP-08-01..06), including the official Annex C @CT01 scenario."""

from typing import Any
from uuid import UUID, uuid4

from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine

from tests.bdd.steps import task_steps
from tests.support.records import as_
from tests.support.tasks import task_body

scenarios("../features/cu08_editar_version.feature")

given(task_steps.RB_V25)(task_steps.resolution_rb)
then(task_steps.DENIED)(task_steps.denied)


def _v25(ctx: dict[str, Any]) -> str:
    return ctx["objects"]["V25"][1]


def _assign(
    engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], who: str
) -> None:
    response = as_(engine, accounts, "D1").post(
        "/api/tasks", json=task_body(accounts[who], "version", _v25(ctx))
    )
    assert response.status_code == 201, response.text


def _detail(engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> dict:
    response = as_(engine, accounts, "D1").get(f"/api/versions/{_v25(ctx)}")
    assert response.status_code == 200, response.text
    return response.json()


def _save(
    engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    expected: int,
    content: dict[str, Any],
    tag_ids: list[str] | None = None,
) -> None:
    ctx["response"] = as_(engine, accounts, who).put(
        f"/api/versions/{_v25(ctx)}/content",
        json={
            "operation_key": str(uuid4()),
            "expected_revision": expected,
            "content": content,
            "tag_ids": tag_ids or [],
        },
    )


@given("que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas")
def both_open(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    for who in ("F1", "F2"):
        _assign(db_engine, accounts, ctx, who)
        opened = as_(db_engine, accounts, who).get(f"/api/versions/{_v25(ctx)}")
        assert opened.status_code == 200
        assert (opened.json()["revision"], opened.json()["editable_by_me"]) == (1, True)


@given("F1 guardó un cambio")
def f1_saved(db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> None:
    _save(db_engine, accounts, ctx, "F1", 1, {"resumen": "Cambio de F1"})
    assert ctx["response"].status_code == 200
    ctx["f1_summary"] = "Cambio de F1"


@given(parsers.parse('F1 guardó el resumen "{summary}"'))
def f1_saved_summary(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], summary: str
) -> None:
    _save(db_engine, accounts, ctx, "F1", 1, {"resumen": summary})
    assert ctx["response"].status_code == 200


@when("F2 intenta guardar sobre la revisión anterior")
def f2_stale(db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> None:
    _save(db_engine, accounts, ctx, "F2", 1, {"resumen": "Cambio de F2"})


@then("PSMR informa un conflicto")
def conflict(ctx: dict[str, Any]) -> None:
    assert ctx["response"].status_code == 409


@then("el cambio de F1 no es sobrescrito")
def f1_kept(db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> None:
    detail = _detail(db_engine, accounts, ctx)
    assert detail["content"]["resumen"] == ctx["f1_summary"]
    assert detail["author_identifier"] == "F1"


@given(parsers.parse("una tarea En curso de {who} sobre V25"))
def task_on_v25(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], who: str
) -> None:
    _assign(db_engine, accounts, ctx, who)


@given("F1 tiene acceso a RB sin tarea activa sobre V25")
def no_task(db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> None:
    assert (
        as_(db_engine, accounts, "F1").get(f"/api/versions/{_v25(ctx)}").status_code
        == 200
    )


@when(parsers.parse('{who} guarda el resumen "{summary}" indicando r{number:d}'))
def save_summary(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    summary: str,
    number: int,
) -> None:
    _save(db_engine, accounts, ctx, who, number, {"resumen": summary})


@then(
    parsers.parse('V25 conserva el resumen "{summary}" con autor {who} en r{number:d}')
)
def kept_summary(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    summary: str,
    who: str,
    number: int,
) -> None:
    assert ctx["response"].status_code == 200, ctx["response"].text
    detail = _detail(db_engine, accounts, ctx)
    assert (detail["revision"], detail["author_identifier"]) == (number, who)
    assert detail["content"]["resumen"] == summary


@then("r1 queda trazable")
def r1_traceable(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    detail = _detail(db_engine, accounts, ctx)
    assert detail["history"][0]["number"] == 1
    r1 = as_(db_engine, accounts, "F1").get(f"/api/versions/{_v25(ctx)}/revisions/1")
    assert r1.status_code == 200
    assert r1.json()["content"] == {}


@then("V25 sigue Editable")
def still_editable(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    assert _detail(db_engine, accounts, ctx)["work_state"] == "Editable"


@then(parsers.parse('persiste "{summary}" en r{number:d}'))
def persists(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    summary: str,
    number: int,
) -> None:
    detail = _detail(db_engine, accounts, ctx)
    assert (detail["revision"], detail["content"]["resumen"]) == (number, summary)


@then("V25 permanece en r1 sin cambios")
def unchanged(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    detail = _detail(db_engine, accounts, ctx)
    assert (detail["revision"], detail["content"]) == (1, {})


@when(parsers.parse('{who} crea la etiqueta "{name}"'))
def create_tag(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    name: str,
) -> None:
    ctx["response"] = as_(db_engine, accounts, who).post(
        "/api/tags", json={"name": name}
    )


@given(parsers.parse('la etiqueta "{name}" existe en el catálogo'))
def existing_tag(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], name: str
) -> None:
    response = as_(db_engine, accounts, "D1").post("/api/tags", json={"name": name})
    assert response.status_code == 201, response.text
    ctx.setdefault("tags", {})[name] = response.json()["id"]


def _catalog(db_engine: Engine, accounts: dict[str, UUID]) -> list[str]:
    response = as_(db_engine, accounts, "F1").get("/api/tags")
    assert response.status_code == 200
    return [tag["name"] for tag in response.json()]


@then(parsers.parse('la etiqueta "{name}" queda disponible para selección'))
def tag_available(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], name: str
) -> None:
    assert ctx["response"].status_code == 201, ctx["response"].text
    assert name in _catalog(db_engine, accounts)


@then(parsers.parse('el catálogo no contiene "{name}"'))
def tag_absent(db_engine: Engine, accounts: dict[str, UUID], name: str) -> None:
    assert name not in _catalog(db_engine, accounts)


@when(parsers.parse('F1 aplica la etiqueta "{name}" y guarda indicando r{number:d}'))
def apply_tag(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    name: str,
    number: int,
) -> None:
    _save(
        db_engine,
        accounts,
        ctx,
        "F1",
        number,
        {"resumen": "Con etiqueta"},
        [ctx["tags"][name]],
    )


@then(parsers.parse('la revisión de trabajo r{number:d} tiene la etiqueta "{name}"'))
def revision_has_tag(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    number: int,
    name: str,
) -> None:
    assert ctx["response"].status_code == 200, ctx["response"].text
    detail = _detail(db_engine, accounts, ctx)
    assert detail["revision"] == number
    assert [tag["name"] for tag in detail["tags"]] == [name]


@then("r1 no tiene etiquetas")
def r1_untagged(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    r1 = as_(db_engine, accounts, "F1").get(f"/api/versions/{_v25(ctx)}/revisions/1")
    assert r1.json()["tags"] == []
