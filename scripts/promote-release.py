#!/usr/bin/env python3

import argparse
import json
import re
import subprocess
import sys

from pathlib import Path

from release_version import (
    is_candidate,
    is_final,
)


ROOT = Path(__file__).resolve().parents[1]

POLICY = ROOT / "config" / "release" / "release-policy.json"

VERSION_TOOL = ROOT / "scripts" / "project-version.py"

EXPECTED_BRANCH = "feature/sprint-3-release-preparation"


def execute(command):

    return subprocess.check_output(
        command,
        cwd=ROOT,
        text=True,
    ).strip()


def current_version():

    return execute([
        sys.executable,
        str(VERSION_TOOL),
        "get",
    ])


def check_prerequisites():

    branch = execute([
        "git",
        "branch",
        "--show-current",
    ])

    if branch != EXPECTED_BRANCH:
        raise ValueError(
            f"Unexpected branch: {branch}"
        )

    status = execute([
        "git",
        "status",
        "--porcelain",
    ])

    if status:
        raise ValueError(
            "Working directory must be clean"
        )

    subprocess.run(
        ["git", "fetch", "origin", "--prune"],
        cwd=ROOT,
        check=True,
    )

    local = execute([
        "git",
        "rev-parse",
        "HEAD",
    ])

    remote = execute([
        "git",
        "rev-parse",
        "@{upstream}",
    ])

    if local != remote:
        raise ValueError(
            "Local and remote branches differ"
        )

    subprocess.run(
        [
            "git",
            "merge-base",
            "--is-ancestor",
            "origin/main",
            "HEAD",
        ],
        cwd=ROOT,
        check=True,
    )

    subprocess.run(
        [
            sys.executable,
            "scripts/verify-remote-release.py",
        ],
        cwd=ROOT,
        check=True,
    )

    subprocess.run(
        [
            sys.executable,
            "scripts/validate-branch-protection.py",
            "--remote",
        ],
        cwd=ROOT,
        check=True,
    )


def main():

    parser = argparse.ArgumentParser(
        description="TRUST-QA final version promotion"
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply the final Maven version",
    )

    args = parser.parse_args()

    policy = json.loads(
        POLICY.read_text(encoding="utf-8")
    )

    candidate = policy["candidate_version"]
    target = policy["target_version"]

    version = current_version()

    print("=" * 75)
    print("TRUST-QA FINAL VERSION PROMOTION")
    print("=" * 75)

    print(f"Current version : {version}")
    print(f"Candidate       : {candidate}")
    print(f"Target          : {target}")

    if version != candidate:
        raise ValueError(
            "Current version differs from the approved candidate"
        )

    if not is_candidate(candidate):
        raise ValueError("Invalid candidate version")

    if not is_final(target):
        raise ValueError("Target must be a stable version")

    candidate_base = re.sub(
        r"-RC[1-9][0-9]*$",
        "",
        candidate,
    )

    if candidate_base != target:
        raise ValueError(
            "Candidate and target versions do not match"
        )

    if policy["publication_enabled"] is not False:
        raise ValueError(
            "Publication must remain disabled during promotion"
        )

    check_prerequisites()

    tag = f"v{target}"

    existing_local = execute([
        "git",
        "tag",
        "--list",
        tag,
    ])

    existing_remote = execute([
        "git",
        "ls-remote",
        "--tags",
        "origin",
        f"refs/tags/{tag}",
    ])

    if existing_local or existing_remote:
        raise ValueError(
            f"Release tag already exists: {tag}"
        )

    if not args.apply:

        print("-" * 75)
        print("PROMOTION DRY RUN PASSED")
        print("No files were modified.")

        return 0

    subprocess.run(
        [
            sys.executable,
            str(VERSION_TOOL),
            "set",
            target,
        ],
        cwd=ROOT,
        check=True,
    )

    if current_version() != target:
        raise ValueError(
            "Final version verification failed"
        )

    print("-" * 75)
    print("VERSION PROMOTION SUCCESSFUL")
    print(f"New version: {target}")
    print("No release tag was created.")
    print("No artifact was published.")

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError,
    ) as error:

        print(f"PROMOTION FAILED: {error}")

        sys.exit(1)