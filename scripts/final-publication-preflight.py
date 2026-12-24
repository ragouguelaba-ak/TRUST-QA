#!/usr/bin/env python3

import argparse
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

POLICY = ROOT / "config/release/release-policy.json"

REPOSITORY = "ragouguelaba-ak/TRUST-QA"

RESULTS = []


def execute(*command, timeout=180):

    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=timeout
    )

    if result.returncode != 0:

        message = (
            result.stderr.strip()
            or result.stdout.strip()
            or "Command failed"
        )

        raise RuntimeError(
            f"{' '.join(command)}\n{message}"
        )

    return result.stdout.strip()


def check(name, condition):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}", flush=True)


def run_gate(name, *command):

    try:

        execute(*command)

        check(name, True)

    except (
        RuntimeError,
        OSError,
        subprocess.TimeoutExpired
    ) as error:

        check(name, False)

        print(str(error)[-2000:])


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["development", "final"],
        default="development"
    )

    args = parser.parse_args()

    print("=" * 75)
    print("TRUST-QA FINAL PUBLICATION PREFLIGHT")
    print("=" * 75)

    print(f"Mode: {args.mode}")

    policy = json.loads(
        POLICY.read_text(encoding="utf-8")
    )

    version = policy["target_version"]

    tag = f"v{version}"

    pom = ET.parse(ROOT / "pom.xml").getroot()

    namespace = {
        "m": "http://maven.apache.org/POM/4.0.0"
    }

    project_version = pom.findtext(
        "m:version",
        namespaces=namespace
    )

    branch = execute(
        "git", "branch", "--show-current"
    )

    commit = execute(
        "git", "rev-parse", "HEAD"
    )

    print(f"Branch: {branch}")
    print(f"Commit: {commit}")
    print(f"Version: {version}")
    print(f"Expected tag: {tag}")

    print("-" * 75)

    check(
        "Expected project version",
        project_version == version
    )

    check(
        "Local publication disabled",
        policy.get("publication_enabled") is False
    )

    for dependency in [
        "git",
        "gh",
        "cosign",
        "python3",
        "bash",
        "mvn",
        "docker"
    ]:

        check(
            f"Dependency available: {dependency}",
            shutil.which(dependency) is not None
        )

    required_files = [
        "scripts/download-release.sh",
        "scripts/verify-downloaded-release.sh",
        "scripts/verify-signatures.sh",
        "scripts/verify-release.py",
        "scripts/verify-provenance.sh",
        "scripts/test-provenance.py",
        "scripts/test-consumer-verification.py",
        "scripts/validate-production-environment.py",
        "scripts/publication-audit.py",
        "scripts/release-check.sh",
        ".github/workflows/release.yml",
        "docs/releases/verification.md"
    ]

    for name in required_files:

        path = ROOT / name

        check(
            name,
            path.is_file()
            and not path.is_symlink()
            and path.stat().st_size > 0
        )

    run_gate(
        "Stable release version validation",
        sys.executable,
        "scripts/validate-version.py",
        "--mode",
        "release",
        "--tag",
        tag
    )

    run_gate(
        "Provenance regression tests",
        sys.executable,
        "scripts/test-provenance.py"
    )

    run_gate(
        "Consumer verification tests",
        sys.executable,
        "scripts/test-consumer-verification.py"
    )

    run_gate(
        "Production environment validation",
        sys.executable,
        "scripts/validate-production-environment.py"
    )

    run_gate(
        "Signing workflow validation",
        sys.executable,
        "scripts/validate-signing-workflow.py"
    )

    run_gate(
        "Workflow trigger validation",
        sys.executable,
        "scripts/validate-workflow-triggers.py"
    )

    run_gate(
        "Workflow bootstrap validation",
        sys.executable,
        "scripts/validate-workflow-bootstrap.py"
    )

    run_gate(
        "Working tree whitespace validation",
        "git",
        "diff",
        "--check"
    )

    run_gate(
        "Staged whitespace validation",
        "git",
        "diff",
        "--cached",
        "--check"
    )

    if args.mode == "final":

        print("-" * 75)
        print("FINAL RELEASE REQUIREMENTS")
        print("-" * 75)

        check(
            "Current branch is main",
            branch == "main"
        )

        check(
            "Working directory clean",
            not execute(
                "git",
                "status",
                "--porcelain"
            )
        )

        remote_commit = execute(
            "gh",
            "api",
            f"repos/{REPOSITORY}/commits/main",
            "--jq",
            ".sha"
        )

        check(
            "Local commit matches GitHub main",
            commit == remote_commit
        )

        local_tag = execute(
            "git",
            "tag",
            "--list",
            tag
        )

        check(
            "Release tag absent locally",
            not local_tag
        )

        remote_tag = execute(
            "git",
            "ls-remote",
            "--tags",
            f"https://github.com/{REPOSITORY}.git",
            f"refs/tags/{tag}"
        )

        check(
            "Release tag absent remotely",
            not remote_tag
        )

        run_gate(
            "GitHub CLI attestation support",
            "gh",
            "attestation",
            "verify",
            "--help"
        )

        run_gate(
            "Release readiness dashboard",
            sys.executable,
            "scripts/release-dashboard.py"
        )

        run_gate(
            "Release artifact integrity",
            sys.executable,
            "scripts/verify-release.py",
            "--commit",
            commit
        )

        run_gate(
            "Publication audit",
            sys.executable,
            "scripts/publication-audit.py"
        )

    else:

        print()
        print("[INFO] Final main-branch checks deferred")

    passed = sum(RESULTS)

    failed = len(RESULTS) - passed

    print("=" * 75)
    print(f"Total checks : {len(RESULTS)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print("=" * 75)

    if failed:

        print("PUBLICATION PREFLIGHT FAILED")

        return 1

    if args.mode == "development":

        print("DEVELOPMENT PREFLIGHT PASSED")

    else:

        print("FINAL PRE-PUBLICATION CHECKS PASSED")

    print("No release was published.")
    print("No Git tag was created.")

    return 0


if __name__ == "__main__":

    try:

        sys.exit(main())

    except (
        OSError,
        RuntimeError,
        ValueError,
        KeyError,
        ET.ParseError,
        subprocess.TimeoutExpired
    ) as error:

        print(f"[ERROR] {error}")

        sys.exit(1)
