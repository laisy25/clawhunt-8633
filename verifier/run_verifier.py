#!/usr/bin/env python3
"""Run the reference acceptance suite and compute the 32-item rubric score."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
MAP_PATH = ROOT / "verifier" / "rubric_map.json"


def tree_digest(directory: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    files = sorted(item for item in directory.rglob("*") if item.is_file())
    for item in files:
        relative = item.relative_to(directory).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(item.read_bytes()).hexdigest().encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest(), len(files)


def read_junit(path: Path) -> dict[str, str]:
    """Return test name -> pass/fail/error/skipped."""
    results: dict[str, str] = {}
    if not path.is_file():
        return results
    tree = ET.parse(path)
    for case in tree.iter("testcase"):
        name = case.attrib.get("name", "")
        if not name:
            continue
        outcome = "passed"
        for child in case:
            tag = child.tag.split("}")[-1]
            if tag == "failure":
                outcome = "failed"
            elif tag == "error":
                outcome = "error"
            elif tag == "skipped":
                outcome = "skipped"
        results[name] = outcome
    return results


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    junit = EVIDENCE / "junit.xml"
    tests_txt = EVIDENCE / "tests.txt"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "tests/test_site.py",
        "--junitxml",
        str(junit),
        "-ra",
    ]
    run = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = (run.stdout or "") + (run.stderr or "")
    display_command = ["python", "-m", "pytest", "-q", "tests/test_site.py", "--junitxml", "evidence/junit.xml", "-ra"]
    tests_txt.write_text(
        "$ " + " ".join(display_command) + "\n\n" + output + "\n", encoding="utf-8", newline="\n"
    )

    mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    results = read_junit(junit)

    criteria = []
    passed_weight = 0
    for item in mapping["criteria"]:
        missing = [name for name in item["tests"] if name not in results]
        failed = [
            name
            for name in item["tests"]
            if name in results and results[name] != "passed"
        ]
        passed = not missing and not failed
        if passed:
            passed_weight += int(item["weight"])
        criteria.append(
            {
                "id": item["id"],
                "category": item["category"],
                "weight": int(item["weight"]),
                "passed": passed,
                "tests": item["tests"],
                "missingTests": missing,
                "failedTests": failed,
            }
        )

    gates = []
    for gate in mapping["gates"]:
        if gate.get("computed") == "all F and Q criteria pass":
            passed = all(
                item["passed"] for item in criteria if item["category"] in ("functional", "quantitative")
            )
            missing: list[str] = []
            failed: list[str] = []
        else:
            missing = [name for name in gate["tests"] if name not in results]
            failed = [
                name for name in gate["tests"] if name in results and results[name] != "passed"
            ]
            passed = not missing and not failed
        gates.append(
            {
                "id": gate["id"],
                "passed": passed,
                "tests": gate.get("tests", []),
                "missingTests": missing,
                "failedTests": failed,
            }
        )

    all_criteria_passed = all(item["passed"] for item in criteria)
    all_gates_passed = all(gate["passed"] for gate in gates)
    status = "resolved" if all_criteria_passed and all_gates_passed else "unresolved"
    solution_dir = Path(os.environ.get("QIWAN_SITE_DIR", str(ROOT / "solution"))).resolve()
    solution_digest, solution_files = tree_digest(solution_dir)
    materials_digest, material_files = tree_digest(ROOT / "materials")

    test_counts = {
        "total": len(results),
        "passed": sum(1 for outcome in results.values() if outcome == "passed"),
        "failed": sum(1 for outcome in results.values() if outcome == "failed"),
        "error": sum(1 for outcome in results.values() if outcome == "error"),
        "skipped": sum(1 for outcome in results.values() if outcome == "skipped"),
    }
    mapped_names = {name for item in mapping["criteria"] for name in item["tests"]}
    mapped_names.update(
        name for gate in mapping["gates"] for name in gate.get("tests", [])
    )

    payload = {
        "rubricVersion": mapping.get("version"),
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "score": passed_weight,
        "totalWeight": int(mapping["totalWeight"]),
        "criteriaPassed": sum(1 for item in criteria if item["passed"]),
        "criteriaTotal": len(criteria),
        "gatesPassed": sum(1 for gate in gates if gate["passed"]),
        "gatesTotal": len(gates),
        "criteria": criteria,
        "gates": gates,
        "testSummary": test_counts,
        "unmappedTests": sorted(name for name in results if name not in mapped_names),
        "pytestExitCode": run.returncode,
        "testedVersion": {
            "solutionDigest": solution_digest,
            "solutionFiles": solution_files,
            "materialsDigest": materials_digest,
            "materialsFiles": material_files,
            "siteDir": "solution/" if solution_dir == (ROOT / "solution").resolve() else str(solution_dir),
            "python": sys.version.split()[0],
            "pytest": metadata.version("pytest"),
            "playwright": metadata.version("playwright"),
        },
    }

    json_path = EVIDENCE / "verifier.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "栖湾找房 · rubric verifier",
        f"status: {status}",
        f"score: {passed_weight}/{mapping['totalWeight']}",
        f"criteria: {payload['criteriaPassed']}/{payload['criteriaTotal']}",
        f"gates: {payload['gatesPassed']}/{payload['gatesTotal']}",
        f"pytest exit: {run.returncode} | tests: {test_counts}",
        f"solution digest: {solution_digest} ({solution_files} files)",
        f"materials digest: {materials_digest} ({material_files} files)",
        "",
        "criteria:",
    ]
    for item in criteria:
        mark = "PASS" if item["passed"] else "FAIL"
        detail = ""
        if item["failedTests"]:
            detail = " failed=" + ",".join(item["failedTests"])
        if item["missingTests"]:
            detail += " missing=" + ",".join(item["missingTests"])
        lines.append(f"  {item['id']} [{item['category']}] weight={item['weight']} {mark}{detail}")
    lines.append("")
    lines.append("gates:")
    for gate in gates:
        mark = "PASS" if gate["passed"] else "FAIL"
        detail = ""
        if gate["failedTests"]:
            detail = " failed=" + ",".join(gate["failedTests"])
        if gate["missingTests"]:
            detail += " missing=" + ",".join(gate["missingTests"])
        lines.append(f"  {gate['id']} {mark}{detail}")
    lines.append("")
    lines.append("tests passed/failed: " + json.dumps(test_counts, ensure_ascii=False))
    (EVIDENCE / "verifier.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0 if status == "resolved" else 1


if __name__ == "__main__":
    raise SystemExit(main())
