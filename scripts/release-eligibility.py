#!/usr/bin/env python3

import json
import subprocess
import sys

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT_DIR = ROOT / "reports" / "release"


def execute(name, command):

    print("=" * 85, flush=True)

    print(f"EXECUTING: {name}", flush=True)

    print("=" * 85, flush=True)

    try:

        process = subprocess.run(
            command,
            cwd=ROOT,
            check=False
        )

        return {
            "name": name,
            "exitCode": process.returncode,
            "passed": process.returncode == 0
        }

    except OSError as error:

        print(f"EXECUTION ERROR: {error}")

        return {
            "name": name,
            "exitCode": 2,
            "passed": False
        }


def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output = REPORT_DIR / "eligibility.json"

    output.unlink(missing_ok=True)

    results = []

    build = execute(
        "Clean regression build",
        ["mvn", "-B", "-ntp", "clean", "verify"]
    )

    results.append(build)

    if build["passed"]:

        checks = [

            (
                "Automated test summary",
                ["python3", "scripts/test-summary.py"]
            ),

            (
                "Code coverage gate",
                ["python3", "scripts/quality-gate.py"]
            ),

            (
                "Mutation analysis",
                [
                    "mvn",
                    "-B",
                    "-ntp",
                    "test-compile",
                    "org.pitest:pitest-maven:mutationCoverage"
                ]
            ),

            (
                "Mutation quality gate",
                ["python3", "scripts/mutation-summary.py"]
            ),

            (
                "Suppression policy",
                [
                    "python3",
                    "scripts/validate-suppressions.py"
                ]
            ),

            (
                "Dependency security",
                ["bash", "scripts/run-security-checks.sh"]
            ),

            (
                "Software Bill of Materials",
                ["bash", "scripts/run-sbom.sh"]
            ),

            (
                "Performance smoke test",
                [
                    "bash",
                    "scripts/run-performance.sh",
                    "smoke"
                ]
            )
        ]

        for name, command in checks:

            results.append(
                execute(name, command)
            )

    passed = all(
        result["passed"]
        for result in results
    )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "checks": results,
        "eligible": passed
    }

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n" + "=" * 85)

    print("TRUST-QA RELEASE ELIGIBILITY REPORT")

    print("=" * 85)

    for result in results:

        status = (
            "PASS"
            if result["passed"]
            else "FAIL"
        )

        print(
            f"{result['name']:<50}"
            f"{status:>10}"
        )

    print("-" * 85)

    print(f"Checks executed : {len(results)}")

    print(
        f"Passed          : "
        f"{sum(item['passed'] for item in results)}"
    )

    print(
        f"Failed          : "
        f"{sum(not item['passed'] for item in results)}"
    )

    print("=" * 85)

    if passed:

        print("AUTOMATED RELEASE CHECKS PASSED")

        return 0

    print("RELEASE BLOCKED")

    return 1


if __name__ == "__main__":
    sys.exit(main())