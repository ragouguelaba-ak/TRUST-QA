#!/usr/bin/env python3

import re
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

README = ROOT / "README.md"

RESULTS = []


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")


def main():

    print("=" * 75)
    print("TRUST-QA README QUALITY VALIDATION")
    print("=" * 75)

    if not README.is_file():

        print("[FAIL] README.md missing")

        return 1

    content = README.read_text(
        encoding="utf-8"
    )

    check(
        "Project title",
        content.startswith("# TRUST-QA")
    )

    check(
        "README contains substantial documentation",
        len(content.splitlines()) >= 150
    )

    headings = [
        "Overview",
        "Engineering highlights",
        "Release evidence",
        "Architecture",
        "Technology stack",
        "Test architecture",
        "Automated testing strategy",
        "Performance engineering",
        "Quality gates",
        "CI/CD pipeline",
        "GitHub Actions workflows",
        "Getting started",
        "Generated test reports",
        "Software supply-chain security",
        "Official release",
        "Documentation",
        "Engineering roadmap",
        "Author"
    ]

    print()
    print("Documentation sections")
    print("-" * 75)

    for heading in headings:

        check(
            heading,
            f"## {heading}" in content
        )

    sections = re.findall(
        r"^## (.+)$",
        content,
        flags=re.MULTILINE
    )

    duplicates = [
        name
        for name, count in Counter(sections).items()
        if count > 1
    ]

    check(
        "No duplicate major headings",
        not duplicates
    )

    if duplicates:

        for name in duplicates:
            print(f"       Duplicate: {name}")

    print()
    print("Markdown integrity")
    print("-" * 75)

    fences = re.findall(
        r"^```.*$",
        content,
        flags=re.MULTILINE
    )

    check(
        "Balanced Markdown code fences",
        len(fences) % 2 == 0
    )

    check(
        "Architecture diagrams included",
        content.count("```mermaid") >= 3
    )

    check(
        "No unresolved merge conflicts",
        not re.search(
            r"^(<<<<<<<|=======|>>>>>>>)",
            content,
            flags=re.MULTILINE
        )
    )

    print()
    print("Release evidence")
    print("-" * 75)

    required_metrics = [
        "218",
        "97.56%",
        "88.46%",
        "100%",
        "39/39",
        "33/33",
        "5/5"
    ]

    for metric in required_metrics:

        check(
            f"Recorded metric {metric}",
            metric in content
        )

    check(
        "Official release documented",
        "releases/tag/v0.3.0" in content
    )

    check(
        "Approved release commit documented",
        "6934d471582b22147be3c58469cc0e143469e8a4"
        in content
    )

    print()
    print("Workflow references")
    print("-" * 75)

    workflows = [
        "tests.yml",
        "security.yml",
        "sbom.yml",
        "concurrency.yml",
        "signing-rehearsal.yml",
        "release.yml"
    ]

    for workflow in workflows:

        path = ROOT / ".github/workflows" / workflow

        check(
            workflow,
            path.is_file()
            and f".github/workflows/{workflow}" in content
        )

    print()
    print("Local documentation links")
    print("-" * 75)

    links = re.findall(
        r"(?<!!)\[[^\]]+\]\(([^)]+)\)",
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

        target = link.split("#", 1)[0]

        if not target:
            continue

        check(
            target,
            (ROOT / target).is_file()
        )

    passed = sum(RESULTS)

    failed = len(RESULTS) - passed

    print()
    print("=" * 75)
    print(f"Total checks : {len(RESULTS)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print("=" * 75)

    if failed:

        print("README QUALITY VALIDATION FAILED")

        return 1

    print("README QUALITY VALIDATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())
