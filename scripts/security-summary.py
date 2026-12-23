#!/usr/bin/env python3

import json
import sys

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT = ROOT / "target" / "dependency-check-report.json"

CVSS_THRESHOLD = 7.0


def get_score(vulnerability):

    scores = []

    for key in ("cvssv4", "cvssv3", "cvssv2"):

        cvss = vulnerability.get(key) or {}

        value = cvss.get("baseScore")

        if value is None:
            value = cvss.get("score")

        if value is not None:

            try:
                scores.append(float(value))

            except (TypeError, ValueError):
                continue

    return max(scores) if scores else None


def get_severity(score):

    if score is None:
        return "UNKNOWN"

    if score >= 9.0:
        return "CRITICAL"

    if score >= 7.0:
        return "HIGH"

    if score >= 4.0:
        return "MEDIUM"

    if score > 0:
        return "LOW"

    return "NONE"


def load_report():

    if not REPORT.exists():

        print("ERROR: OWASP security report not found.")
        print(f"Expected file: {REPORT}")
        print()
        print("Execute:")
        print("mvn -B -ntp org.owasp:dependency-check-maven:check")

        sys.exit(1)

    try:

        return json.loads(
            REPORT.read_text(encoding="utf-8")
        )

    except (OSError, ValueError) as error:

        print(f"ERROR: Cannot read security report: {error}")

        sys.exit(1)


def main():

    data = load_report()

    dependencies = data.get("dependencies", [])

    findings = []

    severity_counts = Counter()

    dependency_counts = Counter()

    unique_cves = set()

    for dependency in dependencies:

        name = dependency.get(
            "fileName",
            "Unknown dependency"
        )

        vulnerabilities = (
            dependency.get("vulnerabilities") or []
        )

        for vulnerability in vulnerabilities:

            cve = vulnerability.get(
                "name",
                "UNKNOWN"
            )

            score = get_score(vulnerability)

            severity = get_severity(score)

            unique_cves.add(cve)

            severity_counts[severity] += 1

            dependency_counts[name] += 1

            findings.append({

                "dependency": name,

                "cve": cve,

                "score": score,

                "severity": severity

            })

    findings.sort(
        key=lambda item: (
            item["score"]
            if item["score"] is not None
            else -1
        ),
        reverse=True
    )

    print("=" * 105)
    print("TRUST-QA - OWASP DEPENDENCY SECURITY SUMMARY")
    print("=" * 105)

    print(f"Dependencies analyzed  : {len(dependencies)}")
    print(f"Flagged dependencies   : {len(dependency_counts)}")
    print(f"Unique vulnerabilities : {len(unique_cves)}")
    print(f"Total findings         : {len(findings)}")

    print()
    print("SEVERITY DISTRIBUTION")
    print("-" * 50)

    for severity in (
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW",
        "UNKNOWN",
        "NONE"
    ):

        print(
            f"{severity:<15}: {severity_counts[severity]}"
        )

    print()
    print("=" * 105)
    print("DEPENDENCIES WITH FINDINGS")
    print("=" * 105)

    for name, count in dependency_counts.most_common():

        print(f"{count:>4} findings | {name}")

    print()
    print("=" * 105)
    print("DETAILED VULNERABILITY REPORT")
    print("=" * 105)

    print(
        f"{'Severity':<15}"
        f"{'CVSS':<10}"
        f"{'CVE':<25}"
        f"{'Dependency'}"
    )

    print("-" * 105)

    for finding in findings:

        score = finding["score"]

        score_text = (
            f"{score:.1f}"
            if score is not None
            else "N/A"
        )

        print(
            f"{finding['severity']:<15}"
            f"{score_text:<10}"
            f"{finding['cve']:<25}"
            f"{finding['dependency']}"
        )

    blocking = [
        finding
        for finding in findings
        if finding["score"] is not None
        and finding["score"] >= CVSS_THRESHOLD
    ]

    print()
    print("=" * 105)
    print("SECURITY QUALITY GATE SUMMARY")
    print("=" * 105)

    print(f"CVSS threshold    : {CVSS_THRESHOLD}")
    print(f"Critical findings : {severity_counts['CRITICAL']}")
    print(f"High findings     : {severity_counts['HIGH']}")
    print(f"Blocking findings : {len(blocking)}")
    print(f"Unscored findings : {severity_counts['UNKNOWN']}")

    print()

    if blocking:

        print("STATUS: SECURITY REMEDIATION REQUIRED")

    elif severity_counts["UNKNOWN"]:

        print("STATUS: MANUAL SECURITY REVIEW REQUIRED")

    else:

        print("STATUS: NO BLOCKING SCORES FOUND")

    print("=" * 105)

    return 0


if __name__ == "__main__":

    sys.exit(main())