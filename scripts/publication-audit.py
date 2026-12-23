#!/usr/bin/env python3

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "config" / "release" / "release.json"

POLICY = ROOT / "config" / "release" / "release-policy.json"

RELEASE = ROOT / "target" / "release"

WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"

NS = {
    "m": "http://maven.apache.org/POM/4.0.0"
}


def execute(*command):

    result = subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    return result.stdout.strip()


def read_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def main():

    config = read_json(CONFIG)
    policy = read_json(POLICY)

    repository = config["repository"]

    target = policy["target_version"]

    tag = f"{config['tagPrefix']}{target}"

    checks = []

    def check(label, condition):

        checks.append(
            (label, bool(condition))
        )

    print("=" * 85)
    print("TRUST-QA PRE-PUBLICATION AUDIT")
    print("=" * 85)

    branch = execute(
        "git",
        "branch",
        "--show-current",
    )

    commit = execute(
        "git",
        "rev-parse",
        "HEAD",
    )

    remote = execute(
        "git",
        "rev-parse",
        "origin/main",
    )

    status = execute(
        "git",
        "status",
        "--porcelain",
    )

    pom = ET.parse(
        ROOT / "pom.xml"
    ).getroot()

    version = pom.findtext(
        "m:version",
        namespaces=NS,
    )

    artifact = pom.findtext(
        "m:artifactId",
        namespaces=NS,
    )

    print(f"Repository : {repository}")
    print(f"Branch     : {branch}")
    print(f"Commit     : {commit}")
    print(f"Version    : {version}")
    print(f"Target tag : {tag}")

    print("-" * 85)

    check(
        "Protected release branch",
        branch == config["releaseBranch"],
    )

    check(
        "Local and remote-tracking main synchronized",
        commit == remote,
    )

    check(
        "Clean working directory",
        not status,
    )

    check(
        "Final Maven version",
        version == target,
    )

    check(
        "Correct Maven artifact",
        artifact == config["project"],
    )

    check(
        "Local publication policy disabled",
        policy["publication_enabled"] is False,
    )

    actual_repository = execute(
        "gh",
        "repo",
        "view",
        "--json",
        "nameWithOwner",
        "--jq",
        ".nameWithOwner",
    )

    check(
        "Correct GitHub repository",
        actual_repository == repository,
    )

    remote_main = execute(
        "gh",
        "api",
        f"repos/{repository}/commits/main",
        "--jq",
        ".sha",
    )

    check(
        "GitHub main matches local HEAD",
        commit == remote_main,
    )

    local_tag = execute(
        "git",
        "tag",
        "--list",
        tag,
    )

    remote_tag = execute(
        "git",
        "ls-remote",
        "--tags",
        "origin",
        f"refs/tags/{tag}",
    )

    check(
        "Release tag absent locally",
        not local_tag,
    )

    check(
        "Release tag absent remotely",
        not remote_tag,
    )

    variable = execute(
        "gh",
        "api",
        f"repos/{repository}/actions/variables/RELEASE_PUBLISH_ENABLED",
        "--jq",
        ".value",
    )

    check(
        "GitHub publication disabled",
        variable.lower() == "false",
    )

    required_files = [
        RELEASE / f"{artifact}-{version}.jar",
        RELEASE / "SHA256SUMS",
        RELEASE / "release-metadata.json",
        RELEASE / "trust-qa-sbom.json",
        RELEASE / "trust-qa-sbom.xml",
        ROOT / "scripts" / "sign-release.sh",
        ROOT / "scripts" / "verify-signatures.sh",
        WORKFLOW,
    ]

    for path in required_files:

        check(
            str(path.relative_to(ROOT)),
            path.is_file() and path.stat().st_size > 0,
        )

    verification = subprocess.run(
        [
            sys.executable,
            "scripts/verify-release.py",
            "--commit",
            commit,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    check(
        "Release artifact integrity",
        verification.returncode == 0,
    )

    if verification.returncode != 0:
        print(verification.stdout)
        print(verification.stderr)

    protection = subprocess.run(
        [
            sys.executable,
            "scripts/validate-branch-protection.py",
            "--remote",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    check(
        "Remote branch protection",
        protection.returncode == 0,
    )

    if protection.returncode != 0:
        print(protection.stdout)
        print(protection.stderr)

    candidate = subprocess.run(
        [
            sys.executable,
            "scripts/validate-release-candidate.py",
            "--stage",
            "final",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    check(
        "Final artifact validation",
        candidate.returncode == 0,
    )

    if candidate.returncode != 0:
        print(candidate.stdout)
        print(candidate.stderr)

    passed = 0

    for label, successful in checks:

        result = "PASS" if successful else "FAIL"

        print(f"{label:<65} {result}")

        if successful:
            passed += 1

    failed = len(checks) - passed

    print("-" * 85)
    print(f"Total checks : {len(checks)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print("=" * 85)

    if failed:
        print("PRE-PUBLICATION AUDIT FAILED")
        return 1

    print("PRE-PUBLICATION AUDIT PASSED")
    print("Publication remains disabled.")
    print("Signing configuration still requires verification.")

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except subprocess.CalledProcessError as error:

        print(f"Command failed: {error.cmd}")
        print(error.stderr)
        sys.exit(1)

    except (
        OSError,
        ValueError,
        KeyError,
        ET.ParseError,
    ) as error:

        print(f"AUDIT FAILED: {error}")
        sys.exit(1)