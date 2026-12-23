#!/usr/bin/env python3

import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]

WORKFLOWS = ROOT / ".github" / "workflows"

REQUIRED_BRANCHES = {
    "main",
    "develop",
    "feature/**",
    "fix/**",
    "hotfix/**",
}

REQUIRED_PULL_REQUESTS = {
    "main",
    "develop",
}

STANDARD_WORKFLOWS = (
    "tests.yml",
    "security.yml",
    "sbom.yml",
)

RELEASE_BRANCHES = {
    "feature/sprint-3-release-automation",
    "fix/sprint-3-docker-transport-security",
    "feature/sprint-3-release-preparation",
}


def load_triggers(filename):

    path = WORKFLOWS / filename

    with path.open(encoding="utf-8") as file:
        data = yaml.load(file, Loader=yaml.BaseLoader)

    if not isinstance(data, dict):
        raise ValueError("Invalid workflow document")

    triggers = data.get("on")

    if not isinstance(triggers, dict):
        raise ValueError("Missing or invalid trigger configuration")

    return triggers


def check_branches(config, required, event):

    errors = []

    if not isinstance(config, dict):
        return [f"Missing {event} configuration"]

    branches = config.get("branches", [])

    if not isinstance(branches, list):
        return [f"Invalid {event} branch configuration"]

    missing = required - set(branches)

    for branch in sorted(missing):
        errors.append(
            f"Missing {event} branch pattern: {branch}"
        )

    if "branches-ignore" in config:
        errors.append(
            f"Unexpected branches-ignore in {event}"
        )

    for branch in branches:
        if branch.startswith("!"):
            errors.append(
                f"Review negative branch pattern: {branch}"
            )

    return errors


def validate_standard(filename, triggers):

    errors = []

    errors.extend(
        check_branches(
            triggers.get("push"),
            REQUIRED_BRANCHES,
            "push",
        )
    )

    errors.extend(
        check_branches(
            triggers.get("pull_request"),
            REQUIRED_PULL_REQUESTS,
            "pull_request",
        )
    )

    if "workflow_dispatch" not in triggers:
        errors.append("Manual execution missing")

    if filename == "security.yml":

        schedules = triggers.get("schedule", [])

        if not isinstance(schedules, list) or not schedules:
            errors.append("Scheduled security scan missing")

    return errors


def validate_release(triggers):

    errors = []

    push = triggers.get("push")

    errors.extend(
        check_branches(
            push,
            RELEASE_BRANCHES,
            "push",
        )
    )

    if isinstance(push, dict):

        tags = push.get("tags", [])

        if "v*" not in tags:
            errors.append("Release tag trigger missing")

    if "workflow_dispatch" not in triggers:
        errors.append("Manual release verification missing")

    return errors


def validate_concurrency(triggers):

    errors = []

    dispatch = triggers.get("workflow_dispatch")

    if not isinstance(dispatch, dict):
        return ["Manual concurrency configuration missing"]

    inputs = dispatch.get("inputs", {})

    if "iterations" not in inputs:
        errors.append("Iterations input missing")

    return errors


def main():

    workflows = (
        *STANDARD_WORKFLOWS,
        "release.yml",
        "concurrency.yml",
    )

    failed = 0

    print("=" * 75)
    print("TRUST-QA WORKFLOW TRIGGER VALIDATION")
    print("=" * 75)

    for filename in workflows:

        try:

            triggers = load_triggers(filename)

            if filename in STANDARD_WORKFLOWS:
                errors = validate_standard(filename, triggers)

            elif filename == "release.yml":
                errors = validate_release(triggers)

            else:
                errors = validate_concurrency(triggers)

        except (OSError, ValueError, yaml.YAMLError) as error:
            errors = [str(error)]

        status = "FAIL" if errors else "PASS"

        print(f"{filename:<35} {status}")

        if errors:

            failed += 1

            for error in errors:
                print(f"    - {error}")

    print("-" * 75)
    print(f"Workflows checked : {len(workflows)}")
    print(f"Passed            : {len(workflows) - failed}")
    print(f"Failed            : {failed}")
    print("=" * 75)

    if failed:
        print("WORKFLOW TRIGGER VALIDATION FAILED")
        return 1

    print("WORKFLOW TRIGGER VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())