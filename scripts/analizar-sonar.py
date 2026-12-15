"""Ejecuta el scanner del foro, espera Compute Engine y conserva la evidencia."""

import argparse
import json
import os
import re
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
HOST = "http://127.0.0.1:9000"
PROJECT = "PSMR-FORO"
SOURCES = "backend/app,backend/migrations,frontend/src"
METRICS = (
    "bugs,vulnerabilities,code_smells,coverage,duplicated_lines_density,"
    "sqale_rating,security_rating,reliability_rating,alert_status,security_hotspots,"
    "sqale_index,ncloc,complexity,cognitive_complexity,lines_to_cover,uncovered_lines,"
    "line_coverage,branch_coverage,conditions_to_cover,uncovered_conditions,"
    "new_coverage,new_duplicated_lines_density,new_bugs,new_vulnerabilities,new_code_smells"
)
OPENER = build_opener(ProxyHandler({}))


def get(endpoint, **params):
    query = f"?{urlencode(params)}" if params else ""
    request = Request(
        f"{HOST}/api/{endpoint}{query}",
        headers={
            "Authorization": f"Bearer {os.environ['SONAR_TOKEN']}",
        },
    )
    with OPENER.open(request, timeout=30) as response:
        return json.load(response)


def save(output, name, data):
    (output / f"{name}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def wait_for_task(task_id):
    for _ in range(120):
        result = get("ce/task", id=task_id)
        status = result["task"]["status"]
        if status not in {"PENDING", "IN_PROGRESS"}:
            return result
        time.sleep(2)
    raise TimeoutError(f"Compute Engine excedió el tiempo de espera para {task_id}")


def export_pages(output, name, endpoint, values_key, **params):
    page_number = 1
    while True:
        page = get(endpoint, ps=100, p=page_number, **params)
        filename = name if page_number == 1 else f"{name}-{page_number}"
        save(output, filename, page)
        if 100 * page_number >= page["paging"]["total"]:
            return
        if not page[values_key]:
            raise RuntimeError(f"Página vacía en {endpoint}: {page_number}")
        page_number += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=lambda value: Path(value).resolve())
    parser.add_argument("--env-file", default=".env.foro")
    parser.add_argument("--compose-project", default="minrepo-foro")
    parser.add_argument(
        "--issues", nargs="*", default=[], help="IDs a verificar en el segundo análisis"
    )
    args = parser.parse_args()
    if not os.environ.get("SONAR_TOKEN"):
        parser.error(
            "Defina SONAR_TOKEN en el proceso con permisos de consulta y análisis"
        )
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    if (output / "scanner.log").exists():
        parser.error("Use un directorio sin un análisis previo")

    status = get("system/status")
    if status["status"] != "UP":
        raise RuntimeError(f"SonarQube no está UP: {status['status']}")
    save(output, "servidor", status)
    mode = get("settings/values", keys="sonar.multi-quality-mode.enabled")
    if mode["settings"][0]["value"] != "false":
        raise RuntimeError("Seleccione Standard Experience antes de ejecutar el foro")
    save(output, "modo", mode)
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    changed = subprocess.check_output(
        [
            "git",
            "status",
            "--porcelain",
            "--",
            "backend",
            "frontend",
            "sonar-project.properties",
        ],
        cwd=ROOT,
        text=True,
    )
    if changed.strip():
        raise RuntimeError(
            "Confirme los cambios de código y pruebas antes del análisis"
        )

    for source, target in (
        ("backend/coverage.xml", "cobertura-python.xml"),
        ("frontend/coverage/lcov.info", "cobertura-frontend.info"),
    ):
        shutil.copyfile(ROOT / source, output / target)
    started_at = datetime.now(UTC).isoformat()
    command = [
        "docker",
        "compose",
        "--env-file",
        args.env_file,
        "-p",
        args.compose_project,
        "--profile",
        "quality",
        "run",
        "--rm",
        "-T",
        "--no-deps",
        "--volume",
        f"{output}:/foro",
        "scanner",
        "-Dsonar.working.directory=/tmp/psmr-scan",
        "-Dsonar.scanner.metadataFilePath=/foro/report-task.txt",
        "-Dsonar.qualitygate.wait=false",
        f"-Dsonar.projectKey={PROJECT}",
        "-Dsonar.projectName=MinRepo - Foro 07",
        f"-Dsonar.sources={SOURCES}",
        f"-Dsonar.scm.revision={revision}",
    ]
    with (output / "scanner.log").open("w", encoding="utf-8") as stream:
        scanner = subprocess.run(
            command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=False
        )
    print(
        f"Salida scanner: {scanner.returncode}. Consulte {output / 'scanner.log'}",
        flush=True,
    )
    scanner.check_returncode()
    metadata = dict(
        line.split("=", 1)
        for line in (output / "report-task.txt")
        .read_text(encoding="utf-8")
        .splitlines()
        if "=" in line
    )
    task = wait_for_task(metadata["ceTaskId"])
    save(output, "tarea", task)
    if task["task"]["status"] != "SUCCESS":
        raise RuntimeError(
            "El procesamiento no finalizó con SUCCESS. Consulte tarea.json"
        )
    analysis_id = task["task"]["analysisId"]
    print(f"Compute Engine SUCCESS. Análisis {analysis_id}", flush=True)

    scan_log = (output / "scanner.log").read_text(encoding="utf-8", errors="replace")
    version = re.search(r"SonarScanner CLI ([\d.]+)", scan_log)
    save(
        output,
        "ejecucion",
        {
            "revision": revision,
            "analysisId": analysis_id,
            "ceTaskId": metadata["ceTaskId"],
            "startedAtUtc": started_at,
            "serverVersion": status["version"],
            "scannerVersion": version.group(1) if version else None,
            "scannerExitCode": scanner.returncode,
            "sources": SOURCES.split(","),
            "command": command,
        },
    )
    save(output, "analisis", get("project_analyses/search", project=PROJECT, ps=10))
    save(
        output,
        "metricas",
        get("measures/component", component=PROJECT, metricKeys=METRICS),
    )
    save(
        output,
        "quality_gate",
        get("qualitygates/project_status", analysisId=analysis_id),
    )
    gate = get("qualitygates/get_by_project", project=PROJECT)
    save(
        output,
        "config_gate",
        get("qualitygates/show", name=gate["qualityGate"]["name"]),
    )
    save(output, "perfiles", get("qualityprofiles/search", project=PROJECT))
    save(output, "periodo_codigo_nuevo", get("new_code_periods/show", project=PROJECT))
    save(
        output,
        "periodo_rama_main",
        get("new_code_periods/show", project=PROJECT, branch="main"),
    )
    export_pages(
        output,
        "archivos",
        "components/tree",
        "components",
        component=PROJECT,
        qualifiers="FIL,UTS",
    )
    export_pages(
        output,
        "issues",
        "issues/search",
        "issues",
        components=PROJECT,
        resolved="false",
    )
    export_pages(output, "hotspots", "hotspots/search", "hotspots", project=PROJECT)
    if args.issues:
        save(
            output,
            "verificacion_issues",
            get("issues/search", issues=",".join(args.issues)),
        )


if __name__ == "__main__":
    main()
