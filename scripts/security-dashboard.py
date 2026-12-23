#!/usr/bin/env python3

import json
import math
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SECURITY_DIR = ROOT / "target" / "security"

CVSS_THRESHOLD = 7.0


def get_score(vulnerability):

    scores = []

    for key in ("cvssv4", "cvssv3", "cvssv2"):

        details = vulnerability.get(key) or {}

        for field in ("baseScore", "score"):

            value = details.get(field)

            if value is None:
                continue

            try:
                score = float(value)

            except (ValueError, TypeError):
                continue

            if math.isfinite(score) and 0 <= score <= 10:
                scores.append(score)

    return max(scores) if scores else None


def get_severity(score):

    if score is None:
        return "UNKNOWN"

    if score >= 9:
        return "CRITICAL"

    if score >= 7:
        return "HIGH"

    if score >= 4:
        return "MEDIUM"

    if score > 0:
        return "LOW"

    return "NONE"


def analyze(scope):

    report_file = (
        SECURITY_DIR
        / scope
        / "dependency-check-report.json"
    )

    if not report_file.is_file():
        raise FileNotFoundError(
            f"Missing report: {report_file}"
        )

    data = json.loads(
        report_file.read_text(encoding="utf-8")
    )

    dependencies = data.get("dependencies")

    if not isinstance(dependencies, list) or not dependencies:
        raise ValueError(
            f"Empty or invalid report: {report_file}"
        )

    findings = []

    for dependency in dependencies:

        filename = dependency.get(
            "fileName",
            "Unknown"
        )

        vulnerabilities = (
            dependency.get("vulnerabilities") or []
        )

        for vulnerability in vulnerabilities:

            score = get_score(vulnerability)

            findings.append({
                "component": filename,
                "cve": vulnerability.get("name", "Unknown"),
                "score": score,
                "severity": get_severity(score)
            })

    blocking = [
        finding
        for finding in findings
        if finding["score"] is None
        or finding["score"] >= CVSS_THRESHOLD
    ]

    return {
        "scope": scope,
        "dependencies": len(dependencies),
        "findings": findings,
        "blocking": blocking,
        "passed": len(blocking) == 0
    }


def display(report):

    print("=" * 105)

    print(
        f"TRUST-QA SECURITY ANALYSIS - "
        f"{report['scope'].upper()}"
    )

    print("=" * 105)

    print(
        f"Dependencies analyzed : "
        f"{report['dependencies']}"
    )

    print(
        f"Total findings        : "
        f"{len(report['findings'])}"
    )

    print(
        f"Blocking findings     : "
        f"{len(report['blocking'])}"
    )

    print(f"CVSS threshold        : {CVSS_THRESHOLD}")

    print("-" * 105)

    findings = sorted(
        report["findings"],
        key=lambda finding: (
            finding["score"]
            if finding["score"] is not None
            else 11
        ),
        reverse=True
    )

    if not findings:
        print("No vulnerabilities reported.")

    for finding in findings:

        score = finding["score"]

        score_text = (
            f"{score:.1f}"
            if score is not None
            else "N/A"
        )

        print(
            f"{finding['severity']:<12}"
            f"{score_text:<8}"
            f"{finding['cve']:<22}"
            f"{finding['component']}"
        )

    print("-" * 105)

    status = "PASS" if report["passed"] else "FAIL"

    print(f"SECURITY QUALITY GATE: {status}")


def main():

    reports = []

    for scope in ("runtime", "full"):

        try:
            report = analyze(scope)

        except (
            OSError,
            ValueError,
            AttributeError,
            TypeError
        ) as error:

            print(f"Security analysis error: {error}")

            return 2

        display(report)

        reports.append(report)

    print("=" * 105)
    print("TRUST-QA SECURITY DASHBOARD")
    print("=" * 105)

    print(
        f"{'Scope':<20}"
        f"{'Dependencies':>18}"
        f"{'Findings':>15}"
        f"{'Blocking':>15}"
        f"{'Status':>15}"
    )

    print("-" * 105)

    for report in reports:

        status = "PASS" if report["passed"] else "FAIL"

        print(
            f"{report['scope']:<20}"
            f"{report['dependencies']:>18}"
            f"{len(report['findings']):>15}"
            f"{len(report['blocking']):>15}"
            f"{status:>15}"
        )

    print("=" * 105)

    output = SECURITY_DIR / "dashboard.json"

    output.write_text(
        json.dumps(reports, indent=2),
        encoding="utf-8"
    )

    if not all(report["passed"] for report in reports):

        print("RELEASE SECURITY GATE FAILED")

        return 1

    print("RELEASE SECURITY GATE PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())