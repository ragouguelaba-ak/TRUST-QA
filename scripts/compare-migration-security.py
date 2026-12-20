#!/usr/bin/env python3

import json
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

BEFORE = ROOT / "reports/migration/before/security.json"

AFTER = ROOT / "reports/migration/after/security.json"


def load_findings(file):

    if not file.is_file():
        sys.exit(f"Missing report: {file}")

    report = json.loads(
        file.read_text(encoding="utf-8")
    )

    dependencies = report.get("dependencies")

    if not isinstance(dependencies, list) or not dependencies:
        sys.exit(f"Empty or invalid dependency report: {file}")

    findings = {}

    for dependency in dependencies:

        filename = dependency.get(
            "fileName",
            "Unknown"
        )

        for vulnerability in dependency.get(
                "vulnerabilities", []
        ):

            identifier = vulnerability.get("name")

            if not identifier:
                sys.exit(f"Unnamed vulnerability in {file}")

            findings.setdefault(
                identifier,
                set()
            ).add(filename)

    return findings


def display(title, identifiers, findings):

    print(f"\n{title}: {len(identifiers)}")

    for identifier in sorted(identifiers):

        print(f"  {identifier}")

        for dependency in sorted(findings[identifier]):
            print(f"    {dependency}")


def main():

    before = load_findings(BEFORE)

    after = load_findings(AFTER)

    old = set(before)
    new = set(after)

    resolved = old - new
    introduced = new - old
    remaining = old & new

    print("=" * 75)
    print("TRUST-QA SECURITY MIGRATION COMPARISON")
    print("=" * 75)

    print(f"Previous unique findings : {len(old)}")
    print(f"Current unique findings  : {len(new)}")

    display(
        "NO LONGER REPORTED",
        resolved,
        before
    )

    display(
        "NEW FINDINGS",
        introduced,
        after
    )

    display(
        "REMAINING FINDINGS",
        remaining,
        after
    )

    print("=" * 75)

    if old:

        reduction = (
            (len(old) - len(new))
            / len(old)
            * 100
        )

        print(f"Net reduction: {reduction:.2f}%")

    print("=" * 75)

    return 0


if __name__ == "__main__":
    sys.exit(main())