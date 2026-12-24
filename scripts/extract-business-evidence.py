#!/usr/bin/env python3

import csv
import json
import re
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs" / "testing" / "data"

REPORTS = ROOT / "target" / "traceability"

JAVA = ROOT / "src" / "test" / "java" / "qa" / "course"

OUTPUT = REPORTS / "business-evidence-review.txt"

SUMMARY = REPORTS / "business-evidence-summary.json"


CASE_IDS = [
    f"TC-{number:03d}"
    for number in range(34, 41)
]


SOURCES = {
    "SERVICE": JAVA / "service" / "CourseServiceTest.java",

    "POSTGRES_API": (
        JAVA
        / "integration"
        / "CoursePostgresApiIT.java"
    ),

    "API": (
        JAVA
        / "integration"
        / "CourseApiIT.java"
    ),

    "CONTROLLER": (
        JAVA
        / "controller"
        / "CourseControllerTest.java"
    ),
}


KEYWORDS = (
    "duplicate",
    "archive",
    "publish",
    "transition",
    "update",
    "edit",
    "unchanged",
    "occupied",
    "conflict",
    "status",
    "owncode",
    "invalidstate",
)


def read_csv(path):

    if not path.is_file():
        raise ValueError(f"Missing file: {path}")

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        return list(csv.DictReader(stream))


def relevant(name):

    value = name.lower()

    return any(
        keyword in value
        for keyword in KEYWORDS
    )


def extract_methods(source):

    lines = source.splitlines()

    annotations = re.compile(
        r"^\s*@(Test|ParameterizedTest|RepeatedTest)\b"
    )

    declaration = re.compile(
        r"\bvoid\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("
    )

    starts = [
        index
        for index, line in enumerate(lines)
        if annotations.search(line)
    ]

    methods = []

    for position, start in enumerate(starts):

        end = (
            starts[position + 1]
            if position + 1 < len(starts)
            else len(lines)
        )

        block = "\n".join(
            lines[start:end]
        ).strip()

        match = declaration.search(block)

        if not match:
            continue

        method = match.group(1)

        if relevant(method):

            methods.append({
                "method": method,
                "line": start + 1,
                "source": block,
            })

    return methods


def main():

    REPORTS.mkdir(
        parents=True,
        exist_ok=True
    )

    cases = read_csv(
        DATA / "test-cases.csv"
    )

    requirements = read_csv(
        DATA / "requirements.csv"
    )

    mappings = read_csv(
        DATA / "automation-mapping.csv"
    )

    executions = read_csv(
        REPORTS / "executed-tests.csv"
    )

    selected_cases = [
        case
        for case in cases
        if case["test_case_id"] in CASE_IDS
    ]

    selected_ids = {
        case["test_case_id"]
        for case in selected_cases
    }

    if (
        selected_ids != set(CASE_IDS)
        or len(selected_cases) != len(CASE_IDS)
    ):
        raise ValueError(
            "Expected exactly seven business test cases"
        )

    requirement_ids = {
        case["requirement_id"]
        for case in selected_cases
    }

    selected_requirements = [
        row
        for row in requirements
        if row["requirement_id"] in requirement_ids
    ]

    selected_mappings = [
        row
        for row in mappings
        if row["test_case_id"] in CASE_IDS
    ]

    candidates = []

    for execution in executions:

        reference = execution["reference"]

        method = reference.partition("#")[2]

        if not relevant(method):
            continue

        if execution["status"].upper() != "PASSED":
            continue

        candidates.append(execution)

    lines = []

    lines.append("TRUST-QA BUSINESS RULE EVIDENCE REVIEW")
    lines.append("=" * 80)

    lines.append("")
    lines.append("SECTION 1 - BUSINESS REQUIREMENTS")
    lines.append("=" * 80)

    for row in selected_requirements:

        for key, value in row.items():
            lines.append(f"{key}: {value}")

        lines.append("")

    lines.append("SECTION 2 - DESIGNED TEST CASES")
    lines.append("=" * 80)

    for case in sorted(
        selected_cases,
        key=lambda row: row["test_case_id"]
    ):

        for key, value in case.items():
            lines.append(f"{key}: {value}")

        lines.append("-" * 80)

    lines.append("")
    lines.append("SECTION 3 - EXISTING MAPPINGS")
    lines.append("=" * 80)

    for row in selected_mappings:

        lines.append(
            json.dumps(row, ensure_ascii=False)
        )

    lines.append("")
    lines.append("SECTION 4 - PASSING EXECUTION CANDIDATES")
    lines.append("=" * 80)

    for row in sorted(
        candidates,
        key=lambda item: item["reference"]
    ):

        lines.append(row["reference"])

    source_counts = {}

    lines.append("")
    lines.append("SECTION 5 - JAVA ASSERTION REVIEW")
    lines.append("=" * 80)

    for layer, path in SOURCES.items():

        if not path.is_file():
            raise ValueError(
                f"Missing Java source: {path}"
            )

        source = path.read_text(
            encoding="utf-8"
        )

        methods = extract_methods(source)

        source_counts[layer] = len(methods)

        lines.append("")
        lines.append(f"LAYER: {layer}")
        lines.append(f"FILE: {path.relative_to(ROOT)}")
        lines.append("=" * 80)

        for method in methods:

            lines.append("")
            lines.append(
                f"METHOD: {method['method']}"
            )

            lines.append(
                f"SOURCE LINE: {method['line']}"
            )

            lines.append("-" * 80)

            lines.append(method["source"])

            lines.append("")

    lines.append("=" * 80)
    lines.append("END OF BUSINESS EVIDENCE REVIEW")

    OUTPUT.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    result = {
        "business_requirements": len(
            selected_requirements
        ),
        "business_test_cases": len(
            selected_cases
        ),
        "execution_candidates": len(
            candidates
        ),
        "source_method_counts": source_counts,
        "mapping_changes": 0,
        "review_status": "PENDING_ASSERTION_REVIEW",
    }

    SUMMARY.write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8"
    )

    print("=" * 75)
    print("TRUST-QA BUSINESS RULE EVIDENCE EXTRACTION")
    print("=" * 75)

    print(
        f"Business requirements : "
        f"{len(selected_requirements)}"
    )

    print(
        f"Business test cases   : "
        f"{len(selected_cases)}"
    )

    print(
        f"Execution candidates  : "
        f"{len(candidates)}"
    )

    print("-" * 75)

    for layer, count in source_counts.items():

        print(f"{layer:<30}{count:>5} methods")

    print("-" * 75)

    print("Mapping changes       : 0")
    print("Review status         : PENDING_ASSERTION_REVIEW")

    print("=" * 75)

    print(f"Review file: {OUTPUT.relative_to(ROOT)}")
    print(f"Summary    : {SUMMARY.relative_to(ROOT)}")

    print("BUSINESS EVIDENCE EXTRACTION COMPLETED")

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

        print(f"BUSINESS EVIDENCE ERROR: {error}")

        sys.exit(1)
