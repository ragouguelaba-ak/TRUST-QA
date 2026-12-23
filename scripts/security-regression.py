#!/usr/bin/env python3

import json
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

BASELINE = (
    ROOT
    / "reports"
    / "security"
    / "baseline"
    / "dashboard.json"
)

CURRENT = (
    ROOT
    / "target"
    / "security"
    / "dashboard.json"
)

OUTPUT = (
    ROOT
    / "target"
    / "security"
    / "regression.json"
)


def load_report(path):

    if not path.is_file():

        raise FileNotFoundError(path)

    data = json.loads(
        path.read_text(encoding="utf-8")
    )

    if not isinstance(data, list):

        raise ValueError(
            f"Invalid dashboard: {path}"
        )

    scopes = {
        report["scope"]: report
        for report in data
    }

    if set(scopes) != {"runtime", "full"}:

        raise ValueError(
            "Runtime or full security report missing"
        )

    for report in scopes.values():

        if report["dependencies"] <= 0:

            raise ValueError(
                "Invalid dependency count"
            )

        if not isinstance(report["findings"], list):

            raise ValueError(
                "Invalid findings collection"
            )

    return scopes


def identifiers(report):

    return {
        finding["cve"]
        for finding in report["findings"]
    }


def main():

    try:

        before = load_report(BASELINE)

        after = load_report(CURRENT)

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError
    ) as error:

        print(f"ERROR: {error}")

        return 2

    results = {}

    regression = False

    print("=" * 80)

    print("TRUST-QA SECURITY REGRESSION ANALYSIS")

    print("=" * 80)

    for scope in ("runtime", "full"):

        old = before[scope]

        new = after[scope]

        old_ids = identifiers(old)

        new_ids = identifiers(new)

        introduced = new_ids - old_ids

        removed = old_ids - new_ids

        remaining = old_ids & new_ids

        old_blocking = len(old["blocking"])

        new_blocking = len(new["blocking"])

        if introduced or new_blocking > old_blocking:

            regression = True

        print(f"\nScope: {scope.upper()}")

        print("-" * 80)

        print(
            f"Previous findings : {len(old_ids)}"
        )

        print(
            f"Current findings  : {len(new_ids)}"
        )

        print(
            f"Previous blockers : {old_blocking}"
        )

        print(
            f"Current blockers  : {new_blocking}"
        )

        print(
            f"New findings      : {len(introduced)}"
        )

        print(
            f"No longer reported: {len(removed)}"
        )

        print(
            f"Remaining findings: {len(remaining)}"
        )

        for cve in sorted(introduced):

            print(f"  NEW: {cve}")

        for cve in sorted(removed):

            print(f"  NO LONGER REPORTED: {cve}")

        for cve in sorted(remaining):

            print(f"  REMAINING: {cve}")

        results[scope] = {
            "introduced": sorted(introduced),
            "removed": sorted(removed),
            "remaining": sorted(remaining),
            "previousBlocking": old_blocking,
            "currentBlocking": new_blocking
        }

    results["regression"] = regression

    OUTPUT.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print("=" * 80)

    if regression:

        print("SECURITY REGRESSION DETECTED")

        return 1

    print("NO NEW CVE REGRESSION DETECTED")

    return 0


if __name__ == "__main__":
    sys.exit(main())