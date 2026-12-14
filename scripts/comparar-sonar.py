"""Compara dos análisis exportados y verifica su comparabilidad."""

import argparse
import json
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

METRICS = {
    "bugs": "Bugs",
    "vulnerabilities": "Vulnerabilities",
    "code_smells": "Code Smells",
    "coverage": "Coverage",
    "duplicated_lines_density": "Duplications",
    "sqale_rating": "Maintainability Rating",
    "security_rating": "Security Rating",
    "reliability_rating": "Reliability Rating",
    "alert_status": "Quality Gate",
    "security_hotspots": "Security Hotspots",
    "sqale_index": "Deuda técnica (min)",
    "ncloc": "Líneas de código (NCLOC)",
    "complexity": "Complejidad ciclomática",
    "cognitive_complexity": "Complejidad cognitiva",
    "lines_to_cover": "Líneas por cubrir",
    "uncovered_lines": "Líneas sin cubrir",
    "conditions_to_cover": "Condiciones por cubrir",
    "uncovered_conditions": "Condiciones sin cubrir",
    "line_coverage": "Cobertura de líneas",
    "branch_coverage": "Cobertura de condiciones",
}


def read(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def records(folder, name, key):
    files = [folder / f"{name}.json", *sorted(folder.glob(f"{name}-*.json"))]
    return [value for path in files for value in read(folder, path.stem)[key]]


def profile_keys(folder):
    return sorted(
        (
            item["language"],
            item["key"],
            item["activeRuleCount"],
            item.get("rulesUpdatedAt"),
        )
        for item in read(folder, "perfiles")["profiles"]
    )


def file_keys(folder):
    return {
        (item["key"], item["qualifier"], item.get("language"))
        for item in records(folder, "archivos", "components")
    }


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify(initial, final):
    before, after = (read(folder, "ejecucion") for folder in (initial, final))
    require(
        before["analysisId"] != after["analysisId"], "Los análisis tienen el mismo ID"
    )
    require(
        before["revision"] != after["revision"], "Los análisis tienen la misma revisión"
    )
    for field in ("scannerVersion", "serverVersion", "sources"):
        require(
            before[field] and before[field] == after[field], f"Diferencia en {field}"
        )
    for record in ("servidor", "modo", "config_gate", "periodo_codigo_nuevo"):
        require(read(initial, record) == read(final, record), f"Diferencia en {record}")
    require(profile_keys(initial) == profile_keys(final), "Los perfiles difieren")
    require(file_keys(initial) == file_keys(final), "El inventario de archivos difiere")
    require(
        read(initial, "metricas")["component"]["key"]
        == read(final, "metricas")["component"]["key"],
        "Los análisis pertenecen a proyectos distintos",
    )
    for folder, execution in ((initial, before), (final, after)):
        task = read(folder, "tarea")["task"]
        require(
            task["status"] == "SUCCESS"
            and task["analysisId"] == execution["analysisId"],
            "Tarea sin éxito verificable",
        )
        require(task["id"] == execution["ceTaskId"], "CE task ajena al análisis")
        analyses = read(folder, "analisis")["analyses"]
        require(
            any(
                a["key"] == execution["analysisId"]
                and a["revision"] == execution["revision"]
                for a in analyses
            ),
            "La API no vincula el análisis a la revisión registrada",
        )
        require(execution["scannerExitCode"] == 0, "Scanner fallido")
        log = (folder / "scanner.log").read_text(encoding="utf-8", errors="replace")
        require(
            "Cobertura Sensor for Python coverage" in log and "lcov.info" in log,
            "Faltan rastros de importación",
        )
        require("Could not resolve" not in log, "El scanner detectó rutas sin resolver")
    return before, after


def table(initial, final):
    before, after = (
        {
            metric["metric"]: metric.get("value")
            for metric in read(folder, "metricas")["component"]["measures"]
        }
        for folder in (initial, final)
    )
    print("| Métrica | Inicial | Posterior | Variación |")
    print("|---|---:|---:|---:|")
    for key, label in METRICS.items():
        a, b = before.get(key), after.get(key)
        if key.endswith("_rating"):
            a, b = (
                chr(64 + int(Decimal(v))) if v is not None else None for v in (a, b)
            )
        if a is None or b is None:
            print(f"| {label} | {a or 'Ausente'} | {b or 'Ausente'} | N/D |")
            continue
        if key.endswith("_rating") or key == "alert_status":
            delta = "Sin cambio" if a == b else f"{a} → {b}"
        else:
            diff = Decimal(b) - Decimal(a)
            delta = f"{diff:+f}" if diff else "0"
        if key.endswith("coverage") or key == "duplicated_lines_density":
            a, b, delta = f"{a} %", f"{b} %", f"{delta} pp"
        print(f"| {label} | {a} | {b} | {delta} |")


def junit(root, stem):
    report = ElementTree.parse(root / f"{stem}.xml").getroot()
    suites = [report] if report.tag == "testsuite" else report.findall("testsuite")
    values = [
        sum(int(suite.get(field, "0")) for suite in suites)
        for field in ("tests", "failures", "errors", "skipped")
    ]
    tests, failures, errors, skipped = values
    return f"{tests - failures - errors - skipped} aprobadas / {tests} ({failures + errors} fallidas, {skipped} omitidas)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("initial", type=Path)
    parser.add_argument("final", type=Path)
    parser.add_argument(
        "--issues", nargs="*", default=[], help="IDs exactos de issues corregidos"
    )
    args = parser.parse_args()
    before, after = verify(args.initial, args.final)
    print(f"Inicial: {before['revision']} · {before['analysisId']}")
    print(f"Posterior: {after['revision']} · {after['analysisId']}\n")
    table(args.initial, args.final)
    print("\n| Suite | Inicial | Posterior |\n|---|---|---|")
    for suite in ("unitarias", "integracion", "bdd", "frontend"):
        print(
            f"| {suite} | {junit(args.initial, suite)} | {junit(args.final, suite)} |"
        )
    initial_ids = {issue["key"] for issue in records(args.initial, "issues", "issues")}
    active_ids = {issue["key"] for issue in records(args.final, "issues", "issues")}
    print(f"\nIssues nuevos activos: {len(active_ids - initial_ids)}")
    if args.issues:
        resolutions = {
            issue["key"]: issue
            for issue in read(args.final, "verificacion_issues")["issues"]
        }
        for issue in args.issues:
            require(
                issue in initial_ids and issue not in active_ids,
                f"El issue {issue} no se cerró desde la línea base",
            )
            require(
                resolutions.get(issue, {}).get("resolution") == "FIXED",
                f"Sin resolución FIXED: {issue}",
            )
            print(f"FIXED {issue}")


if __name__ == "__main__":
    main()
