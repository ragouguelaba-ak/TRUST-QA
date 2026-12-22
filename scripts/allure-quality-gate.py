#!/usr/bin/env python3

import json
import sys
import xml.etree.ElementTree as ET

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

TARGET = ROOT / "target"

ALLURE = TARGET / "allure-results"

MINIMUM_TESTS = 218


def junit_count():

    total = 0

    for directory in (
        TARGET / "surefire-reports",
        TARGET / "failsafe-reports"
    ):

        reports = list(directory.glob("TEST-*.xml"))

        if not reports:

            raise ValueError(
                f"No JUnit reports in {directory}"
            )

        for report in reports:

            root = ET.parse(report).getroot()

            total += len(
                list(root.iter("testcase"))
            )

    return total


def main():

    if not ALLURE.is_dir():

        print("ERROR: Allure results directory missing")

        return 2

    files = sorted(
        ALLURE.glob("*-result.json")
    )

    if not files:

        print("ERROR: No Allure test results generated")

        return 2

    try:

        expected = junit_count()

    except (OSError, ValueError, ET.ParseError) as error:

        print(f"ERROR: {error}")

        return 2

    statuses = Counter()

    identifiers = set()

    errors = []

    for file in files:

        try:

            data = json.loads(
                file.read_text(encoding="utf-8")
            )

            if not isinstance(data, dict):
                raise ValueError("Invalid result object")

        except (OSError, ValueError) as error:

            errors.append(
                f"Invalid result {file.name}: {error}"
            )

            continue

        test_id = data.get("uuid")

        status = data.get("status") or "unknown"

        name = data.get("name")

        if not test_id:

            errors.append(
                f"Missing UUID: {file.name}"
            )

        elif test_id in identifiers:

            errors.append(
                f"Duplicate UUID: {test_id}"
            )

        else:

            identifiers.add(test_id)

        if not name:

            errors.append(
                f"Missing test name: {file.name}"
            )

        statuses[status] += 1

    print("=" * 75)

    print("TRUST-QA ALLURE QUALITY GATE")

    print("=" * 75)

    print(f"JUnit executions     : {expected}")

    print(f"Allure result files  : {len(files)}")

    print(f"Unique result UUIDs  : {len(identifiers)}")

    print("-" * 75)

    for status, count in sorted(statuses.items()):

        print(f"{status:<22} {count}")

    if expected < MINIMUM_TESTS:

        errors.append(
            f"Expected at least {MINIMUM_TESTS} JUnit tests"
        )

    if len(files) != expected:

        errors.append(
            "Allure and JUnit execution counts differ"
        )

    if statuses["passed"] != expected:

        errors.append(
            "Not all expected executions passed in Allure"
        )

    print("-" * 75)

    if errors:

        for error in errors:

            print(f"ERROR: {error}")

        print("ALLURE QUALITY GATE FAILED")

        return 1

    print("ALLURE QUALITY GATE PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())