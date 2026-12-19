#!/usr/bin/env python3

import sys
import xml.etree.ElementTree as ET

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT = ROOT / "target" / "pit-reports" / "mutations.xml"

MUTATION_THRESHOLD = 90.0


def load_mutations():

    if not REPORT.is_file():
        sys.exit(
            f"Mutation report not found: {REPORT}\n"
            "Run Maven PIT mutation testing first."
        )

    try:
        root = ET.parse(REPORT).getroot()

    except (OSError, ET.ParseError) as error:
        sys.exit(f"Cannot read mutation report: {error}")

    mutations = root.findall("mutation")

    if not mutations:
        sys.exit("No mutations found in PIT report.")

    if any(not mutation.get("status") for mutation in mutations):
        sys.exit("Invalid mutation report: missing status.")

    return mutations


def percentage(value, total):

    return value / total * 100 if total else 0.0


def main():

    mutations = load_mutations()

    statuses = Counter()
    classes = {}

    for mutation in mutations:

        status = mutation.get("status")

        class_name = mutation.findtext(
            "mutatedClass",
            "Unknown"
        )

        statuses[status] += 1

        if class_name not in classes:
            classes[class_name] = Counter()

        classes[class_name][status] += 1

    total = len(mutations)

    killed = statuses["KILLED"]
    survived = statuses["SURVIVED"]
    uncovered = statuses["NO_COVERAGE"]
    timed_out = statuses["TIMED_OUT"]

    score = percentage(killed, total)

    print("=" * 95)
    print("TRUST-QA MUTATION TESTING REPORT")
    print("=" * 95)

    print(
        f"{'Class':<45}"
        f"{'Total':>10}"
        f"{'Killed':>10}"
        f"{'Survived':>12}"
        f"{'Score':>12}"
    )

    print("-" * 95)

    for class_name, counts in sorted(classes.items()):

        class_total = sum(counts.values())

        class_score = percentage(
            counts["KILLED"],
            class_total
        )

        print(
            f"{class_name:<45}"
            f"{class_total:>10}"
            f"{counts['KILLED']:>10}"
            f"{counts['SURVIVED']:>12}"
            f"{class_score:>11.2f}%"
        )

    print("=" * 95)

    print(f"Mutated classes      : {len(classes)}")
    print(f"Generated mutations  : {total}")
    print(f"Killed mutations     : {killed}")
    print(f"Survived mutations   : {survived}")
    print(f"No coverage          : {uncovered}")
    print(f"Timed out            : {timed_out}")
    print(f"Mutation kill rate   : {score:.2f}%")
    print(f"Required threshold   : {MUTATION_THRESHOLD:.2f}%")

    unexpected = set(statuses) - {
        "KILLED",
        "SURVIVED",
        "NO_COVERAGE"
    }

    if unexpected:

        print("\nAdditional mutation statuses")

        for status in sorted(unexpected):
            print(f"  {status}: {statuses[status]}")

    if killed != total:

        print("\nMUTATIONS REQUIRING REVIEW")
        print("-" * 95)

        for mutation in mutations:

            if mutation.get("status") == "KILLED":
                continue

            print(
                f"Status      : {mutation.get('status')}"
            )

            print(
                f"Class       : "
                f"{mutation.findtext('mutatedClass')}"
            )

            print(
                f"Method      : "
                f"{mutation.findtext('mutatedMethod')}"
            )

            print(
                f"Line        : "
                f"{mutation.findtext('lineNumber')}"
            )

            print(
                f"Description : "
                f"{mutation.findtext('description')}"
            )

            print("-" * 95)

    print("=" * 95)

    if score < MUTATION_THRESHOLD or unexpected:

        print("STATUS: MUTATION QUALITY GATE FAILED")
        print("=" * 95)

        return 1

    print("STATUS: MUTATION QUALITY GATE PASSED")
    print("=" * 95)

    return 0


if __name__ == "__main__":
    sys.exit(main())