#!/usr/bin/env python3

import csv
import json
import sys

from collections import defaultdict, Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs/testing/data"

OUTPUT = ROOT / "target/traceability"

OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)


def read_csv(path):

    with path.open(
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def write_csv(path, rows, fields):

    with path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            lineterminator="\n"
        )

        writer.writeheader()

        writer.writerows(rows)


def percent(value, total):

    return round(
        100 * value / total, 2
    ) if total else 0.0


def main():

    requirements = read_csv(
        DATA / "requirements.csv"
    )

    cases = read_csv(
        DATA / "test-cases.csv"
    )

    primary = read_csv(
        DATA / "automation-mapping.csv"
    )

    additional = read_csv(
        DATA / "additional-automation-links.csv"
    )

    executions = read_csv(
        OUTPUT / "executed-tests.csv"
    )

    case_ids = {
        row["test_case_id"]
        for row in cases
    }

    reference_counts = Counter(
        row["reference"]
        for row in executions
    )

    statuses = {
        row["reference"]: row["status"]
        for row in executions
    }

    requirement_cases = defaultdict(set)

    for case in cases:

        requirement_cases[
            case["requirement_id"]
        ].add(
            case["test_case_id"]
        )

    relationships = set()

    primary_passed = set()

    supporting_links = 0

    orphaned = []

    errors = []

    for source, rows in [
        ("PRIMARY", primary),
        ("ADDITIONAL", additional)
    ]:

        for row in rows:

            identifier = row["test_case_id"]

            if identifier not in case_ids:

                errors.append(
                    f"Unknown test case: {identifier}"
                )

                continue

            if row["review_status"] != "VERIFIED":

                if source == "ADDITIONAL":

                    errors.append(
                        f"Unreviewed supporting link: {identifier}"
                    )

                continue

            if row["automation_type"] != "JAVA":
                continue

            reference = row[
                "automation_reference"
            ].strip()

            key = (identifier, reference)

            if key in relationships:

                errors.append(
                    f"Duplicate relationship: {key}"
                )

                continue

            relationships.add(key)

            if reference_counts[reference] != 1:

                orphaned.append({
                    "test_case_id": identifier,
                    "reference": reference,
                    "source": source
                })

                continue

            if statuses[reference] != "PASSED":

                errors.append(
                    f"Non-passing execution: {reference}"
                )

                continue

            if source == "PRIMARY":

                primary_passed.add(identifier)

            else:

                supporting_links += 1

    covered = 0

    partial = 0

    unmapped = 0

    report = []

    print("=" * 95)
    print("TRUST-QA REQUIREMENT-LEVEL COVERAGE")
    print("=" * 95)

    print(
        f"{'Requirement':<16}"
        f"{'Cases':>10}"
        f"{'Mapped':>10}"
        f"{'Coverage':>15}"
        f"{'Status':>25}"
    )

    print("-" * 95)

    for requirement in requirements:

        identifier = requirement["requirement_id"]

        designed = requirement_cases[identifier]

        passed = designed & primary_passed

        missing = designed - primary_passed

        total = len(designed)

        mapped = len(passed)

        coverage = percent(mapped, total)

        if total == 0:

            status = "NO_DESIGN"

            errors.append(
                f"{identifier} has no designed cases"
            )

        elif mapped == total:

            status = "FULLY_MAPPED"

            covered += 1

        elif mapped > 0:

            status = "PARTIALLY_MAPPED"

            partial += 1

        else:

            status = "UNMAPPED"

            unmapped += 1

        print(
            f"{identifier:<16}"
            f"{total:>10}"
            f"{mapped:>10}"
            f"{coverage:>14.2f}%"
            f"{status:>25}"
        )

        report.append({
            "requirement_id": identifier,
            "priority": requirement["priority"],
            "risk_id": requirement["risk_id"],
            "designed_cases": total,
            "mapped_cases": mapped,
            "coverage_percent": coverage,
            "status": status,
            "missing_cases": ";".join(
                sorted(missing)
            )
        })

    summary = {
        "requirements": len(requirements),
        "designed_cases": len(cases),
        "primary_cases_passed": len(primary_passed),
        "additional_links_passed": supporting_links,
        "reviewed_relationships": len(relationships),
        "fully_mapped_requirements": covered,
        "partially_mapped_requirements": partial,
        "unmapped_requirements": unmapped,
        "case_mapping_percent": percent(
            len(primary_passed),
            len(cases)
        ),
        "fully_mapped_requirement_percent": percent(
            covered,
            len(requirements)
        ),
        "orphaned_references": len(orphaned),
        "errors": errors
    }

    write_csv(
        OUTPUT / "requirement-coverage.csv",
        report,
        [
            "requirement_id",
            "priority",
            "risk_id",
            "designed_cases",
            "mapped_cases",
            "coverage_percent",
            "status",
            "missing_cases"
        ]
    )

    write_csv(
        OUTPUT / "orphaned-references.csv",
        orphaned,
        [
            "test_case_id",
            "reference",
            "source"
        ]
    )

    (
        OUTPUT / "requirement-coverage.json"
    ).write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    print("=" * 95)

    print(f"Requirements               : {len(requirements)}")
    print(f"Designed test cases        : {len(cases)}")
    print(f"Mapped primary cases       : {len(primary_passed)}")
    print(f"Additional passing links   : {supporting_links}")
    print(f"Reviewed relationships     : {len(relationships)}")
    print(f"Fully mapped requirements  : {covered}")
    print(f"Partially mapped           : {partial}")
    print(f"Unmapped requirements      : {unmapped}")
    print(f"Orphaned references        : {len(orphaned)}")
    print(f"Validation errors          : {len(errors)}")

    print(
        f"Case mapping coverage      : "
        f"{summary['case_mapping_percent']:.2f}%"
    )

    print("=" * 95)

    if errors:

        for error in errors:

            print(f"[ERROR] {error}")

    if errors or orphaned:

        print("REQUIREMENT COVERAGE INTEGRITY FAILED")

        return 1

    print("REQUIREMENT COVERAGE ANALYSIS PASSED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
