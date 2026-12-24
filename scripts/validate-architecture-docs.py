#!/usr/bin/env python3

import re
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DIRECTORY = ROOT / "docs" / "architecture"

RESULTS = []

DOCUMENTS = {
    "system-architecture.md": {
        "diagrams": 3,
        "terms": [
            "CourseController",
            "CourseService",
            "CourseRepository",
            "GlobalExceptionHandler",
            "CourseStatus"
        ]
    },

    "test-architecture.md": {
        "diagrams": 4,
        "terms": [
            "JUnit",
            "Mockito",
            "MockMvc",
            "REST Assured",
            "PostgreSQL",
            "Mutation"
        ]
    },

    "database-architecture.md": {
        "diagrams": 5,
        "terms": [
            "PostgreSQL",
            "Flyway",
            "Testcontainers",
            "V1",
            "V2",
            "V3"
        ]
    },

    "release-architecture.md": {
        "diagrams": 3,
        "terms": [
            "Sigstore",
            "SBOM",
            "GitHub",
            "provenance",
            "v0.3.0"
        ]
    },

    "sequence-diagrams.md": {
        "diagrams": 8,
        "terms": [
            "sequenceDiagram",
            "CourseController",
            "CourseService",
            "PostgreSQL",
            "rollback"
        ]
    }
}


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")


def validate_links(path, content):

    links = re.findall(
        r"(?<!!)\[[^\]]+\]\(([^)]+)\)",
        content
    )

    local_links = set()

    for link in links:

        if link.startswith((
            "https://",
            "http://",
            "#",
            "mailto:"
        )):
            continue

        destination = link.split("#", 1)[0]

        if destination:
            local_links.add(destination)

    check(
        "Contains local references",
        len(local_links) > 0
    )

    for link in sorted(local_links):

        target = (
            path.parent / link
        ).resolve()

        valid = (
            target.is_relative_to(ROOT)
            and target.exists()
        )

        check(
            f"Reference: {link}",
            valid
        )


def validate_document(filename, requirements):

    path = DIRECTORY / filename

    print()
    print("=" * 80)
    print(filename)
    print("=" * 80)

    check(
        "Document exists",
        path.is_file()
    )

    if not path.is_file():
        return

    content = path.read_text(
        encoding="utf-8"
    )

    check(
        "Document is not empty",
        len(content.strip()) > 500
    )

    titles = re.findall(
        r"^# (.+)$",
        content,
        flags=re.MULTILINE
    )

    check(
        "Exactly one primary heading",
        len(titles) == 1
    )

    headings = re.findall(
        r"^## (.+)$",
        content,
        flags=re.MULTILINE
    )

    check(
        "Multiple architecture sections",
        len(headings) >= 5
    )

    check(
        "No duplicate section headings",
        len(headings) == len(set(headings))
    )

    fences = re.findall(
        r"^```.*$",
        content,
        flags=re.MULTILINE
    )

    check(
        "Balanced code fences",
        len(fences) % 2 == 0
    )

    diagrams = re.findall(
        r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$",
        content,
        flags=re.MULTILINE | re.DOTALL
    )

    check(
        "Required Mermaid diagram count",
        len(diagrams) >= requirements["diagrams"]
    )

    for index, diagram in enumerate(
        diagrams,
        start=1
    ):

        valid = diagram.strip().startswith((
            "flowchart ",
            "sequenceDiagram",
            "erDiagram",
            "classDiagram",
            "stateDiagram"
        ))

        check(
            f"Diagram {index} declaration",
            valid
        )

    check(
        "No unresolved merge conflicts",
        not re.search(
            r"^(<<<<<<<|=======|>>>>>>>)",
            content,
            flags=re.MULTILINE
        )
    )

    check(
        "No trailing whitespace",
        all(
            line == line.rstrip()
            for line in content.splitlines()
        )
    )

    check(
        "Final newline present",
        content.endswith("\n")
    )

    for term in requirements["terms"]:

        check(
            f"Required content: {term}",
            term.lower() in content.lower()
        )

    validate_links(path, content)


def main():

    print("=" * 80)
    print("TRUST-QA ARCHITECTURE DOCUMENTATION VALIDATION")
    print("=" * 80)

    for filename, requirements in DOCUMENTS.items():

        validate_document(
            filename,
            requirements
        )

    passed = sum(RESULTS)

    failed = len(RESULTS) - passed

    diagrams = sum(
        (
            DIRECTORY / filename
        ).read_text(
            encoding="utf-8"
        ).count("```mermaid")
        for filename in DOCUMENTS
        if (DIRECTORY / filename).is_file()
    )

    print()
    print("=" * 80)
    print("ARCHITECTURE DOCUMENTATION SUMMARY")
    print("=" * 80)

    print(f"Documents expected : {len(DOCUMENTS)}")
    print(f"Mermaid diagrams   : {diagrams}")
    print(f"Total checks       : {len(RESULTS)}")
    print(f"Passed             : {passed}")
    print(f"Failed             : {failed}")

    print("=" * 80)

    if failed:

        print(
            "ARCHITECTURE DOCUMENTATION VALIDATION FAILED"
        )

        return 1

    print(
        "ARCHITECTURE DOCUMENTATION VALIDATION PASSED"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
