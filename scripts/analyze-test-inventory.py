#!/usr/bin/env python3

import csv
import json
import sys

from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "target/traceability"

SOURCE = OUTPUT / "executed-tests.csv"


def main():

    if not SOURCE.is_file():

        raise SystemExit(
            "Execution inventory missing. "
            "Run python3 scripts/generate-traceability.py"
        )

    with SOURCE.open(
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required = {
            "engine",
            "class",
            "test",
            "reference",
            "status"
        }

        if not required.issubset(
            set(reader.fieldnames or [])
        ):

            raise SystemExit(
                "Unexpected execution inventory format"
            )

        rows = list(reader)

    classes = defaultdict(list)

    references = Counter()

    statuses = Counter()

    engines = Counter()

    for row in rows:

        classes[row["class"]].append(row)

        references[row["reference"]] += 1

        statuses[row["status"]] += 1

        engines[row["engine"]] += 1

    duplicates = {
        name: count
        for name, count in references.items()
        if count > 1
    }

    print("=" * 90)
    print("TRUST-QA AUTOMATED TEST INVENTORY ANALYSIS")
    print("=" * 90)

    print(
        f"{'Test class':<60}"
        f"{'Records':>10}"
        f"{'Passed':>10}"
        f"{'Other':>10}"
    )

    print("-" * 90)

    inventory = []

    lines = [
        "# TRUST-QA Automated Test Inventory",
        "",
        "## Execution summary",
        "",
        "| Test class | Records | Passed | Other |",
        "|---|---:|---:|---:|"
    ]

    for classname in sorted(classes):

        tests = classes[classname]

        passed = sum(
            row["status"] == "PASSED"
            for row in tests
        )

        other = len(tests) - passed

        print(
            f"{classname:<60}"
            f"{len(tests):>10}"
            f"{passed:>10}"
            f"{other:>10}"
        )

        inventory.append({
            "class": classname,
            "records": len(tests),
            "passed": passed,
            "other": other
        })

        lines.append(
            f"| {classname} "
            f"| {len(tests)} "
            f"| {passed} "
            f"| {other} |"
        )

    print("=" * 90)

    print(f"Test classes          : {len(classes)}")
    print(f"Execution records     : {len(rows)}")
    print(f"Unique references     : {len(references)}")
    print(f"Duplicate references  : {len(duplicates)}")
    print(f"Surefire              : {engines['surefire']}")
    print(f"Failsafe              : {engines['failsafe']}")
    print(f"Passed                : {statuses['PASSED']}")
    print(f"Failed                : {statuses['FAILED']}")
    print(f"Errors                : {statuses['ERROR']}")
    print(f"Skipped               : {statuses['SKIPPED']}")

    print("=" * 90)

    lines.extend([
        "",
        "## Exact execution references",
        ""
    ])

    for classname in sorted(classes):

        lines.append(f"### {classname}")
        lines.append("")

        for row in classes[classname]:

            lines.append(
                f"- `{row['reference']}` "
                f"— {row['status']}"
            )

        lines.append("")

    report = {
        "total_classes": len(classes),
        "execution_records": len(rows),
        "unique_references": len(references),
        "duplicate_references": duplicates,
        "engines": dict(engines),
        "statuses": dict(statuses),
        "classes": inventory
    }

    (OUTPUT / "inventory-analysis.json").write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8"
    )

    (OUTPUT / "automation-inventory.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    with (
        OUTPUT / "automation-references.txt"
    ).open("w", encoding="utf-8") as file:

        for classname in sorted(classes):

            file.write("=" * 80 + "\n")

            file.write(classname + "\n")

            file.write("=" * 80 + "\n")

            for row in classes[classname]:

                file.write(
                    row["reference"] + "\n"
                )

            file.write("\n")

    if duplicates:

        print("[REVIEW] Duplicate execution references")

        for name, count in duplicates.items():

            print(f"  {count} | {name}")

    print()
    print(f"Reports generated in: {OUTPUT}")

    if not rows:

        print("EMPTY EXECUTION INVENTORY")

        return 1

    if statuses["PASSED"] != len(rows):

        print("EXECUTION INVENTORY CONTAINS NON-PASSING TESTS")

        return 1

    print("TEST INVENTORY ANALYSIS PASSED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
