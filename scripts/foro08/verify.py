"""Check the mandatory pytest cases or validate the published evidence."""

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[2] / "evidence" / "foro08"
CASES = {
    "test_it01_login",
    "test_it02_rollback",
    "test_it03_approve",
    "test_it04_conflicting_approval",
    "test_it05_edit",
    "test_it06_stale_edit",
    "test_it07_period",
    "test_it08_duplicate_period",
}


def check_cases(junit):
    tests = [
        node
        for node in ET.parse(junit).iter("testcase")
        if node.get("classname", "").endswith("foro08.test_flows")
    ]
    if len(tests) != len(CASES) or {t.get("name") for t in tests} != CASES:
        raise ValueError("Expected exactly IT-01 through IT-08")
    for test in tests:
        if any(test.find(k) is not None for k in ("failure", "error", "skipped")):
            raise ValueError(f"Mandatory test did not pass: {test.get('name')}")
    print("IT-01..08 OK", junit)


def checksums(root):
    return "".join(
        hashlib.sha256(file.read_bytes()).hexdigest()
        + "  "
        + file.relative_to(root).as_posix()
        + "\n"
        for file in sorted(root.rglob("*"), key=lambda p: p.as_posix())
        if file.is_file() and file != root / "SHA256SUMS.txt"
    )


def verify(root):
    if (root / "SHA256SUMS.txt").read_text(encoding="utf-8") != checksums(root):
        raise ValueError("Evidence files or hashes differ")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    runs = {p.parent.relative_to(root).as_posix() for p in root.rglob("run.json")}
    if runs != set(manifest["runs"]):
        raise ValueError("Unexpected or missing run")
    names = {}
    for label in sorted(runs):
        folder = root / label
        meta = json.loads((folder / "run.json").read_text(encoding="utf-8"))
        xml = folder / "junit.xml"
        suite = ET.parse(xml).find("testsuite")
        names[label] = [
            (t.get("classname"), t.get("name")) for t in suite.iter("testcase")
        ]
        if not (folder / "pytest.log").stat().st_size or meta["cleanup"]:
            raise ValueError(f"Missing log or cleanup failure: {label}")
        for key in ("tests", "failures", "errors", "skipped"):
            if int(suite.get(key)) != meta["counts"][key]:
                raise ValueError(f"Inconsistent JUnit: {label}")
        mutant = label.startswith("adversarial/")
        expected = int(mutant)
        if (
            meta["exit_code"] != expected
            or meta["counts"]["failures"] != expected
            or meta["counts"]["errors"]
            or meta["counts"]["skipped"]
            or len(names[label]) != meta["counts"]["tests"]
            or meta["counts"]["passed"] != len(names[label]) - expected
            or meta["commit"] != manifest["runs"][label]
        ):
            raise ValueError(f"Unexpected result: {label}")
        if mutant:
            target = meta["mutation"]["test"]
            failure = suite.find("testcase/failure")
            if (
                len(names[label]) != 1
                or names[label][0][1] != target
                or failure is None
                or "assert" not in failure.get("message", "")
            ):
                raise ValueError(f"Invalid mutation: {label}")
    for label in ("integration", "reverse"):
        check_cases(root / label / "junit.xml")
    if names["integration"] != names["reverse"][::-1]:
        raise ValueError("Order check failed")
    if sorted(names["regression"]) != sorted(names["baseline"]):
        raise ValueError("Baseline and regression differ")
    print("SHA-256, JUnit, execution order and regression OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", type=Path)
    args = parser.parse_args()
    if args.junit:
        check_cases(args.junit)
    else:
        verify(EVIDENCE)
