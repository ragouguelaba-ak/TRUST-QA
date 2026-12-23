#!/usr/bin/env python3

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONFIG = (
    ROOT
    / "config"
    / "github"
    / "main-protection.json"
)

REQUIRED_CHECKS = {
    "Build, Test and Quality Verification",
    "OWASP Dependency Security",
    "Generate and Validate CycloneDX SBOM",
}

REPOSITORY = "ragouguelaba-ak/TRUST-QA"


def load_local():

    return json.loads(
        CONFIG.read_text(encoding="utf-8")
    )


def load_remote():

    result = subprocess.run(
        [
            "gh",
            "api",
            f"repos/{REPOSITORY}/branches/main/protection",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    return json.loads(result.stdout)


def enabled(value):

    if isinstance(value, dict):
        return value.get("enabled")

    return value


def validate(data):

    errors = []

    status = data.get("required_status_checks") or {}

    checks = set(status.get("contexts") or [])

    for check in sorted(REQUIRED_CHECKS - checks):
        errors.append(f"Missing required check: {check}")

    if status.get("strict") is not True:
        errors.append("Strict status checks disabled")

    if enabled(data.get("enforce_admins")) is not True:
        errors.append("Administrator enforcement disabled")

    reviews = data.get("required_pull_request_reviews")

    if not isinstance(reviews, dict):
        errors.append("Pull request requirement missing")

    if enabled(data.get("allow_force_pushes")) is not False:
        errors.append("Force-push protection missing")

    if enabled(data.get("allow_deletions")) is not False:
        errors.append("Branch deletion protection missing")

    if enabled(
        data.get("required_conversation_resolution")
    ) is not True:
        errors.append("Conversation resolution disabled")

    return errors


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--remote",
        action="store_true",
        help="Validate actual GitHub protection",
    )

    args = parser.parse_args()

    print("=" * 70)
    print("TRUST-QA BRANCH PROTECTION VALIDATION")
    print("=" * 70)

    try:

        data = load_remote() if args.remote else load_local()

        errors = validate(data)

    except subprocess.CalledProcessError as error:

        print(error.stderr.strip())
        return 1

    except (OSError, ValueError, TypeError, AttributeError) as error:

        print(f"ERROR: {error}")
        return 1

    print(f"Repository : {REPOSITORY}")
    print("Branch     : main")
    print(f"Source     : {'GitHub' if args.remote else 'Local'}")
    print("-" * 70)

    checks = (
        data.get("required_status_checks") or {}
    ).get("contexts") or []

    for check in sorted(checks):
        print(f"  Required: {check}")

    print("-" * 70)

    if errors:

        for error in errors:
            print(f"[FAIL] {error}")

        print("BRANCH PROTECTION VALIDATION FAILED")
        return 1

    print("BRANCH PROTECTION VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())