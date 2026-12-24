#!/usr/bin/env python3

import csv
import re

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "target/traceability"

SOURCE = OUTPUT / "executed-tests.csv"

DESTINATION = OUTPUT / "mapping-candidates.csv"

CLASS = "qa.course.controller.CourseValidationTest"


CANDIDATES = {
    "TC-013": (
        "blankCode",
        "Null code"
    ),

    "TC-014": (
        "blankCode",
        "Whitespace-only course code"
    ),

    "TC-016": (
        "acceptsLimits",
        "Course code length 50"
    ),

    "TC-018": (
        "blankTitle",
        "Null title"
    ),

    "TC-019": (
        "blankTitle",
        "Blank title"
    ),

    "TC-021": (
        "acceptsLimits",
        "Course title length 200"
    ),

    "TC-023": (
        "acceptsLimits",
        "Null description"
    ),

    "TC-025": (
        "acceptsLimits",
        "Description length 2000"
    ),

    "TC-027": (
        "missing",
        "Missing durationMinutes"
    ),

    "TC-029": (
        "acceptsLimits",
        "Duration equals 1"
    )
}


def main():

    if not SOURCE.is_file():

        raise SystemExit(
            "Missing executed-tests.csv"
        )

    with SOURCE.open(
        encoding="utf-8",
        newline=""
    ) as file:

        executions = list(
            csv.DictReader(file)
        )

    candidates = []

    print("=" * 80)
    print("TRUST-QA PARAMETERIZED MAPPING CANDIDATES")
    print("=" * 80)

    for case_id, definition in CANDIDATES.items():

        method, expected_input = definition

        matches = [
            row
            for row in executions
            if row["class"] == CLASS
            and re.match(
                rf"^{re.escape(method)}(?:\b|\[|\()",
                row["test"]
            )
        ]

        print()
        print(f"{case_id} | {expected_input}")
        print(f"Method: {method}")
        print(f"Candidates: {len(matches)}")

        for match in matches:

            reference = match["reference"]

            print(f"  - {reference}")

            candidates.append({
                "test_case_id": case_id,
                "expected_input": expected_input,
                "method": method,
                "execution_reference": reference,
                "execution_status": match["status"],
                "review_status": "PENDING"
            })

    with DESTINATION.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "test_case_id",
                "expected_input",
                "method",
                "execution_reference",
                "execution_status",
                "review_status"
            ],
            lineterminator="\n"
        )

        writer.writeheader()

        writer.writerows(candidates)

    print()
    print("=" * 80)

    print(f"Designed cases reviewed: {len(CANDIDATES)}")
    print(f"Candidate relationships: {len(candidates)}")
    print(f"Report: {DESTINATION}")

    print("No verified mappings were modified.")


if __name__ == "__main__":

    main()
