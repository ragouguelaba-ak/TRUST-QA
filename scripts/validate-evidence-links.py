#!/usr/bin/env python3

import argparse
import csv
import json
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs" / "testing" / "data"

REPORTS = ROOT / "target" / "traceability"

OUTPUT = REPORTS / "evidence-validation.json"


ALLOWED_TYPES = {
    "JAVA",
    "K6",
    "RELEASE",
    "MANUAL",
    "UNMAPPED",
}

ALLOWED_STATUSES = {
    "VERIFIED",
    "PENDING",
}


def read_csv(path, required):

    if not path.is_file():
        raise ValueError(f"Missing file: {path}")

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        reader = csv.DictReader(stream)

        headers = reader.fieldnames or []

        missing = required - set(headers)

        if missing:
            raise ValueError(
                f"{path.name}: Missing columns {sorted(missing)}"
            )

        if len(headers) != len(set(headers)):
            raise ValueError(
                f"{path.name}: Duplicate column names"
            )

        rows = []

        for number, row in enumerate(reader, start=2):

            if None in row or any(
                value is None for value in row.values()
            ):
                raise ValueError(
                    f"{path.name}:{number}: Invalid CSV row"
                )

            rows.append({
                key: value.strip()
                for key, value in row.items()
            })

        return rows


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--strict",
        action="store_true",
        help="Require every primary case to be reviewed"
    )

    args = parser.parse_args()

    errors = []
    warnings = []
    checks = []

    def check(description, condition):

        checks.append({
            "description": description,
            "passed": bool(condition)
        })

        if condition:
            print(f"[PASS] {description}")
        else:
            print(f"[FAIL] {description}")
            errors.append(description)

    print("=" * 78)
    print("TRUST-QA AUTOMATION EVIDENCE INTEGRITY")
    print("=" * 78)

    cases = read_csv(
        DATA / "test-cases.csv",
        {
            "test_case_id",
            "requirement_id",
        }
    )

    primary = read_csv(
        DATA / "automation-mapping.csv",
        {
            "test_case_id",
            "automation_type",
            "automation_reference",
            "review_status",
        }
    )

    additional = read_csv(
        DATA / "additional-automation-links.csv",
        {
            "test_case_id",
            "automation_type",
            "automation_reference",
            "review_status",
            "evidence_scope",
        }
    )

    executions = read_csv(
        REPORTS / "executed-tests.csv",
        {
            "reference",
            "status",
            "engine",
        }
    )

    case_ids = [
        row["test_case_id"]
        for row in cases
    ]

    primary_ids = [
        row["test_case_id"]
        for row in primary
    ]

    execution_refs = [
        row["reference"]
        for row in executions
    ]

    case_set = set(case_ids)

    execution_index = {
        row["reference"]: row
        for row in executions
    }

    print()
    print("Inventory validation")
    print("-" * 78)

    check(
        "Minimum 64 designed test cases",
        len(cases) >= 64
    )

    check(
        "Minimum 218 Java execution records",
        len(executions) >= 218
    )

    check(
        "Nonempty test case identifiers",
        all(case_ids)
    )

    check(
        "Unique designed test case identifiers",
        len(case_ids) == len(case_set)
    )

    check(
        "Unique primary mapping identifiers",
        len(primary_ids) == len(set(primary_ids))
    )

    check(
        "Complete primary mapping inventory",
        case_set == set(primary_ids)
    )

    check(
        "Nonempty execution references",
        all(execution_refs)
    )

    check(
        "Unique Java execution references",
        len(execution_refs) == len(set(execution_refs))
    )

    check(
        "All Java execution records passed",
        all(
            row["status"].upper() == "PASSED"
            for row in executions
        )
    )

    engines = Counter(
        row["engine"].lower()
        for row in executions
    )

    check(
        "Surefire execution baseline",
        engines["surefire"] >= 114
    )

    check(
        "Failsafe execution baseline",
        engines["failsafe"] >= 104
    )

    seen = set()

    java_primary = set()

    verified_primary = set()

    pending = set()

    external = set()

    supporting_count = 0

    orphaned = []

    duplicates = []

    invalid_types = []

    invalid_statuses = []

    invalid_mappings = []

    unsuccessful = []

    missing_references = []

    missing_scope = []

    print()
    print("Relationship validation")
    print("-" * 78)

    for relationship, rows in [
        ("PRIMARY", primary),
        ("SUPPORTING", additional),
    ]:

        for number, row in enumerate(rows, start=2):

            case_id = row["test_case_id"]

            category = row["automation_type"]

            reference = row["automation_reference"]

            status = row["review_status"]

            label = (
                f"{relationship} row {number} "
                f"({case_id})"
            )

            if case_id not in case_set:
                orphaned.append(label)
                continue

            if category not in ALLOWED_TYPES:
                invalid_types.append(
                    f"{label}: {category}"
                )
                continue

            if status not in ALLOWED_STATUSES:
                invalid_statuses.append(
                    f"{label}: {status}"
                )
                continue

            if relationship == "SUPPORTING":

                if not row["evidence_scope"]:
                    missing_scope.append(label)

                if category == "UNMAPPED":
                    invalid_mappings.append(
                        f"{label}: Unmapped supporting link"
                    )
                    continue

            if category == "UNMAPPED":

                if reference or status != "PENDING":
                    invalid_mappings.append(label)

                pending.add(case_id)

                continue

            if not reference:
                missing_references.append(label)
                continue

            key = (
                case_id,
                category,
                reference
            )

            if key in seen:

                duplicates.append(
                    f"{label}: {reference}"
                )

                continue

            seen.add(key)

            if category == "JAVA":

                execution = execution_index.get(reference)

                if execution is None:

                    orphaned.append(
                        f"{label}: {reference}"
                    )

                    continue

                if execution["status"].upper() != "PASSED":

                    unsuccessful.append(
                        f"{label}: {reference}"
                    )

                    continue

            if status == "PENDING":

                if relationship == "PRIMARY":
                    pending.add(case_id)

                warnings.append(
                    f"{label}: Evidence review pending"
                )

                continue

            if relationship == "PRIMARY":

                verified_primary.add(case_id)

                if category == "JAVA":
                    java_primary.add(case_id)
                else:
                    external.add(case_id)

            else:

                supporting_count += 1

    groups = [
        (
            "Valid automation categories",
            invalid_types
        ),
        (
            "Valid review statuses",
            invalid_statuses
        ),
        (
            "Consistent mapping states",
            invalid_mappings
        ),
        (
            "Complete automation references",
            missing_references
        ),
        (
            "No orphaned evidence links",
            orphaned
        ),
        (
            "No duplicate relationships",
            duplicates
        ),
        (
            "All linked Java executions passed",
            unsuccessful
        ),
        (
            "Supporting evidence descriptions present",
            missing_scope
        ),
    ]

    for description, problems in groups:

        check(description, not problems)

        for problem in problems:

            print(f"       {problem}")

    check(
        "Existing Java mapping baseline preserved",
        len(java_primary) >= 31
    )

    check(
        "Supporting relationship baseline preserved",
        supporting_count >= 8
    )

    if args.strict:

        check(
            "All primary cases reviewed",
            verified_primary == case_set
        )

    else:

        print(
            "[INFO] Complete mapping enforcement deferred"
        )

    total = len(case_set)

    java_coverage = (
        100 * len(java_primary) / total
        if total else 0
    )

    review_coverage = (
        100 * len(verified_primary) / total
        if total else 0
    )

    if external:

        warnings.append(
            "External evidence requires independent "
            "artifact verification"
        )

    summary = {
        "designed_test_cases": total,
        "java_executions": len(executions),
        "surefire_executions": engines["surefire"],
        "failsafe_executions": engines["failsafe"],
        "verified_java_primary": len(java_primary),
        "reviewed_external_primary": len(external),
        "verified_supporting_links": supporting_count,
        "reviewed_primary_cases": len(verified_primary),
        "pending_primary_cases": sorted(pending),
        "java_mapping_percent": round(java_coverage, 2),
        "primary_review_percent": round(review_coverage, 2),
        "orphaned_references": orphaned,
        "duplicate_relationships": duplicates,
        "unsuccessful_executions": unsuccessful,
        "missing_evidence_scope": missing_scope,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "strict_mode": args.strict,
        "status": "FAIL" if errors else "PASS",
    }

    REPORTS.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    print()
    print("=" * 78)
    print("EVIDENCE VALIDATION SUMMARY")
    print("=" * 78)

    print(f"Designed test cases     : {total}")
    print(f"Java executions         : {len(executions)}")
    print(f"Java primary mappings   : {len(java_primary)}")
    print(f"External primary links  : {len(external)}")
    print(f"Supporting links        : {supporting_count}")
    print(f"Pending primary cases   : {len(pending)}")
    print(f"Java mapping coverage   : {java_coverage:.2f}%")
    print(f"Primary review coverage : {review_coverage:.2f}%")
    print(f"Orphaned references     : {len(orphaned)}")
    print(f"Duplicates              : {len(duplicates)}")
    print(f"Quality checks          : {len(checks)}")
    print(f"Failed checks           : {len(errors)}")

    print("=" * 78)

    for warning in warnings:
        print(f"[REVIEW] {warning}")

    print(f"Report: {OUTPUT.relative_to(ROOT)}")

    if errors:

        print("EVIDENCE INTEGRITY VALIDATION FAILED")

        return 1

    print("EVIDENCE INTEGRITY VALIDATION PASSED")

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

        print(f"EVIDENCE VALIDATION ERROR: {error}")

        sys.exit(1)
