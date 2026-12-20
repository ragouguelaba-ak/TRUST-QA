#!/usr/bin/env python3

import argparse
import json
import sys
import xml.etree.ElementTree as ET

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORTS = {
    "surefire": ROOT / "target" / "surefire-reports",
    "failsafe": ROOT / "target" / "failsafe-reports"
}


def collect_tests():

    inventory = []

    for suite, directory in REPORTS.items():

        files = sorted(directory.glob("TEST-*.xml"))

        if not files:
            sys.exit(f"No test reports found in {directory}")

        for file in files:

            try:
                root = ET.parse(file).getroot()

            except (ET.ParseError, OSError) as error:
                sys.exit(f"Cannot read {file}: {error}")

            for test in root.iter("testcase"):

                status = "PASSED"

                if test.find("failure") is not None:
                    status = "FAILED"

                elif test.find("error") is not None:
                    status = "ERROR"

                elif test.find("skipped") is not None:
                    status = "SKIPPED"

                inventory.append({
                    "suite": suite,
                    "class": test.get("classname", ""),
                    "name": test.get("name", ""),
                    "status": status
                })

    if not inventory:
        sys.exit("Empty test inventory")

    return inventory


def identity(test):

    return (
        test["suite"],
        test["class"],
        test["name"]
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        required=True,
        type=Path
    )

    parser.add_argument(
        "--baseline",
        type=Path
    )

    args = parser.parse_args()

    current = collect_tests()

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    args.output.write_text(
        json.dumps(current, indent=2),
        encoding="utf-8"
    )

    print("=" * 70)
    print("TRUST-QA TEST INVENTORY")
    print("=" * 70)

    suites = Counter(
        test["suite"] for test in current
    )

    statuses = Counter(
        test["status"] for test in current
    )

    for suite, count in sorted(suites.items()):
        print(f"{suite:<20} {count}")

    print("-" * 70)

    for status, count in sorted(statuses.items()):
        print(f"{status:<20} {count}")

    print(f"{'TOTAL':<20} {len(current)}")

    failed = any(
        test["status"] != "PASSED"
        for test in current
    )

    if args.baseline:

        previous = json.loads(
            args.baseline.read_text(encoding="utf-8")
        )

        if not previous:
            sys.exit("Empty baseline inventory")

        old_tests = Counter(
            identity(test) for test in previous
        )

        new_tests = Counter(
            identity(test) for test in current
        )

        missing = old_tests - new_tests
        added = new_tests - old_tests

        print("-" * 70)
        print(f"Previous tests : {len(previous)}")
        print(f"Current tests  : {len(current)}")
        print(f"Missing tests  : {sum(missing.values())}")
        print(f"Added tests    : {sum(added.values())}")

        if missing:

            failed = True

            print("\nMISSING TESTS")

            for test, count in sorted(missing.items()):
                print(f"{count} x {' | '.join(test)}")

        if added:

            print("\nADDITIONAL TESTS")

            for test, count in sorted(added.items()):
                print(f"{count} x {' | '.join(test)}")

    print("=" * 70)

    if failed:
        print("TEST INVENTORY CHECK FAILED")
        return 1

    print("TEST INVENTORY CHECK PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())