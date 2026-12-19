#!/usr/bin/env python3

import json
import re
import sys

from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]

BASELINE = (
    ROOT
    / "reports"
    / "security"
    / "before-remediation"
    / "dependency-check-report.json"
)

CURRENT = (
    ROOT
    / "reports"
    / "security"
    / "after-remediation"
    / "dependency-check-report.json"
)

CVSS_THRESHOLD = 7.0


def load_report(path):

    if not path.exists():

        raise SystemExit(
            f"ERROR: Missing report: {path}"
        )

    try:

        return json.loads(
            path.read_text(encoding="utf-8")
        )

    except (OSError, ValueError) as error:

        raise SystemExit(
            f"ERROR: Unable to load {path}: {error}"
        )


def get_score(vulnerability):

    scores = []

    for key in ("cvssv4", "cvssv3", "cvssv2"):

        metric = vulnerability.get(key) or {}

        value = metric.get("baseScore")

        if value is None:

            value = metric.get("score")

        if value is not None:

            try:

                scores.append(float(value))

            except (TypeError, ValueError):

                continue

    return max(scores) if scores else None


def dependency_identity(dependency):

    packages = dependency.get("packages") or []

    filename = dependency.get(
        "fileName",
        "unknown"
    )

    for package in packages:

        package_id = package.get("id", "")

        if package_id.startswith("pkg:maven/"):

            identity = unquote(
                package_id.split("@", 1)[0]
            )

            if "shaded:" in filename:

                owner = filename.split(".jar", 1)[0]

                owner = re.sub(
                    r"-\d+(?:\.\d+)+(?:[-.][\w.-]+)?$",
                    "",
                    owner
                )

                return f"{owner} -> {identity}"

            return identity

    return re.sub(
        r"-\d+(?:\.\d+)+(?:[-.][\w.-]+)?\.jar$",
        "",
        filename
    )


def extract_findings(report):

    findings = {}

    for dependency in report.get("dependencies", []):

        identity = dependency_identity(dependency)

        for vulnerability in (
            dependency.get("vulnerabilities") or []
        ):

            cve = vulnerability.get(
                "name",
                "UNKNOWN"
            )

            score = get_score(vulnerability)

            key = (identity, cve)

            previous_score = findings.get(key)

            if key not in findings:

                findings[key] = score

            elif score is not None:

                if (
                    previous_score is None
                    or score > previous_score
                ):

                    findings[key] = score

    return findings


def count_blocking(findings):

    return sum(

        1

        for score in findings.values()

        if score is not None
        and score >= CVSS_THRESHOLD

    )


def display(title, keys, findings):

    print()

    print("=" * 100)

    print(title)

    print("=" * 100)

    if not keys:

        print("None")

        return

    for dependency, cve in sorted(keys):

        score = findings[(dependency, cve)]

        score_text = (
            f"{score:.1f}"
            if score is not None
            else "N/A"
        )

        print(
            f"{score_text:<8}"
            f"{cve:<24}"
            f"{dependency}"
        )


def main():

    previous_report = load_report(BASELINE)

    current_report = load_report(CURRENT)

    previous = extract_findings(previous_report)

    current = extract_findings(current_report)

    previous_keys = set(previous)

    current_keys = set(current)

    resolved = previous_keys - current_keys

    introduced = current_keys - previous_keys

    remaining = previous_keys & current_keys

    previous_blocking = count_blocking(previous)

    current_blocking = count_blocking(current)

    print("=" * 75)

    print("TRUST-QA SECURITY REMEDIATION COMPARISON")

    print("=" * 75)

    print(f"Previous findings   : {len(previous)}")

    print(f"Current findings    : {len(current)}")

    print(f"No longer reported  : {len(resolved)}")

    print(f"New findings        : {len(introduced)}")

    print(f"Remaining findings  : {len(remaining)}")

    print()

    print(f"Previous blocking   : {previous_blocking}")

    print(f"Current blocking    : {current_blocking}")

    if previous_blocking:

        reduction = (
            (previous_blocking - current_blocking)
            / previous_blocking
            * 100
        )

        print(f"Blocking reduction  : {reduction:.2f}%")

    display(
        "FINDINGS NO LONGER REPORTED",
        resolved,
        previous
    )

    display(
        "NEW FINDINGS",
        introduced,
        current
    )

    display(
        "REMAINING FINDINGS",
        remaining,
        current
    )

    print()

    print("=" * 100)

    print("CHANGED CVSS SCORES")

    print("=" * 100)

    changed = 0

    for key in sorted(remaining):

        if previous[key] != current[key]:

            changed += 1

            print(
                f"{key[1]} | "
                f"{previous[key]} -> {current[key]} | "
                f"{key[0]}"
            )

    if changed == 0:

        print("None")

    print()

    print("=" * 100)

    if current_blocking:

        print("STATUS: SECURITY REMEDIATION REQUIRED")

    else:

        print("STATUS: NO BLOCKING SCORES DETECTED")

    print("=" * 100)

    return 0


if __name__ == "__main__":

    sys.exit(main())