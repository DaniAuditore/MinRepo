"""Genera o verifica los hashes de las evidencias y los informes del foro."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs" / "sonarqube"
EVIDENCE = ROOT / "evidencias"
MANIFEST = EVIDENCE / "manifiesto.json"
REPORTS = (
    ROOT / "Informe_SonarQube_MinRepo.docx",
    ROOT / "Informe_SonarQube_MinRepo.pdf",
)


def provenance(path):
    if path in REPORTS:
        return "Informe desde informe.md con Pandoc, python-docx y LibreOffice"
    if path.suffix == ".png" or path.name == "capturas.json":
        return "Interfaz local de SonarQube capturada con Chromium"
    if path.name.startswith(("bdd.", "integracion.", "unitarias.")):
        return "Pytest y reporte JUnit"
    if path.name.startswith("frontend.") or path.name in {
        "cobertura-frontend.info",
        "eslint.log",
        "build.log",
    }:
        return "Vitest, V8, ESLint o Vite"
    if path.name.startswith("ruff-"):
        return "Ruff"
    if path.name.endswith("cobertura-python.xml"):
        return "Coverage.py"
    if path.name in {"scanner.log", "report-task.txt", "ejecucion.json"}:
        return "SonarScanner CLI y script de ejecución"
    if path.suffix == ".json":
        return "Web API local de SonarQube"
    if path.suffix == ".diff":
        return "Git show del commit de corrección"
    if path.suffix == ".log":
        return "Ejecución dirigida de pruebas y verificaciones"
    return "Registro de la actividad"


def evidence_files():
    items = [
        path
        for path in EVIDENCE.rglob("*")
        if path.is_file() and path != MANIFEST and not path.name.startswith(".")
    ]
    return sorted([*items, *REPORTS])


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    files = evidence_files()
    if args.verify:
        actual = {path.relative_to(ROOT).as_posix(): sha256(path) for path in files}
        expected = {
            entry["ruta"]: entry["sha256"]
            for entry in json.loads(MANIFEST.read_text(encoding="utf-8"))["archivos"]
        }
        if actual != expected:
            different = sorted(
                key
                for key in actual.keys() | expected.keys()
                if actual.get(key) != expected.get(key)
            )
            raise RuntimeError(
                f"Archivos ausentes, adicionales o modificados: {different}"
            )
        print(f"SHA-256 verificado: {len(files)} archivos")
        return

    data = {
        "generadoUtc": datetime.now(UTC).isoformat(),
        "archivos": [
            {
                "ruta": path.relative_to(ROOT).as_posix(),
                "fechaArchivoUtc": datetime.fromtimestamp(
                    path.stat().st_mtime, UTC
                ).isoformat(),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
                "procedencia": provenance(path),
            }
            for path in files
        ],
    }
    MANIFEST.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
