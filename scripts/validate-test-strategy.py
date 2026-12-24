#!/usr/bin/env python3

import re
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DIRECTORY = ROOT / "docs" / "testing"

RESULTS = []


DOCUMENTS = {
    "test-strategy.md": [
        "Testing objectives",
        "Risk-based testing",
        "Test levels",
        "Test types",
        "Test automation strategy",
        "Test environments",
        "Test data management",
        "Entry criteria",
        "Exit criteria",
        "Regression testing strategy",
        "Quality metrics",
        "Residual risks"
    ],

    "risk-register.md": [
        "Likelihood",
        "Impact",
        "Risk matrix",
        "Risk distribution",
        "Risk treatment",
        "Residual risk"
    ],

    "test-design-techniques.md": [
        "Equivalence partitioning",
        "Boundary value analysis",
        "Decision table testing",
        "State transition testing",
        "Error guessing",
        "Exploratory testing",
        "Structural testing"
    ],

    "defect-management.md": [
        "Defect lifecycle",
        "Defect severity",
        "Defect priority",
        "Defect reporting template",
        "Root cause analysis",
        "Confirmation testing",
        "Regression testing",
        "Closure criteria"
    ]
}


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")


def classify(score):

    if score >= 20:
        return "Critical"

    if score >= 12:
        return "High"

    if score >= 6:
        return "Medium"

    return "Low"


def validate_document(filename, required):

    path = DIRECTORY / filename

    print()
    print("-" * 80)
    print(filename)
    print("-" * 80)

    check(
        "File exists",
        path.is_file()
    )

    if not path.is_file():
        return

    content = path.read_text(
        encoding="utf-8"
    )

    check(
        "Document contains substantial content",
        len(content) > 1000
    )

    titles = re.findall(
        r"^# (.+)$",
        content,
        flags=re.MULTILINE
    )

    check(
        "Exactly one primary title",
        len(titles) == 1
    )

    headings = re.findall(
        r"^#{2,3} (.+)$",
        content,
        flags=re.MULTILINE
    )

    check(
        "No duplicate headings",
        len(headings) == len(set(headings))
    )

    for term in required:

        check(
            f"Required section: {term}",
            any(
                term.lower() in heading.lower()
                for heading in headings
            )
        )

    check(
        "Balanced Markdown fences",
        len(
            re.findall(
                r"^```.*$",
                content,
                flags=re.MULTILINE
            )
        ) % 2 == 0
    )

    check(
        "Final newline",
        content.endswith("\n")
    )

    check(
        "No trailing whitespace",
        all(
            line == line.rstrip()
            for line in content.splitlines()
        )
    )

    check(
        "No unresolved merge conflicts",
        not re.search(
            r"^(<<<<<<<|=======|>>>>>>>)",
            content,
            flags=re.MULTILINE
        )
    )

    links = re.findall(
        r"\[[^\]]+\]\(([^)]+)\)",
        content
    )

    for link in sorted(set(links)):

        if link.startswith((
            "https://",
            "http://",
            "#",
            "mailto:"
        )):
            continue

        destination = link.split("#", 1)[0]

        target = (
            path.parent / destination
        ).resolve()

        check(
            f"Local reference: {link}",
            target.is_relative_to(ROOT)
            and target.exists()
        )


def validate_risk_register():

    print()
    print("=" * 80)
    print("RISK REGISTER MATHEMATICAL VALIDATION")
    print("=" * 80)

    path = DIRECTORY / "risk-register.md"

    if not path.is_file():

        check(
            "Risk register available",
            False
        )

        return

    content = path.read_text(
        encoding="utf-8"
    )

    rows = [
        line
        for line in content.splitlines()
        if line.startswith("| RSK-")
    ]

    check(
        "Exactly 15 product risks",
        len(rows) == 15
    )

    identifiers = set()

    distribution = Counter()

    for row in rows:

        columns = [
            value.strip()
            for value in row.strip("|").split("|")
        ]

        if len(columns) != 7:

            check(
                "Risk row column count",
                False
            )

            continue

        identifier = columns[0]

        check(
            f"{identifier} valid identifier",
            bool(
                re.fullmatch(
                    r"RSK-[0-9]{3}",
                    identifier
                )
            )
        )

        check(
            f"{identifier} unique identifier",
            identifier not in identifiers
        )

        identifiers.add(identifier)

        try:

            likelihood = int(columns[2])

            impact = int(columns[3])

            score = int(columns[4])

        except ValueError:

            check(
                f"{identifier} numeric values",
                False
            )

            continue

        category = columns[5]

        check(
            f"{identifier} likelihood range",
            1 <= likelihood <= 5
        )

        check(
            f"{identifier} impact range",
            1 <= impact <= 5
        )

        calculated = likelihood * impact

        check(
            f"{identifier} calculated risk score",
            score == calculated
        )

        check(
            f"{identifier} risk classification",
            category == classify(calculated)
        )

        check(
            f"{identifier} verification approach",
            bool(columns[6])
        )

        distribution[classify(calculated)] += 1

    expected_ids = {
        f"RSK-{number:03d}"
        for number in range(1, 16)
    }

    check(
        "Complete risk identifier inventory",
        identifiers == expected_ids
    )

    expected = {
        "Critical": 2,
        "High": 10,
        "Medium": 2,
        "Low": 1
    }

    print()
    print("Risk distribution")

    for category, count in expected.items():

        check(
            f"{category} risks: {distribution[category]}",
            distribution[category] == count
        )

        declared = (
            f"| {category} | {count} |"
        )

        check(
            f"{category} documented count",
            declared in content
        )


def main():

    print("=" * 80)
    print("TRUST-QA TEST STRATEGY VALIDATION")
    print("=" * 80)

    for filename, requirements in DOCUMENTS.items():

        validate_document(
            filename,
            requirements
        )

    validate_risk_register()

    total = len(RESULTS)

    passed = sum(RESULTS)

    failed = total - passed

    print()
    print("=" * 80)
    print("TEST STRATEGY VALIDATION SUMMARY")
    print("=" * 80)

    print(f"Documents expected : {len(DOCUMENTS)}")
    print(f"Total checks       : {total}")
    print(f"Passed             : {passed}")
    print(f"Failed             : {failed}")

    print("=" * 80)

    if failed:

        print("TEST STRATEGY VALIDATION FAILED")

        return 1

    print("TEST STRATEGY VALIDATION PASSED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
