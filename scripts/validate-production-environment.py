#!/usr/bin/env python3

import json
import subprocess
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "config" / "release" / "release.json"

POLICY = ROOT / "config" / "release" / "release-policy.json"

EXPECTED_REPOSITORY = "ragouguelaba-ak/TRUST-QA"

ENVIRONMENT = "production"

RESULTS = []


def api(endpoint):

    result = subprocess.run(
        ["gh", "api", endpoint],
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode != 0:

        message = result.stderr.strip()

        if "404" in message:
            raise RuntimeError(
                f"Resource unavailable: {endpoint}. "
                "Check environment existence and permissions."
            )

        raise RuntimeError(
            message or f"GitHub API request failed: {endpoint}"
        )

    return json.loads(result.stdout)


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")


def main():

    print("=" * 75)
    print("TRUST-QA PRODUCTION ENVIRONMENT VALIDATION")
    print("=" * 75)

    try:

        config = json.loads(
            CONFIG.read_text(encoding="utf-8")
        )

        policy = json.loads(
            POLICY.read_text(encoding="utf-8")
        )

        repository = config["repository"]

        if repository != EXPECTED_REPOSITORY:
            raise ValueError(
                "Unexpected repository configuration"
            )

        base = f"repos/{repository}"

        print(f"Repository  : {repository}")
        print(f"Environment : {ENVIRONMENT}")
        print("-" * 75)

        repository_info = api(base)

        check(
            "Correct GitHub repository",
            repository_info.get("full_name") == repository
        )

        check(
            "Default branch is main",
            repository_info.get("default_branch") == "main"
        )

        print(
            "[INFO] Repository visibility:",
            repository_info.get("visibility")
        )

        permissions = repository_info.get(
            "permissions", {}
        )

        print(
            "[INFO] Administrator access:",
            permissions.get("admin", False)
        )

        check(
            "Local publication disabled",
            policy.get("publication_enabled") is False
        )

        variable = api(
            f"{base}/actions/variables/"
            "RELEASE_PUBLISH_ENABLED"
        )

        check(
            "GitHub publication disabled",
            variable.get("value") == "false"
        )

        environment = api(
            f"{base}/environments/{ENVIRONMENT}"
        )

        check(
            "Production environment exists",
            environment.get("name") == ENVIRONMENT
        )

        deployment = (
            environment.get("deployment_branch_policy") or {}
        )

        check(
            "Custom deployment policies enabled",
            deployment.get("custom_branch_policies") is True
        )

        check(
            "Protected branches mode disabled",
            deployment.get("protected_branches") is False
        )

        if deployment.get("custom_branch_policies") is not True:
            raise RuntimeError(
                "Enable selected deployment branches and tags."
            )

        policies = api(
            f"{base}/environments/{ENVIRONMENT}/"
            "deployment-branch-policies?per_page=100"
        )

        rules = policies.get("branch_policies", [])

        print()
        print("Deployment policies")
        print("-" * 75)

        for rule in rules:

            print(
                f"  Type: {rule.get('type')} "
                f"Pattern: {rule.get('name')}"
            )

        print("-" * 75)

        check(
            "Exactly one deployment policy",
            policies.get("total_count") == 1
            and len(rules) == 1
        )

        check(
            "Only version tags are allowed",
            len(rules) == 1
            and rules[0].get("type") == "tag"
            and rules[0].get("name") == "v*"
        )

        protection_rules = environment.get(
            "protection_rules", []
        )

        reviewers = [
            rule
            for rule in protection_rules
            if rule.get("type") == "required_reviewers"
        ]

        if reviewers:
            print("[INFO] Required reviewers configured")
        else:
            print("[REVIEW] No required reviewers configured")

    except (
        OSError,
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired
    ) as error:

        print()
        print(f"[ERROR] {error}")
        print("=" * 75)
        print("PRODUCTION ENVIRONMENT VALIDATION FAILED")

        return 1

    passed = sum(RESULTS)

    failed = len(RESULTS) - passed

    print("=" * 75)
    print(f"Checks : {len(RESULTS)}")
    print(f"Passed : {passed}")
    print(f"Failed : {failed}")
    print("=" * 75)

    if failed:

        print("PRODUCTION ENVIRONMENT VALIDATION FAILED")

        return 1

    print("PRODUCTION ENVIRONMENT VALIDATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())
