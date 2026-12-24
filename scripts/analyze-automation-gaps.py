#!/usr/bin/env python3

import csv
import json
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs" / "testing" / "data"

REPORTS = ROOT / "target" / "traceability"


def read_csv(path):

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        return list(csv.DictReader(stream))


def classify(category):

    classifications = {
        "Business": "SERVICE_AND_API",
        "Functional": "REST_API",
        "Validation": "REQUEST_VALIDATION",
        "ErrorHandling": "NEGATIVE_API",
        "Concurrency": "CONCURRENCY",
        "DataIntegrity": "POSTGRESQL",
        "Performance": "K6",
        "ReleaseIntegrity": "RELEASE_VERIFICATION",
    }

    return classifications.get(
        category,
        "MANUAL_REVIEW"
    )


def main():

    requirements = {
        row["requirement_id"]: row
        for row in read_csv(
            DATA / "requirements.csv"
        )
    }

    cases = read_csv(
        DATA / "test-cases.csv"
    )

    mappings = {
        row["test_case_id"]: row
        for row in read_csv(
            DATA / "automation-mapping.csv"
        )
    }

    executions = {
        row["reference"]: row["status"].upper()
        for row in read_csv(
            REPORTS / "executed-tests.csv"
        )
    }

    gaps = []

    categories = Counter()

    priorities = Counter()

    layers = Counter()

    for case in cases:

        case_id = case["test_case_id"]

        requirement_id = case["requirement_id"]

        requirement = requirements[requirement_id]

        mapping = mappings[case_id]

        automation_type = mapping["automation_type"]

        reference = mapping["automation_reference"]

        review = mapping["review_status"]

        if automation_type == "UNMAPPED":

            reason = "NO_PRIMARY_MAPPING"

        elif review != "VERIFIED":

            reason = "REVIEW_PENDING"

        elif not reference:

            reason = "MISSING_REFERENCE"

        elif automation_type == "JAVA":

            if reference not in executions:

                reason = "EXECUTION_NOT_FOUND"

            elif executions[reference] != "PASSED":

                reason = "EXECUTION_NOT_PASSED"

            else:

                continue

        else:

            reason = "EXTERNAL_VERIFICATION_REQUIRED"

        category = requirement["category"]

        priority = requirement["priority"]

        layer = classify(category)

        gaps.append({
            "test_case_id": case_id,
            "requirement_id": requirement_id,
            "category": category,
            "priority": priority,
            "risk_id": requirement["risk_id"],
            "title": case["title"],
            "recommended_layer": layer,
            "gap_reason": reason,
            "expected_result": case["expected_result"],
        })

        categories[category] += 1

        priorities[priority] += 1

        layers[layer] += 1

    priority_order = {
        "CRITICAL": 0,
        "P0": 0,
        "HIGH": 1,
        "P1": 1,
        "MEDIUM": 2,
        "P2": 2,
        "LOW": 3,
        "P3": 3,
    }

    gaps.sort(
        key=lambda gap: (
            priority_order.get(
                gap["priority"].upper(),
                99
            ),
            gap["test_case_id"]
        )
    )

    REPORTS.mkdir(parents=True, exist_ok=True)

    csv_path = REPORTS / "automation-gaps.csv"

    json_path = REPORTS / "automation-gaps.json"

    fields = [
        "test_case_id",
        "requirement_id",
        "category",
        "priority",
        "risk_id",
        "title",
        "recommended_layer",
        "gap_reason",
        "expected_result",
    ]

    with csv_path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as stream:

        writer = csv.DictWriter(
            stream,
            fieldnames=fields,
            lineterminator="\n"
        )

        writer.writeheader()

        writer.writerows(gaps)

    summary = {
        "designed_cases": len(cases),
        "verified_java_cases": len(cases) - len(gaps),
        "cases_requiring_review": len(gaps),
        "categories": dict(categories),
        "priorities": dict(priorities),
        "recommended_layers": dict(layers),
        "gaps": gaps,
    }

    json_path.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    print("=" * 85)
    print("TRUST-QA AUTOMATION GAP ANALYSIS")
    print("=" * 85)

    print(f"Designed cases         : {len(cases)}")
    print(f"Verified Java cases    : {len(cases) - len(gaps)}")
    print(f"Cases requiring review : {len(gaps)}")

    print()
    print("Outstanding cases by category")
    print("-" * 85)

    for category, count in sorted(categories.items()):

        print(f"{category:<35}{count:>6}")

    print()
    print("Outstanding cases by priority")
    print("-" * 85)

    for priority, count in sorted(priorities.items()):

        print(f"{priority:<35}{count:>6}")

    print()
    print("Recommended testing layers")
    print("-" * 85)

    for layer, count in sorted(layers.items()):

        print(f"{layer:<35}{count:>6}")

    print()
    print("Individual test cases")
    print("-" * 85)

    for gap in gaps:

        print(
            f"{gap['test_case_id']:<12}"
            f"{gap['requirement_id']:<14}"
            f"{gap['priority']:<12}"
            f"{gap['title']}"
        )

    print("=" * 85)

    print(f"CSV report  : {csv_path.relative_to(ROOT)}")
    print(f"JSON report : {json_path.relative_to(ROOT)}")

    print("AUTOMATION GAP ANALYSIS COMPLETED")

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        csv.Error
    ) as error:

        print(f"AUTOMATION GAP ANALYSIS FAILED: {error}")

        sys.exit(1)
