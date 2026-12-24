#!/usr/bin/env python3

import argparse
import csv
import os
import shutil
import subprocess
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs" / "testing" / "data"

REPORTS = ROOT / "target" / "traceability"

PRIMARY = DATA / "automation-mapping.csv"

SUPPORTING = DATA / "additional-automation-links.csv"

CASES = DATA / "test-cases.csv"

EXECUTIONS = REPORTS / "executed-tests.csv"


PG = "PostgreSQL End-to-End Course API Tests#"

SERVICE = "qa.course.service.CourseServiceTest#"


PRIMARY_PLAN = {
    "TC-034": (
        "BUS-001",
        PG + "duplicateCreate",
    ),
    "TC-035": (
        "BUS-002",
        PG + "updatesDraftWithoutChangingCode",
    ),
    "TC-036": (
        "BUS-003",
        PG + "duplicateUpdate",
    ),
    "TC-037": (
        "BUS-004",
        PG + "forbiddenTransition(String, String)[4]",
    ),
    "TC-038": (
        "BUS-005",
        PG + "forbiddenTransition(String, String)[1]",
    ),
    "TC-039": (
        "BUS-005",
        PG + "forbiddenTransition(String, String)[2]",
    ),
    "TC-040": (
        "BUS-006",
        PG + "forbiddenTransition(String, String)[3]",
    ),
}


SUPPORTING_PLAN = [
    (
        "TC-034",
        SERVICE + "stripsSpacesBeforeCheckingDuplicate",
        "Service rejects a normalized duplicate code "
        "without saving the entity.",
    ),
    (
        "TC-035",
        SERVICE
        + "editsWithoutTreatingOwnCodeAsDuplicate"
        + "(CourseStatus)[1]",
        "Service permits editing an editable course "
        "without checking its unchanged code for duplicates.",
    ),
    (
        "TC-035",
        SERVICE
        + "editsWithoutTreatingOwnCodeAsDuplicate"
        + "(CourseStatus)[2]",
        "Service permits editing the second eligible status "
        "without checking its unchanged code for duplicates.",
    ),
    (
        "TC-036",
        SERVICE + "duplicateUpdateLeavesEntityUntouched",
        "Duplicate update preserves the previous code and "
        "title and prevents persistence.",
    ),
    (
        "TC-037",
        SERVICE + "cannotEditArchive",
        "Archived course modification raises a business "
        "exception and prevents persistence.",
    ),
    (
        "TC-040",
        SERVICE + "rejectsRepeatedArchive",
        "Repeated archival raises an invalid status "
        "exception and prevents persistence.",
    ),
]


def read_csv(path):

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        reader = csv.DictReader(stream)

        fields = reader.fieldnames

        if not fields:
            raise ValueError(
                f"Missing CSV headers: {path.name}"
            )

        rows = list(reader)

        for row in rows:

            if None in row or any(
                value is None
                for value in row.values()
            ):
                raise ValueError(
                    f"Malformed CSV: {path.name}"
                )

        return fields, rows


def unique_index(rows, key):

    result = {}

    for row in rows:

        value = row[key]

        if not value:
            raise ValueError(
                f"Empty identifier: {key}"
            )

        if value in result:
            raise ValueError(
                f"Duplicate identifier: {value}"
            )

        result[value] = row

    return result


def write_csv(path, fields, rows):

    temporary = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            delete=False
        ) as stream:

            temporary = Path(stream.name)

            writer = csv.DictWriter(
                stream,
                fieldnames=fields,
                lineterminator="\n"
            )

            writer.writeheader()

            writer.writerows(rows)

        shutil.copymode(path, temporary)

        os.replace(temporary, path)

    finally:

        if temporary is not None:
            temporary.unlink(missing_ok=True)


def require_execution(reference, executions, engine):

    record = executions.get(reference)

    if record is None:
        raise ValueError(
            f"Execution not found: {reference}"
        )

    if record["status"].upper() != "PASSED":
        raise ValueError(
            f"Execution did not pass: {reference}"
        )

    if record["engine"].lower() != engine:
        raise ValueError(
            f"Unexpected execution engine: {reference}"
        )


def validate_reports():

    scripts = [
        "generate-traceability.py",
        "validate-traceability.py",
        "analyze-requirement-coverage.py",
        "validate-evidence-links.py",
        "analyze-automation-gaps.py",
    ]

    for script in scripts:

        print(f"\nRunning {script}", flush=True)

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / script)
            ],
            cwd=ROOT,
            check=True
        )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    args = parser.parse_args()

    print("=" * 80)
    print("TRUST-QA BUSINESS RULE MAPPING")
    print("=" * 80)

    print(
        "Mode:",
        "APPLY" if args.apply else "DRY RUN"
    )

    primary_fields, primary_rows = read_csv(PRIMARY)

    support_fields, support_rows = read_csv(SUPPORTING)

    _, case_rows = read_csv(CASES)

    _, execution_rows = read_csv(EXECUTIONS)

    cases = unique_index(
        case_rows,
        "test_case_id"
    )

    primary = unique_index(
        primary_rows,
        "test_case_id"
    )

    executions = unique_index(
        execution_rows,
        "reference"
    )

    if set(cases) != set(primary):
        raise ValueError(
            "Primary mapping inventory is incomplete"
        )

    existing_links = {}

    for row in support_rows:

        key = (
            row["test_case_id"],
            row["automation_type"],
            row["automation_reference"]
        )

        if key in existing_links:
            raise ValueError(
                f"Duplicate supporting link: {key}"
            )

        existing_links[key] = row

    before = sum(
        row["review_status"] == "VERIFIED"
        and row["automation_type"] == "JAVA"
        for row in primary_rows
    )

    added_primary = 0

    added_support = 0

    print()
    print("Primary evidence")
    print("-" * 80)

    for case_id, plan in PRIMARY_PLAN.items():

        requirement_id, reference = plan

        if case_id not in cases:
            raise ValueError(
                f"Unknown case: {case_id}"
            )

        if (
            cases[case_id]["requirement_id"]
            != requirement_id
        ):
            raise ValueError(
                f"Requirement mismatch: {case_id}"
            )

        require_execution(
            reference,
            executions,
            "failsafe"
        )

        row = primary[case_id]

        if (
            row["automation_type"] == "JAVA"
            and row["automation_reference"] == reference
            and row["review_status"] == "VERIFIED"
        ):

            print(f"[EXISTS] {case_id}")

            continue

        if (
            row["automation_type"] != "UNMAPPED"
            or row["automation_reference"].strip()
            or row["review_status"] != "PENDING"
        ):
            raise ValueError(
                f"Existing mapping protected: {case_id}"
            )

        row["automation_type"] = "JAVA"

        row["automation_reference"] = reference

        row["review_status"] = "VERIFIED"

        added_primary += 1

        print(f"[ADD] {case_id} -> {reference}")

    print()
    print("Supporting evidence")
    print("-" * 80)

    for case_id, reference, scope in SUPPORTING_PLAN:

        require_execution(
            reference,
            executions,
            "surefire"
        )

        key = (
            case_id,
            "JAVA",
            reference
        )

        if key in existing_links:

            existing = existing_links[key]

            if (
                existing["review_status"] != "VERIFIED"
                or not existing["evidence_scope"].strip()
            ):
                raise ValueError(
                    f"Existing link needs review: {key}"
                )

            print(f"[EXISTS] {case_id} -> {reference}")

            continue

        if (
            primary[case_id]["automation_reference"]
            == reference
        ):
            raise ValueError(
                f"Primary evidence duplicated: {case_id}"
            )

        row = {
            "test_case_id": case_id,
            "automation_type": "JAVA",
            "automation_reference": reference,
            "review_status": "VERIFIED",
            "evidence_scope": scope,
        }

        support_rows.append(row)

        existing_links[key] = row

        added_support += 1

        print(f"[ADD] {case_id} -> {reference}")

    after = before + added_primary

    total = len(cases)

    print()
    print("=" * 80)
    print("MAPPING CHANGE SUMMARY")
    print("=" * 80)

    print(f"Designed cases          : {total}")
    print(f"Previous primary links  : {before}")
    print(f"New primary links       : {added_primary}")
    print(f"New supporting links    : {added_support}")
    print(f"Projected primary links : {after}")
    print(f"Previous coverage       : {100 * before / total:.2f}%")
    print(f"Projected coverage      : {100 * after / total:.2f}%")

    if not args.apply:

        print()
        print("DRY RUN COMPLETED")
        print("No mapping files were modified.")

        return 0

    if added_primary == 0 and added_support == 0:

        validate_reports()

        print("All planned relationships already exist.")

        return 0

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    backup = (
        Path.home()
        / "TRUST-QA-traceability-backups"
        / timestamp
    )

    backup.mkdir(
        parents=True,
        exist_ok=False
    )

    shutil.copy2(
        PRIMARY,
        backup / PRIMARY.name
    )

    shutil.copy2(
        SUPPORTING,
        backup / SUPPORTING.name
    )

    print(f"Backup: {backup}")

    try:

        write_csv(
            PRIMARY,
            primary_fields,
            primary_rows
        )

        write_csv(
            SUPPORTING,
            support_fields,
            support_rows
        )

        validate_reports()

    except BaseException:

        print("Validation failed. Restoring original mappings.")

        shutil.copy2(
            backup / PRIMARY.name,
            PRIMARY
        )

        shutil.copy2(
            backup / SUPPORTING.name,
            SUPPORTING
        )

        try:
            validate_reports()
        except Exception as error:
            print(f"Report regeneration warning: {error}")

        raise

    print()
    print("=" * 80)
    print("BUSINESS RULE MAPPING APPLIED SUCCESSFULLY")
    print("=" * 80)

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        csv.Error,
        subprocess.CalledProcessError
    ) as error:

        print(f"BUSINESS MAPPING FAILED: {error}")

        sys.exit(1)
