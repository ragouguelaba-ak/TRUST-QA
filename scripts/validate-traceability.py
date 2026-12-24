#!/usr/bin/env python3

import argparse
import csv
import json
import re
import subprocess
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs/testing/data"

OUTPUT = ROOT / "target/traceability"

RESULTS = []


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")


def read_csv(path):

    with path.open(
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def unique(values):

    return len(values) == len(set(values))


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--strict-mapping",
        action="store_true"
    )

    args = parser.parse_args()

    print("=" * 75)
    print("TRUST-QA TRACEABILITY QUALITY GATE")
    print("=" * 75)

    requirements = read_csv(
        DATA / "requirements.csv"
    )

    cases = read_csv(
        DATA / "test-cases.csv"
    )

    mappings = read_csv(
        DATA / "automation-mapping.csv"
    )

    requirement_ids = [
        row["requirement_id"]
        for row in requirements
    ]

    case_ids = [
        row["test_case_id"]
        for row in cases
    ]

    mapping_ids = [
        row["test_case_id"]
        for row in mappings
    ]

    risk_text = (
        ROOT / "docs/testing/risk-register.md"
    ).read_text(encoding="utf-8")

    risk_ids = set(
        re.findall(
            r"\bRSK-[0-9]{3}\b",
            risk_text
        )
    )

    check(
        "At least 30 requirements",
        len(requirements) >= 30
    )

    check(
        "At least 50 designed test cases",
        len(cases) >= 50
    )

    check(
        "Unique requirement identifiers",
        unique(requirement_ids)
    )

    check(
        "Unique test case identifiers",
        unique(case_ids)
    )

    check(
        "Unique automation mapping identifiers",
        unique(mapping_ids)
    )

    check(
        "Valid requirement identifiers",
        all(
            re.fullmatch(
                r"(API|VAL|BUS|ERR|NFR)-[0-9]{3}",
                identifier
            )
            for identifier in requirement_ids
        )
    )

    check(
        "Valid test case identifiers",
        all(
            re.fullmatch(
                r"TC-[0-9]{3}",
                identifier
            )
            for identifier in case_ids
        )
    )

    check(
        "Complete mapping inventory",
        set(mapping_ids) == set(case_ids)
    )

    check(
        "All risk references exist",
        all(
            row["risk_id"] in risk_ids
            for row in requirements
        )
    )

    source_names = {
        path.name
        for directory in [
            "src/main",
            "src/test",
            "scripts"
        ]
        for path in (ROOT / directory).rglob("*")
        if path.is_file()
    }

    check(
        "All requirement sources exist",
        all(
            row["source"] in source_names
            for row in requirements
        )
    )

    check(
        "All test cases reference valid requirements",
        all(
            row["requirement_id"] in requirement_ids
            for row in cases
        )
    )

    designed = {
        row["requirement_id"]
        for row in cases
    }

    check(
        "100 percent requirements design coverage",
        designed == set(requirement_ids)
    )

    check(
        "Valid requirement priorities",
        all(
            row["priority"] in {
                "P0", "P1", "P2", "P3"
            }
            for row in requirements
        )
    )

    for field in [
        "title",
        "technique",
        "precondition",
        "action",
        "expected_result"
    ]:

        check(
            f"Nonempty test case {field}",
            all(
                row.get(field, "").strip()
                for row in cases
            )
        )

    check(
        "Valid automation categories",
        all(
            row["automation_type"] in {
                "JAVA",
                "K6",
                "RELEASE",
                "MANUAL",
                "UNMAPPED"
            }
            for row in mappings
        )
    )

    check(
        "Valid mapping review status",
        all(
            row["review_status"] in {
                "PENDING",
                "VERIFIED"
            }
            for row in mappings
        )
    )

    check(
        "Verified mappings contain references",
        all(
            row["review_status"] != "VERIFIED"
            or (
                row["automation_reference"].strip()
                and row["automation_type"] != "UNMAPPED"
            )
            for row in mappings
        )
    )

    if not all(RESULTS):

        print("TRACEABILITY SOURCE VALIDATION FAILED")

        return 1

    subprocess.run(
        [
            sys.executable,
            str(
                ROOT / "scripts/generate-traceability.py"
            )
        ],
        cwd=ROOT,
        check=True
    )

    summary = json.loads(
        (
            OUTPUT / "traceability-summary.json"
        ).read_text(encoding="utf-8")
    )

    matrix = read_csv(
        OUTPUT / "requirements-traceability.csv"
    )

    check(
        "Application execution baseline preserved",
        summary["java_execution_records"] >= 218
    )

    check(
        "Surefire baseline preserved",
        summary["execution_engines"].get(
            "surefire", 0
        ) >= 114
    )

    check(
        "Failsafe baseline preserved",
        summary["execution_engines"].get(
            "failsafe", 0
        ) >= 104
    )

    check(
        "All execution records passed",
        summary["execution_status"].get(
            "PASSED", 0
        ) == summary["java_execution_records"]
    )

    check(
        "All reviewed Java mappings have execution evidence",
        all(
            row["execution_status"]
            != "NO_EXECUTION_EVIDENCE"
            for row in matrix
        )
    )

    if args.strict_mapping:

        check(
            "Every designed case has reviewed mapping",
            all(
                row["review_status"] == "VERIFIED"
                and row["automation_reference"].strip()
                for row in mappings
            )
        )

    else:

        print(
            "[INFO] Complete mapping enforcement deferred"
        )

    categories = Counter(
        row["category"]
        for row in requirements
    )

    print()
    print("Requirement categories")

    for name, count in sorted(categories.items()):

        print(f"  {name:<22} {count}")

    total = len(RESULTS)

    passed = sum(RESULTS)

    failed = total - passed

    print()
    print("=" * 75)
    print(f"Total checks : {total}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print("=" * 75)

    if failed:

        print("TRACEABILITY QUALITY GATE FAILED")

        return 1

    print("TRACEABILITY QUALITY GATE PASSED")

    return 0


if __name__ == "__main__":

    try:

        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError
    ) as error:

        print(f"[ERROR] {error}")

        sys.exit(1)
