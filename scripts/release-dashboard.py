#!/usr/bin/env python3

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

TARGET = ROOT / "target"

REPORT_DIR = ROOT / "reports" / "release"

CONFIG = json.loads(
    (
        ROOT
        / "config"
        / "release"
        / "release.json"
    ).read_text(encoding="utf-8")
)


def junit_results(directory):

    reports = list(directory.glob("TEST-*.xml"))

    if not reports:
        raise ValueError(f"No reports: {directory}")

    total = 0
    failures = 0

    for file in reports:

        root = ET.parse(file).getroot()

        for test in root.iter("testcase"):

            total += 1

            if any(
                test.find(status) is not None
                for status in (
                    "failure",
                    "error",
                    "skipped"
                )
            ):

                failures += 1

    return total, failures


def coverage(metric):

    root = ET.parse(
        TARGET / "site" / "jacoco" / "jacoco.xml"
    ).getroot()

    counter = root.find(
        f"./counter[@type='{metric}']"
    )

    if counter is None:
        raise ValueError(f"Missing metric: {metric}")

    covered = int(counter.get("covered"))

    missed = int(counter.get("missed"))

    if covered + missed == 0:
        raise ValueError("Empty coverage metric")

    return 100 * covered / (covered + missed)


def mutation_results():

    root = ET.parse(
        TARGET / "pit-reports" / "mutations.xml"
    ).getroot()

    mutations = root.findall("mutation")

    if not mutations:
        raise ValueError("No mutation results")

    killed = sum(
        mutation.get("status") == "KILLED"
        for mutation in mutations
    )

    return 100 * killed / len(mutations)


def command_passes(command):

    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        print("\n" + "=" * 85)

        print("QUALITY GATE FAILURE DETAILS")

        print("=" * 85)

        print(f"Command: {' '.join(command)}")

        print(f"Exit code: {result.returncode}")

        if result.stdout.strip():

            print("\nStandard output:")

            print(result.stdout.strip())

        if result.stderr.strip():

            print("\nStandard error:")

            print(result.stderr.strip())

        print("=" * 85)

    return result.returncode == 0


def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    def add(name, value, passed):

        results.append({
            "name": name,
            "value": str(value),
            "passed": bool(passed)
        })

    try:

        unit, unit_errors = junit_results(
            TARGET / "surefire-reports"
        )

        integration, integration_errors = junit_results(
            TARGET / "failsafe-reports"
        )

        total = unit + integration

        add(
            "Surefire tests",
            unit,
            unit_errors == 0 and unit > 0
        )

        add(
            "Integration tests",
            integration,
            integration_errors == 0 and integration > 0
        )

        add(
            "Total application tests",
            total,
            total >= CONFIG["minimumTests"]
            and unit_errors + integration_errors == 0
        )

    except (OSError, ValueError, ET.ParseError) as error:

        add("Application tests", error, False)

    for metric, label, threshold in (

        (
            "LINE",
            "Line coverage",
            CONFIG["minimumLineCoverage"]
        ),

        (
            "BRANCH",
            "Branch coverage",
            CONFIG["minimumBranchCoverage"]
        )
    ):

        try:

            score = coverage(metric)

            add(
                label,
                f"{score:.2f}%",
                score >= threshold
            )

        except (
            OSError,
            ValueError,
            ET.ParseError
        ) as error:

            add(label, error, False)

    try:

        score = mutation_results()

        add(
            "Mutation kill rate",
            f"{score:.2f}%",
            score >= CONFIG["minimumMutationScore"]
        )

    except (
        OSError,
        ValueError,
        ET.ParseError
    ) as error:

        add("Mutation testing", error, False)

    for label, command in (

        (
            "Allure completeness",
            [
                sys.executable,
                "scripts/allure-quality-gate.py"
            ]
        ),

        (
            "Mutation quality gate",
            [
                sys.executable,
                "scripts/mutation-summary.py"
            ]
        ),

        (
            "SBOM verification",
            [
                sys.executable,
                "scripts/sbom-summary.py"
            ]
        ),

        (
            "Suppression validation",
            [
                sys.executable,
                "scripts/validate-suppressions.py"
            ]
        ),

        (
            "Release integrity",
            [
                sys.executable,
                "scripts/verify-release.py",
                "--commit",
                subprocess.check_output(
                    ["git", "rev-parse", "HEAD"],
                    cwd=ROOT,
                    text=True
                ).strip()
            ]
        ),

        (
            "Release tooling tests",
            [
                sys.executable,
                "scripts/test-release-tools.py"
            ]
        )
    ):

        passed = command_passes(command)

        add(
            label,
            "Verified" if passed else "Failed",
            passed
        )

    try:

        security = json.loads(
            (
                TARGET
                / "security"
                / "dashboard.json"
            ).read_text(encoding="utf-8")
        )

        scopes = {
            item["scope"]: item
            for item in security
        }

        for scope in ("runtime", "full"):

            report = scopes[scope]

            blockers = len(report["blocking"])

            add(
                f"Security - {scope}",
                f"{blockers} blockers",
                report["passed"] is True
                and report["dependencies"] > 0
                and blockers
                <= CONFIG["maximumBlockingVulnerabilities"]
            )

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError
    ) as error:

        add("Security assessment", error, False)

    print("=" * 90)

    print("TRUST-QA RELEASE READINESS DASHBOARD")

    print("=" * 90)

    print(
        f"{'Quality gate':<35}"
        f"{'Result':<38}"
        f"{'Status':<12}"
    )

    print("-" * 90)

    for result in results:

        status = "PASS" if result["passed"] else "FAIL"

        print(
            f"{result['name']:<35}"
            f"{result['value'][:36]:<38}"
            f"{status:<12}"
        )

    passed = sum(
        result["passed"]
        for result in results
    )

    failed = len(results) - passed

    print("=" * 90)

    print(f"Total checks : {len(results)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")

    report = {
        "generatedAt": datetime.now(
            timezone.utc
        ).isoformat(),
        "checks": results,
        "passed": passed,
        "failed": failed,
        "evidenceChecksPassed": failed == 0
    }

    output = REPORT_DIR / "readiness.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("=" * 90)

    if failed:

        print("RELEASE READINESS CHECKS FAILED")

        return 1

    print("RELEASE EVIDENCE CHECKS PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())