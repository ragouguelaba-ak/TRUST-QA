#!/usr/bin/env python3

import re
import sys
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

FILE = (
    ROOT
    / "config"
    / "security"
    / "dependency-check-suppressions.xml"
)

NAMESPACE = {
    "s": (
        "https://jeremylong.github.io/"
        "DependencyCheck/dependency-suppression.1.3.xsd"
    )
}

TODAY = datetime.now(timezone.utc).date()


def validate():

    if not FILE.is_file():
        sys.exit(f"Missing suppression file: {FILE}")

    try:
        root = ET.parse(FILE).getroot()

    except ET.ParseError as error:
        sys.exit(f"Invalid XML: {error}")

    expected_root = (
        "{" + NAMESPACE["s"] + "}suppressions"
    )

    if root.tag != expected_root:
        sys.exit("Invalid suppression XML namespace")

    rules = root.findall("s:suppress", NAMESPACE)

    errors = []

    if len(rules) != len(root):
        errors.append("Unexpected XML elements")

    print("=" * 75)
    print("TRUST-QA SECURITY SUPPRESSION VALIDATION")
    print("=" * 75)

    print(f"Rules detected: {len(rules)}")

    for number, rule in enumerate(rules, start=1):

        print("-" * 75)

        print(f"Rule: {number}")

        package = rule.find(
            "s:packageUrl",
            NAMESPACE
        )

        notes = rule.findtext(
            "s:notes",
            default="",
            namespaces=NAMESPACE
        ).strip()

        cves = rule.findall("s:cve", NAMESPACE)

        expiration = rule.get("until")

        allowed = {
            "{" + NAMESPACE["s"] + "}" + name
            for name in ("notes", "packageUrl", "cve")
        }

        if any(item.tag not in allowed for item in rule):
            errors.append(
                f"Rule {number}: unsupported selector"
            )

        if len(rule.findall("s:packageUrl", NAMESPACE)) != 1:
            errors.append(
                f"Rule {number}: exactly one package required"
            )

        if package is None:

            errors.append(
                f"Rule {number}: missing package URL"
            )

        else:

            value = (package.text or "").strip()

            print(f"Package: {value}")

            if not re.fullmatch(
                r"pkg:maven/[\w.-]+/[\w.-]+@[\w.+-]+",
                value
            ):

                errors.append(
                    f"Rule {number}: invalid package URL"
                )

            if package.get("regex", "false").lower() != "false":

                errors.append(
                    f"Rule {number}: regex prohibited"
                )

        if len(cves) != 1:

            errors.append(
                f"Rule {number}: exactly one CVE required"
            )

        else:

            cve = (cves[0].text or "").strip()

            print(f"CVE: {cve}")

            if not re.fullmatch(
                r"CVE-\d{4}-\d{4,}",
                cve
            ):

                errors.append(
                    f"Rule {number}: invalid CVE"
                )

        if len(notes) < 50:

            errors.append(
                f"Rule {number}: insufficient justification"
            )

        if not expiration:

            errors.append(
                f"Rule {number}: missing expiration"
            )

        else:

            try:

                expiry = datetime.strptime(
                    expiration,
                    "%Y-%m-%dZ"
                ).date()

                remaining = (expiry - TODAY).days

                print(f"Expiration: {expiry}")
                print(f"Remaining days: {remaining}")

                if remaining <= 0:

                    errors.append(
                        f"Rule {number}: expired"
                    )

                elif remaining <= 14:

                    print("WARNING: Review required soon")

            except ValueError:

                errors.append(
                    f"Rule {number}: invalid expiration"
                )

    print("=" * 75)

    if errors:

        for error in errors:
            print(f"ERROR: {error}")

        print("SUPPRESSION VALIDATION FAILED")

        return 1

    print("SUPPRESSION VALIDATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(validate())