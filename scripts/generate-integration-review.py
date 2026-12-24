#!/usr/bin/env python3

import csv
import sys

from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs" / "testing" / "data"

REPORTS = ROOT / "target" / "traceability"

OUTPUT = REPORTS / "integration-mapping-review.md"


def read_csv(path):

    if not path.is_file():
        raise ValueError(f"Missing file: {path}")

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        return list(csv.DictReader(stream))


def clean(value):

    return (
        str(value or "")
        .replace("|", "\\|")
        .replace("\n", " ")
        .replace("\r", " ")
        .strip()
    )


def index_rows(rows, key):

    result = {}

    for row in rows:

        identifier = row[key].strip()

        if not identifier:
            raise ValueError(f"Empty identifier: {key}")

        if identifier in result:
            raise ValueError(
                f"Duplicate identifier: {identifier}"
            )

        result[identifier] = row

    return result


def main():

    requirements = index_rows(
        read_csv(DATA / "requirements.csv"),
        "requirement_id"
    )

    cases = index_rows(
        read_csv(DATA / "test-cases.csv"),
        "test_case_id"
    )

    mappings = index_rows(
        read_csv(DATA / "automation-mapping.csv"),
        "test_case_id"
    )

    evidence = read_csv(
        REPORTS / "integration-evidence.csv"
    )

    if not evidence:
        raise ValueError("Integration evidence is empty")

    if set(cases) != set(mappings):
        raise ValueError(
            "Test case and mapping identifiers differ"
        )

    pending = []

    primary_references = defaultdict(list)

    for case_id, case in cases.items():

        mapping = mappings[case_id]

        requirement_id = case["requirement_id"]

        if requirement_id not in requirements:
            raise ValueError(
                f"Unknown requirement: {requirement_id}"
            )

        if (
            mapping["review_status"] != "VERIFIED"
            or mapping["automation_type"] == "UNMAPPED"
        ):
            pending.append(case)

        elif mapping["automation_type"] == "JAVA":

            primary_references[
                mapping["automation_reference"]
            ].append(case_id)

    layers = defaultdict(list)

    for row in evidence:

        if row["status"] != "PASSED":
            raise ValueError(
                f"Unsuccessful test: {row['reference']}"
            )

        layers[row["layer"]].append(row)

    lines = [
        "# TRUST-QA Integration Mapping Review",
        "",
        "## Review summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Documented test cases | {len(cases)} |",
        f"| Pending review | {len(pending)} |",
        f"| Available executions | {len(evidence)} |",
        "",
        "## Outstanding test cases",
        "",
    ]

    for case in sorted(
        pending,
        key=lambda row: row["test_case_id"]
    ):

        requirement = requirements[
            case["requirement_id"]
        ]

        lines.extend([
            (
                f"### {case['test_case_id']} — "
                f"{clean(case['title'])}"
            ),
            "",
            "| Attribute | Description |",
            "|---|---|",
            (
                "| Requirement | "
                f"{case['requirement_id']} |"
            ),
            (
                "| Requirement description | "
                f"{clean(requirement['description'])} |"
            ),
            (
                "| Priority | "
                f"{clean(requirement['priority'])} |"
            ),
            (
                "| Risk | "
                f"{clean(requirement['risk_id'])} |"
            ),
            (
                "| Technique | "
                f"{clean(case['technique'])} |"
            ),
            (
                "| Precondition | "
                f"{clean(case['precondition'])} |"
            ),
            (
                "| Action | "
                f"{clean(case['action'])} |"
            ),
            (
                "| Expected result | "
                f"{clean(case['expected_result'])} |"
            ),
            "",
        ])

    lines.extend([
        "## Available automation evidence",
        "",
    ])

    for layer in sorted(layers):

        rows = layers[layer]

        lines.extend([
            f"### {layer}",
            "",
            f"Java source: `{rows[0]['source']}`",
            "",
            "| Execution | Status | Existing primary cases |",
            "|---|---|---|",
        ])

        for row in sorted(
            rows,
            key=lambda item: item["reference"]
        ):

            reference = row["reference"]

            assigned = ", ".join(
                primary_references.get(reference, [])
            )

            lines.append(
                f"| `{clean(reference)}` "
                f"| {row['status']} "
                f"| {assigned or 'Unassigned'} |"
            )

        lines.append("")

    lines.extend([
        "## Review criteria",
        "",
        "- Confirm the test preconditions.",
        "- Confirm the input data.",
        "- Inspect the assertions.",
        "- Confirm parameterized invocation values.",
        "- Check negative and boundary conditions.",
        "- Identify any missing persistence assertions.",
        "- Record the evidence scope.",
        "- Keep unsupported mappings pending.",
        "",
    ])

    OUTPUT.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    print("=" * 75)
    print("TRUST-QA INTEGRATION MAPPING REVIEW")
    print("=" * 75)

    print(f"Requirements          : {len(requirements)}")
    print(f"Documented test cases : {len(cases)}")
    print(f"Pending review        : {len(pending)}")
    print(f"Available executions  : {len(evidence)}")

    print("-" * 75)

    for layer in sorted(layers):
        print(f"{layer:<30} {len(layers[layer]):>5}")

    print("-" * 75)

    print(f"Report: {OUTPUT.relative_to(ROOT)}")

    print("MAPPING REVIEW REPORT GENERATED")

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"MAPPING REVIEW FAILED: {error}")
        sys.exit(1)
