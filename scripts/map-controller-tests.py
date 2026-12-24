#!/usr/bin/env python3

import argparse
import csv
import os
import subprocess
import sys
import tempfile

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs/testing/data"

OUTPUT = ROOT / "target/traceability"

MAPPING = DATA / "automation-mapping.csv"

EXECUTIONS = OUTPUT / "executed-tests.csv"

CONTROLLER = (
    "qa.course.controller.CourseControllerTest#"
)

VALIDATION = (
    "qa.course.controller.CourseValidationTest#"
)


REVIEWED = {

    # CourseControllerTest

    "TC-001": CONTROLLER + "createsDraft",

    "TC-002": CONTROLLER + "createsDraft",

    "TC-005": CONTROLLER + "readsById",

    "TC-042": CONTROLLER + "malformedBody",

    "TC-043": CONTROLLER + "missing",

    # CourseValidationTest

    "TC-013": VALIDATION + "blankCode(String)[1]",

    "TC-014": VALIDATION + "blankCode(String)[3]",

    "TC-016": VALIDATION + "acceptsLimits(CourseRequest)[2]",

    "TC-018": VALIDATION + "blankTitle(String)[1]",

    "TC-019": VALIDATION + "blankTitle(String)[3]",

    "TC-021": VALIDATION + "acceptsLimits(CourseRequest)[3]",

    "TC-023": VALIDATION + "acceptsLimits(CourseRequest)[1]",

    "TC-025": VALIDATION + "acceptsLimits(CourseRequest)[3]",

    "TC-027": VALIDATION + "missing(String)[3]",

    "TC-029": VALIDATION + "acceptsLimits(CourseRequest)[1]",

    "TC-045": VALIDATION + "concurrentUpdate",

    "TC-046": VALIDATION + "duplicateAtFlush",

    # Strict JSON duration validation

    "TC-051": VALIDATION + "wrongType(String)[1]",

    "TC-052": VALIDATION + "wrongType(String)[2]",

    "TC-053": VALIDATION + "wrongType(String)[3]",

    "TC-054": VALIDATION + "wrongType(String)[4]",

    "TC-055": VALIDATION + "wrongType(String)[5]",

    "TC-056": VALIDATION + "wrongType(String)[6]",

    # Required fields

    "TC-057": VALIDATION + "nullDuration",

    "TC-058": VALIDATION + "missing(String)[1]",

    "TC-059": VALIDATION + "missing(String)[2]",

    "TC-060": VALIDATION + "allErrorsInOrder",

    # HTTP and error handling

    "TC-061": VALIDATION + "rejectsDelete",

    "TC-062": VALIDATION + "duplicateAtFlush",

    "TC-063": CONTROLLER + "rejectsText",

    "TC-064": CONTROLLER + "rejectsXml"
}


def read_csv(path):

    with path.open(
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def save_mapping(rows):

    temporary = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=DATA,
            delete=False
        ) as file:

            temporary = Path(file.name)

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "test_case_id",
                    "automation_type",
                    "automation_reference",
                    "review_status"
                ],
                lineterminator="\n"
            )

            writer.writeheader()

            writer.writerows(rows)

        temporary.chmod(
            MAPPING.stat().st_mode & 0o777
        )

        os.replace(
            temporary,
            MAPPING
        )

    finally:

        if temporary is not None:

            temporary.unlink(
                missing_ok=True
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    args = parser.parse_args()

    print("=" * 90)
    print("TRUST-QA CONTROLLER AUTOMATION MAPPING")
    print("=" * 90)

    print(
        "Mode:",
        "APPLY" if args.apply else "DRY RUN"
    )

    if not EXECUTIONS.is_file():

        raise SystemExit(
            "Generate execution inventory first."
        )

    mappings = read_csv(MAPPING)

    executions = read_csv(EXECUTIONS)

    mapping_index = {
        row["test_case_id"]: row
        for row in mappings
    }

    if len(mapping_index) != len(mappings):

        raise SystemExit(
            "Duplicate test case identifiers"
        )

    reference_count = Counter(
        row["reference"]
        for row in executions
    )

    execution_index = {
        row["reference"]: row
        for row in executions
    }

    changes = []

    errors = []

    unchanged = 0

    for identifier, reference in REVIEWED.items():

        if identifier not in mapping_index:

            errors.append(
                f"{identifier}: missing mapping row"
            )

            continue

        if reference_count[reference] != 1:

            errors.append(
                f"{identifier}: expected one execution "
                f"for {reference}"
            )

            continue

        execution = execution_index[reference]

        if execution["status"] != "PASSED":

            errors.append(
                f"{identifier}: execution status "
                f"{execution['status']}"
            )

            continue

        row = mapping_index[identifier]

        if (
            row["automation_reference"] == reference
            and row["automation_type"] == "JAVA"
            and row["review_status"] == "VERIFIED"
        ):

            unchanged += 1

            print(f"[EXISTS] {identifier}")

            continue

        if (
            row["review_status"] != "PENDING"
            or row["automation_type"] != "UNMAPPED"
            or row["automation_reference"].strip()
        ):

            errors.append(
                f"{identifier}: existing mapping conflict"
            )

            continue

        changes.append(
            (identifier, reference)
        )

        print(f"[MATCH] {identifier}")
        print(f"        {reference}")

    print()
    print("=" * 90)

    print(f"Reviewed definitions : {len(REVIEWED)}")
    print(f"Existing mappings    : {unchanged}")
    print(f"New mappings         : {len(changes)}")
    print(f"Errors               : {len(errors)}")

    if errors:

        for error in errors:

            print(f"[ERROR] {error}")

        print("No mapping changes applied.")

        return 1

    if not args.apply:

        print("DRY RUN COMPLETED")

        return 0

    original = MAPPING.read_bytes()

    for identifier, reference in changes:

        row = mapping_index[identifier]

        row["automation_type"] = "JAVA"

        row["automation_reference"] = reference

        row["review_status"] = "VERIFIED"

    save_mapping(mappings)

    try:

        subprocess.run(
            [
                sys.executable,
                str(
                    ROOT /
                    "scripts/validate-traceability.py"
                )
            ],
            cwd=ROOT,
            check=True
        )

    except (
        subprocess.CalledProcessError,
        OSError
    ):

        MAPPING.write_bytes(original)

        print(
            "Validation failed. "
            "Original mappings restored."
        )

        return 1

    print()
    print("CONTROLLER AUTOMATION MAPPING PASSED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
