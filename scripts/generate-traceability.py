#!/usr/bin/env python3

import csv
import json
import sys
import xml.etree.ElementTree as ET

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "docs/testing/data"

OUTPUT = ROOT / "target/traceability"

OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)


def read_csv(filename):

    with (DATA / filename).open(
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def write_csv(filename, rows, fields):

    with (OUTPUT / filename).open(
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


def discover_tests():

    tests = []

    directories = {
        "surefire": ROOT / "target/surefire-reports",
        "failsafe": ROOT / "target/failsafe-reports"
    }

    for engine, directory in directories.items():

        for report in sorted(
            directory.glob("TEST-*.xml")
        ):

            root = ET.parse(report).getroot()

            for case in root.iter("testcase"):

                classname = case.get(
                    "classname", ""
                )

                name = case.get("name", "")

                if case.find("failure") is not None:
                    status = "FAILED"

                elif case.find("error") is not None:
                    status = "ERROR"

                elif case.find("skipped") is not None:
                    status = "SKIPPED"

                else:
                    status = "PASSED"

                tests.append({
                    "engine": engine,
                    "class": classname,
                    "test": name,
                    "reference": f"{classname}#{name}",
                    "status": status,
                    "duration_seconds": case.get(
                        "time", "0"
                    ),
                    "report": report.name
                })

    return tests


def percentage(value, total):

    if total == 0:
        return 0.0

    return round(
        value / total * 100,
        2
    )


def main():

    requirements = read_csv(
        "requirements.csv"
    )

    cases = read_csv(
        "test-cases.csv"
    )

    mappings = read_csv(
        "automation-mapping.csv"
    )

    tests = discover_tests()

    if not tests:

        raise SystemExit(
            "No test reports found. "
            "Run mvn clean verify first."
        )

    requirements_by_id = {
        row["requirement_id"]: row
        for row in requirements
    }

    mappings_by_case = {
        row["test_case_id"]: row
        for row in mappings
    }

    execution_index = {}

    for test in tests:

        execution_index.setdefault(
            test["reference"], []
        ).append(test["status"])

    matrix = []

    unmapped = []

    covered_requirements = set()

    automated_requirements = set()

    automated_cases = set()

    passed_cases = set()

    for case in cases:

        case_id = case["test_case_id"]

        requirement_id = case["requirement_id"]

        requirement = requirements_by_id[
            requirement_id
        ]

        mapping = mappings_by_case.get(
            case_id, {}
        )

        covered_requirements.add(
            requirement_id
        )

        reference = mapping.get(
            "automation_reference", ""
        ).strip()

        reviewed = (
            mapping.get("review_status")
            == "VERIFIED"
        )

        automation_type = mapping.get(
            "automation_type",
            "UNMAPPED"
        )

        status = "UNMAPPED"

        if (
            reviewed
            and reference
            and automation_type == "JAVA"
        ):

            executions = execution_index.get(
                reference, []
            )

            if executions:

                automated_cases.add(case_id)

                automated_requirements.add(
                    requirement_id
                )

                if all(
                    item == "PASSED"
                    for item in executions
                ):

                    status = "PASSED"
                    passed_cases.add(case_id)

                elif "FAILED" in executions:
                    status = "FAILED"

                elif "ERROR" in executions:
                    status = "ERROR"

                else:
                    status = "SKIPPED"

            else:
                status = "NO_EXECUTION_EVIDENCE"

        elif reviewed and reference:

            status = "EXTERNAL_EVIDENCE_REQUIRED"

        else:

            unmapped.append(case)

        matrix.append({
            "requirement_id": requirement_id,
            "category": requirement["category"],
            "priority": requirement["priority"],
            "risk_id": requirement["risk_id"],
            "test_case_id": case_id,
            "title": case["title"],
            "technique": case["technique"],
            "automation_type": automation_type,
            "automation_reference": reference,
            "execution_status": status
        })

    write_csv(
        "executed-tests.csv",
        tests,
        [
            "engine",
            "class",
            "test",
            "reference",
            "status",
            "duration_seconds",
            "report"
        ]
    )

    write_csv(
        "requirements-traceability.csv",
        matrix,
        [
            "requirement_id",
            "category",
            "priority",
            "risk_id",
            "test_case_id",
            "title",
            "technique",
            "automation_type",
            "automation_reference",
            "execution_status"
        ]
    )

    write_csv(
        "unmapped-test-cases.csv",
        unmapped,
        [
            "test_case_id",
            "requirement_id",
            "title",
            "technique",
            "precondition",
            "action",
            "expected_result"
        ]
    )

    uncovered = sorted(
        set(requirements_by_id)
        - covered_requirements
    )

    execution_counts = Counter(
        test["status"]
        for test in tests
    )

    engine_counts = Counter(
        test["engine"]
        for test in tests
    )

    summary = {
        "requirements": len(requirements),
        "designed_cases": len(cases),
        "requirements_with_cases": len(
            covered_requirements
        ),
        "requirements_without_cases": uncovered,
        "design_coverage_percent": percentage(
            len(covered_requirements),
            len(requirements)
        ),
        "java_execution_records": len(tests),
        "execution_status": dict(execution_counts),
        "execution_engines": dict(engine_counts),
        "reviewed_java_cases_with_evidence": len(
            automated_cases
        ),
        "reviewed_java_requirements_with_evidence": len(
            automated_requirements
        ),
        "java_mapping_evidence_percent": percentage(
            len(automated_cases),
            len(cases)
        ),
        "mapped_cases_passed": len(passed_cases),
        "unmapped_cases": len(unmapped)
    }

    (OUTPUT / "traceability-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    lines = [
        "# TRUST-QA Requirements Traceability Matrix",
        "",
        "## Summary",
        "",
        f"- Requirements {len(requirements)}",
        f"- Designed test cases {len(cases)}",
        f"- Java execution records {len(tests)}",
        f"- Design coverage {summary['design_coverage_percent']}%",
        f"- Reviewed Java cases with evidence {len(automated_cases)}",
        f"- Unmapped cases {len(unmapped)}",
        "",
        "## Traceability",
        "",
        "| Requirement | Risk | Case | Scenario | Evidence |",
        "|---|---|---|---|---|"
    ]

    for row in matrix:

        title = row["title"].replace(
            "|", "\\|"
        )

        lines.append(
            f"| {row['requirement_id']} "
            f"| {row['risk_id']} "
            f"| {row['test_case_id']} "
            f"| {title} "
            f"| {row['execution_status']} |"
        )

    (OUTPUT / "requirements-traceability.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    print("=" * 75)
    print("TRUST-QA REQUIREMENTS TRACEABILITY")
    print("=" * 75)

    print(f"Requirements             : {len(requirements)}")
    print(f"Designed test cases      : {len(cases)}")
    print(f"Surefire records         : {engine_counts['surefire']}")
    print(f"Failsafe records         : {engine_counts['failsafe']}")
    print(f"Java execution records   : {len(tests)}")
    print(f"Passed execution records : {execution_counts['PASSED']}")
    print(f"Uncovered requirements   : {len(uncovered)}")
    print(f"Unmapped test cases      : {len(unmapped)}")

    print(
        "Design coverage          : "
        f"{summary['design_coverage_percent']:.2f}%"
    )

    print(
        "Java mapping evidence    : "
        f"{summary['java_mapping_evidence_percent']:.2f}%"
    )

    print("=" * 75)

    print(f"Reports: {OUTPUT}")

    if uncovered:

        print("REQUIREMENTS DESIGN COVERAGE FAILED")

        return 1

    print("TRACEABILITY REPORT GENERATED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
