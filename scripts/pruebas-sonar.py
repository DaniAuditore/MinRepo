"""Ejecuta las suites del foro y conserva logs, JUnit y cobertura unitaria."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(command, output, name, cwd=ROOT):
    print(name, flush=True)
    with (output / f"{name}.log").open("w", encoding="utf-8") as log:
        process = subprocess.run(
            command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, check=False
        )
    if process.returncode:
        print(f"Salida {process.returncode}. Consulte {output / (name + '.log')}")
    return process.returncode


def normalize_lcov_paths():
    report = ROOT / "frontend" / "coverage" / "lcov.info"
    original = report.read_text(encoding="utf-8")
    portable = "".join(
        line.replace(chr(92), "/") if line.startswith("SF:") else line
        for line in original.splitlines(keepends=True)
    )
    if original != portable:
        report.write_text(portable, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=lambda value: Path(value).resolve())
    parser.add_argument("--npm-cli", type=Path, help="Ruta opcional a npm-cli.js")
    args = parser.parse_args()
    if not os.environ.get("TEST_DATABASE_URL"):
        parser.error("TEST_DATABASE_URL debe apuntar a PostgreSQL de pruebas aislado")
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    npm = (
        ["node", str(args.npm_cli.resolve())]
        if args.npm_cli
        else ["npm.cmd" if os.name == "nt" else "npm"]
    )
    pytest = [sys.executable, "-m", "pytest", "--color=no", "-rs"]
    ruff = [sys.executable, "-m", "ruff"]
    commands = [
        (
            pytest + ["tests/integration", f"--junitxml={output / 'integracion.xml'}"],
            "integracion",
            ROOT / "backend",
        ),
        (
            pytest + ["tests/bdd", f"--junitxml={output / 'bdd.xml'}"],
            "bdd",
            ROOT / "backend",
        ),
        (
            pytest
            + [
                "backend/tests/unit",
                "--cov=backend/app",
                "--cov-config=backend/pyproject.toml",
                "--cov-branch",
                "--cov-report=term-missing",
                "--cov-report=xml:backend/coverage.xml",
                f"--junitxml={output / 'unitarias.xml'}",
            ],
            "unitarias",
            ROOT,
        ),
        (ruff + ["check", "."], "ruff-check", ROOT / "backend"),
        (ruff + ["format", "--check", "."], "ruff-format", ROOT / "backend"),
        (
            npm
            + [
                "run",
                "coverage",
                "--",
                "--reporter=default",
                "--reporter=junit",
                f"--outputFile.junit={output / 'frontend.xml'}",
            ],
            "frontend",
            ROOT / "frontend",
        ),
        (npm + ["run", "lint"], "eslint", ROOT / "frontend"),
        (npm + ["run", "build"], "build", ROOT / "frontend"),
    ]
    results = [run(command, output, name, cwd) for command, name, cwd in commands]
    if results[5] == 0:
        normalize_lcov_paths()
    return int(any(results))


if __name__ == "__main__":
    sys.exit(main())
