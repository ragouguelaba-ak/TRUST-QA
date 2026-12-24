#!/usr/bin/env python3

import argparse
import csv
import io
import os
import re
import subprocess
import sys
import tempfile

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs/testing/data"

OUTPUT = ROOT / "target/traceability"

MAPPING = DATA / "automation-mapping.csv"

EXECUTIONS = OUTPUT / "executed-tests.csv"

CLASS = "qa.course.controller.CourseValidationTest"


REVIEWED = {
    "TC-045": "concurrentUpdate",
    "TC-046": "duplicateAtFlush"
}


def read_csv(path):

    with path.open(
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)


def method_matches(name, method):

    pattern = (
        re.escape(method)
        + r"(?:\(\))?"
    )

    return re.fullmatch(
        pattern,
        name
    ) is not None


def save_mapping(rows):

    fields = [
        "test_case_id",
        "automation_type",
        "automation_reference",
        "review_status"
    ]

    buffer = io.StringIO()

    writer = csv.DictWriter(
        buffer,
        fieldnames=fields,
        lineterminator="\n"
    )

    writer.writeheader()

    writer.writerows(rows)

    temporary = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA,
            delete=False
        ) as file:

            temporary = Path(file.name)

            file.write(buffer.getvalue())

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

    mappings = read_csv(MAPPING)

    executions = read_csv(EXECUTIONS)

    mapping_index = {
        row["test_case_id"]: row
        for row in mappings
    }

    if len(mapping_index) != len(mappings):

        raise SystemExit(
            "Duplicate mapping identifiers"
        )

    changes = []

    errors = []

    print("=" * 80)
    print("TRUST-QA REVIEWED AUTOMATION MAPPING")
    print("=" * 80)

    print(
        "Mode:",
        "APPLY" if args.apply else "DRY RUN"
    )

    print()

    for case_id, method in REVIEWED.items():

        if case_id not in mapping_index:

            errors.append(
                f"{case_id}: missing mapping row"
            )

            continue

        matches = [
            row
            for row in executions
            if row["class"] == CLASS
            and method_matches(
                row["test"],
                method
            )
        ]

        if len(matches) != 1:

            errors.append(
                f"{case_id}: expected one execution "
                f"for {method}, found {len(matches)}"
            )

            continue

        execution = matches[0]

        if execution["status"] != "PASSED":

            errors.append(
                f"{case_id}: execution is not passing"
            )

            continue

        row = mapping_index[case_id]

        reference = execution["reference"]

        if (
            row["review_status"] == "VERIFIED"
            and row["automation_reference"] == reference
            and row["automation_type"] == "JAVA"
        ):

            print(f"[EXISTS] {case_id}")

            continue

        if (
            row["automation_reference"].strip()
            or row["automation_type"] != "UNMAPPED"
            or row["review_status"] != "PENDING"
        ):

            errors.append(
                f"{case_id}: existing mapping requires review"
            )

            continue

        changes.append(
            (case_id, reference)
        )

        print(f"[MATCH] {case_id}")
        print(f"        {reference}")
        print()

    if errors:

        for error in errors:

            print(f"[ERROR] {error}")

        print("No mapping changes applied.")

        return 1

    if args.apply and changes:

        original = MAPPING.read_bytes()

        for case_id, reference in changes:

            row = mapping_index[case_id]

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

        except subprocess.CalledProcessError:

            MAPPING.write_bytes(original)

            print(
                "Validation failed. "
                "Original mappings restored."
            )

            return 1

    print("=" * 80)

    print(f"Reviewed definitions : {len(REVIEWED)}")
    print(f"New mappings         : {len(changes)}")

    if args.apply:

        print("REVIEWED AUTOMATION MAPPING COMPLETED")

    else:

        print("DRY RUN COMPLETED")
        print("No files modified.")

    return 0


if __name__ == "__main__":

    sys.exit(main())
