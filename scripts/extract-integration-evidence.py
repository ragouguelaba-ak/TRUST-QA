#!/usr/bin/env python3

import csv
import json
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORTS = ROOT / "target" / "traceability"

INVENTORY = REPORTS / "executed-tests.csv"

OUTPUT = REPORTS / "integration-evidence.csv"

SUMMARY = REPORTS / "integration-evidence-summary.json"


SUITES = {
    "qa.course.service.CourseServiceTest": {
        "layer": "SERVICE",
        "minimum": 26,
        "engine": "surefire",
        "source": (
            "src/test/java/qa/course/service/"
            "CourseServiceTest.java"
        ),
    },

    "PostgreSQL Course Repository Integration Tests": {
        "layer": "POSTGRES_REPOSITORY",
        "minimum": 25,
        "engine": "failsafe",
        "source": (
            "src/test/java/qa/course/integration/"
            "CourseRepositoryPostgresIT.java"
        ),
    },

    "PostgreSQL End-to-End Course API Tests": {
        "layer": "POSTGRES_API",
        "minimum": 30,
        "engine": "failsafe",
        "source": (
            "src/test/java/qa/course/integration/"
            "CoursePostgresApiIT.java"
        ),
    },

    "PostgreSQL Concurrency and Transaction Tests": {
        "layer": "CONCURRENCY",
        "minimum": 6,
        "engine": "failsafe",
        "source": (
            "src/test/java/qa/course/integration/"
            "CourseConcurrencyIT.java"
        ),
    },
}


FIELDS = [
    "layer",
    "engine",
    "reference",
    "test",
    "status",
    "duration_seconds",
    "source",
    "report",
]


def main():

    if not INVENTORY.is_file():
        raise SystemExit(
            "Missing executed-tests.csv. "
            "Run scripts/generate-traceability.py first."
        )

    with INVENTORY.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        reader = csv.DictReader(stream)

        required = {
            "engine",
            "reference",
            "status",
            "duration_seconds",
            "report",
        }

        missing = required - set(reader.fieldnames or [])

        if missing:
            raise SystemExit(
                f"Missing inventory columns: {sorted(missing)}"
            )

        inventory = list(reader)

    evidence = []

    errors = []

    references = set()

    counts = Counter()

    passed = Counter()

    for row in inventory:

        reference = row["reference"].strip()

        class_name, separator, test = reference.partition("#")

        if not separator or class_name not in SUITES:
            continue

        suite = SUITES[class_name]

        layer = suite["layer"]

        if reference in references:
            errors.append(
                f"Duplicate execution reference: {reference}"
            )
            continue

        references.add(reference)

        counts[layer] += 1

        status = row["status"].strip().upper()

        engine = row["engine"].strip().lower()

        if engine != suite["engine"]:
            errors.append(
                f"Unexpected execution engine: {reference}"
            )

        if status == "PASSED":
            passed[layer] += 1
        else:
            errors.append(
                f"Unsuccessful execution: {reference} [{status}]"
            )

        evidence.append({
            "layer": layer,
            "engine": engine,
            "reference": reference,
            "test": test,
            "status": status,
            "duration_seconds": row["duration_seconds"],
            "source": suite["source"],
            "report": row["report"],
        })

    for suite in SUITES.values():

        layer = suite["layer"]

        minimum = suite["minimum"]

        if counts[layer] < minimum:
            errors.append(
                f"{layer}: expected at least {minimum}, "
                f"found {counts[layer]}"
            )

        source = ROOT / suite["source"]

        if not source.is_file():
            errors.append(
                f"Missing Java source: {suite['source']}"
            )

    evidence.sort(
        key=lambda row: (
            row["layer"],
            row["reference"]
        )
    )

    REPORTS.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as stream:

        writer = csv.DictWriter(
            stream,
            fieldnames=FIELDS,
            lineterminator="\n"
        )

        writer.writeheader()

        writer.writerows(evidence)

    summary = {
        "total_executions": len(evidence),
        "passed_executions": sum(passed.values()),
        "minimum_executions": sum(
            suite["minimum"]
            for suite in SUITES.values()
        ),
        "layers": {
            suite["layer"]: {
                "executions": counts[suite["layer"]],
                "passed": passed[suite["layer"]],
                "minimum": suite["minimum"],
            }
            for suite in SUITES.values()
        },
        "errors": errors,
        "status": "FAIL" if errors else "PASS",
    }

    SUMMARY.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    print("=" * 75)
    print("TRUST-QA SERVICE AND POSTGRESQL TEST EVIDENCE")
    print("=" * 75)

    print(
        f"{'Testing layer':<30}"
        f"{'Minimum':>12}"
        f"{'Executed':>12}"
        f"{'Passed':>12}"
    )

    print("-" * 75)

    for suite in SUITES.values():

        layer = suite["layer"]

        print(
            f"{layer:<30}"
            f"{suite['minimum']:>12}"
            f"{counts[layer]:>12}"
            f"{passed[layer]:>12}"
        )

    print("-" * 75)

    print(f"Total executions : {len(evidence)}")
    print(f"Passed           : {sum(passed.values())}")
    print(f"Errors           : {len(errors)}")

    print("=" * 75)

    if errors:

        for error in errors:
            print(f"[FAIL] {error}")

        print("INTEGRATION EVIDENCE VALIDATION FAILED")

        return 1

    print("INTEGRATION EVIDENCE VALIDATION PASSED")

    print(f"Evidence: {OUTPUT.relative_to(ROOT)}")
    print(f"Summary : {SUMMARY.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
