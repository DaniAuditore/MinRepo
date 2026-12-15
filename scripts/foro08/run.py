"""Execute a committed backend snapshot on a private, ephemeral PostgreSQL."""

import argparse
import io
import json
import os
import secrets
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FORUM = "tests/integration/foro08"
FLOWS = f"{FORUM}/test_flows.py"
STAGES = f"{FORUM}/test_stages.py"
BASE = "2715adf45fce685a5d544243df7f386e24d76a55"
LEGACY = ["tests/unit", "tests/integration", "tests/bdd", f"--ignore={FORUM}"]
SUITES = {
    "baseline": LEGACY,
    "bottom-up": [STAGES, "-k", "bottom_up"],
    "top-down": [STAGES, "-k", "top_down or bottom_up"],
    "integration": [FLOWS],
    "reverse": [FLOWS],
    "regression": LEGACY,
    "all": ["tests"],
}


def output(*cmd, **kwargs):
    return subprocess.check_output(
        cmd, cwd=ROOT, text=True, encoding="utf-8", **kwargs
    ).strip()


def utc():
    return datetime.now(UTC).isoformat(timespec="seconds")


def build(sha, folder):
    # A git archive avoids sending local environments, credentials or caches to Docker.
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", f"{sha}:backend"], cwd=ROOT
    )
    with ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(folder)
    return output("docker", "build", "-q", "-f", str(HERE / "Dockerfile"), str(folder))


def execute(suite, directory, *, overlay=(), mutation=None):
    sha = BASE if suite == "baseline" else output("git", "rev-parse", "HEAD")
    project = "foro08-" + secrets.token_hex(8)
    password = secrets.token_hex(24)
    env = dict(
        os.environ,
        PSMR_TEST_PASSWORD=password,
        PSMR_DB_PASSWORD="unused",
        SONAR_DB_PASSWORD="unused",
        TEST_DATABASE_URL=f"postgresql+psycopg://psmr_test:{password}@127.0.0.1:55432/psmr_test",
    )
    directory.mkdir(parents=True, exist_ok=False)
    report = {
        "suite": suite,
        "commit": sha,
        "start": utc(),
        "project": project,
        "mutation": mutation,
    }
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        image = build(sha, temp / "backend")
        empty = temp / "empty.env"
        empty.touch()
        compose = [
            "docker",
            "compose",
            "--env-file",
            str(empty),
            "-p",
            project,
            "-f",
            "compose.yaml",
            "-f",
            str(HERE / "compose.yaml"),
            "--profile",
            "test",
        ]
        report.update(
            image=image,
            docker=output("docker", "version", "--format", "{{.Server.Version}}"),
            compose=output("docker", "compose", "version", "--short"),
            runner=output("git", "rev-parse", "HEAD"),
            runner_python=sys.version.split()[0],
        )
        # No user URL, exposed ports or persistent database volumes.
        try:
            subprocess.run(
                [*compose, "up", "-d", "--wait", "test-db"],
                cwd=ROOT,
                env=env,
                check=True,
            )
            db = output(*compose, "ps", "-q", "test-db", env=env)
            mode = output("docker", "inspect", "-f", "{{.HostConfig.NetworkMode}}", db)
            if mode != "none" or output("docker", "port", db):
                raise RuntimeError("Expected a private database without port bindings")
            report.update(
                network=mode,
                postgres=output("docker", "exec", db, "postgres", "--version"),
                database_image=output(
                    "docker", "inspect", "-f", "{{.Config.Image}}", db
                ),
            )
            run = [
                "docker",
                "run",
                "--rm",
                "--network",
                f"container:{db}",
                "-e",
                "TEST_DATABASE_URL",
                "-v",
                f"{directory}:/out",
                *overlay,
                image,
            ]
            report["packages"] = output(
                *run,
                "python",
                "-c",
                "from importlib.metadata import version; import sys; print(sys.version.split()[0], "
                "{k:version(k) for k in 'pytest fastapi sqlalchemy alembic psycopg httpx2'.split()})",
                env=env,
            )
            report["uv"] = output(*run, "uv", "--version", env=env)
            report["head"] = output(*run, "alembic", "heads", env=env)
            selection = SUITES[suite]
            if suite == "reverse":
                collected = output(
                    *run, "pytest", "--collect-only", "-q", FLOWS, env=env
                )
                selection = [
                    s
                    for s in reversed(collected.splitlines())
                    if s.startswith(FLOWS + "::")
                ]
                if len(selection) != 8:
                    raise RuntimeError("Expected eight node IDs")
            if mutation:
                selection = [FLOWS, "-k", mutation["test"]]
            cmd = [
                "pytest",
                "-v",
                "-ra",
                "--color=no",
                "--tb=short",
                *selection,
                "--junitxml=/out/junit.xml",
            ]
            report["command"] = cmd
            with (directory / "pytest.log").open("wb") as log:
                rc = subprocess.run(
                    [*run, *cmd],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    env=env,
                    check=False,
                ).returncode
            report.update(exit_code=rc, end=utc())
        finally:
            cleanup = subprocess.run(
                [*compose, "down", "test-db"], cwd=ROOT, env=env, check=False
            )
            report["cleanup"] = cleanup.returncode
            result = directory / "run.json"
            result.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    junit = directory / "junit.xml"
    if junit.exists():
        node = ET.parse(junit).find("testsuite")
        counts = {
            k: int(node.get(k)) for k in ("tests", "errors", "failures", "skipped")
        }
        counts["passed"] = counts["tests"] - sum(
            counts[k] for k in ("errors", "failures", "skipped")
        )
        report.update(counts=counts, seconds=float(node.get("time")))
        result.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(sha, counts, report["seconds"], directory, flush=True)
    if rc:
        return rc
    if not junit.exists() or cleanup.returncode or counts["passed"] != counts["tests"]:
        return 1
    if suite in ("integration", "reverse", "all") and not mutation:
        from verify import check_cases

        check_cases(junit)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=SUITES, nargs="?", default="integration")
    args = parser.parse_args()
    folder = ROOT / "reports" / "foro08" / (args.suite + "-" + secrets.token_hex(4))
    try:
        sys.exit(execute(args.suite, folder))
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
