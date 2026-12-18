from pathlib import Path
import xml.etree.ElementTree as ET
import sys


REPORTS = {
    "Surefire": Path("target/surefire-reports"),
    "Failsafe": Path("target/failsafe-reports")
}


def collect_results(directory):

    result = {
        "tests": 0,
        "failures": 0,
        "errors": 0,
        "skipped": 0
    }

    for file in directory.glob("TEST-*.xml"):

        root = ET.parse(file).getroot()

        for key in result:

            result[key] += int(
                root.attrib.get(key, 0)
            )

    return result


def main():

    totals = {
        "tests": 0,
        "failures": 0,
        "errors": 0,
        "skipped": 0
    }

    missing_reports = False

    print("=" * 65)
    print("TRUST-QA AUTOMATED TEST SUMMARY")
    print("=" * 65)

    for name, directory in REPORTS.items():

        result = collect_results(directory)

        print(f"\n{name}")

        for key, value in result.items():

            print(f"  {key.capitalize():12} {value}")

            totals[key] += value

        if result["tests"] == 0:

            print("  WARNING: No tests detected")

            missing_reports = True

    passed = (
        totals["tests"]
        - totals["failures"]
        - totals["errors"]
        - totals["skipped"]
    )

    rate = (
        passed / totals["tests"] * 100
        if totals["tests"] else 0
    )

    print("\n" + "=" * 65)

    print(f"Total tests : {totals['tests']}")
    print(f"Passed      : {passed}")
    print(f"Failures    : {totals['failures']}")
    print(f"Errors      : {totals['errors']}")
    print(f"Skipped     : {totals['skipped']}")
    print(f"Pass rate   : {rate:.2f}%")

    print("=" * 65)

    if missing_reports or totals["failures"] or totals["errors"]:

        sys.exit(1)


if __name__ == "__main__":

    main()