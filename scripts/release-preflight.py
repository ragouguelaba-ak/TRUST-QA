#!/usr/bin/env python3

import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [

    "pom.xml",

    "config/release/release.json",

    "config/security/dependency-check-suppressions.xml",

    "scripts/test-summary.py",

    "scripts/quality-gate.py",

    "scripts/allure-quality-gate.py",

    "scripts/mutation-summary.py",

    "scripts/security-dashboard.py",

    "scripts/run-security-checks.sh",

    "scripts/validate-suppressions.py",

    "scripts/sbom-summary.py",

    "scripts/run-performance.sh",

    "scripts/validate-version.py",

    "scripts/prepare-release.py",

    "scripts/verify-release.py",

    "scripts/test-release-tools.py",

    "scripts/release-check.sh",

    "scripts/sign-release.sh",

    "scripts/verify-signatures.sh",

    ".github/workflows/release.yml",

    ".github/release.yml",

    "docs/release/RELEASE_POLICY.md"
]


REQUIRED_TOOLS = [

    "java",
    "mvn",
    "python3",
    "git",
    "docker",
    "sha256sum",
    "bash"
]


def main():

    errors = []

    passed = 0

    print("=" * 85)
    print("TRUST-QA RELEASE PREFLIGHT VERIFICATION")
    print("=" * 85)

    print("\n[1] Required files\n")

    for name in REQUIRED_FILES:

        file = ROOT / name

        if file.is_file() and file.stat().st_size > 0:

            print(f"PASS  {name}")

            passed += 1

        else:

            errors.append(
                f"Missing or empty file: {name}"
            )

            print(f"FAIL  {name}")

    print("\n[2] Required tools\n")

    for tool in REQUIRED_TOOLS:

        location = shutil.which(tool)

        if location:

            print(f"PASS  {tool}: {location}")

            passed += 1

        else:

            errors.append(f"Missing tool: {tool}")

            print(f"FAIL  {tool}")

    print("\n[3] Configuration validation\n")

    try:

        config = json.loads(
            (
                ROOT
                / "config"
                / "release"
                / "release.json"
            ).read_text(encoding="utf-8")
        )

        if config["minimumTests"] < 218:
            raise ValueError("Test threshold below baseline")

        if config["minimumLineCoverage"] < 95:
            raise ValueError("Line coverage threshold too low")

        if config["minimumBranchCoverage"] < 85:
            raise ValueError("Branch coverage threshold too low")

        if config["minimumMutationScore"] < 90:
            raise ValueError("Mutation threshold too low")

        if config["maximumBlockingVulnerabilities"] != 0:
            raise ValueError("Blocking findings must be zero")

        if config["securityThreshold"] != 7.0:
            raise ValueError("Unexpected CVSS threshold")

        print("PASS  Release configuration")

        passed += 1

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError
    ) as error:

        errors.append(
            f"Release configuration: {error}"
        )

    try:

        ET.parse(ROOT / "pom.xml")

        print("PASS  Maven XML structure")

        passed += 1

    except (OSError, ET.ParseError) as error:

        errors.append(f"Maven XML: {error}")

    print("\n[4] Script syntax validation\n")

    for name in REQUIRED_FILES:

        file = ROOT / name

        if not file.is_file():
            continue

        if file.suffix == ".py":

            command = [
                sys.executable,
                "-m",
                "py_compile",
                str(file)
            ]

        elif file.suffix == ".sh":

            command = [
                "bash",
                "-n",
                str(file)
            ]

        else:
            continue

        try:

            result = subprocess.run(
                command,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:

                print(f"PASS  {name}")

                passed += 1

            else:

                errors.append(
                    f"Syntax error in {name}: "
                    f"{result.stderr.strip()}"
                )

        except OSError as error:

            errors.append(str(error))

    print("\n[5] Docker availability\n")

    for command in (
        ["docker", "info"],
        ["docker", "compose", "version"]
    ):

        try:

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:

                print(f"PASS  {' '.join(command)}")

                passed += 1

            else:

                errors.append(
                    f"Command failed: {' '.join(command)}"
                )

        except (
            OSError,
            subprocess.TimeoutExpired
        ) as error:

            errors.append(str(error))

    print("\n" + "=" * 85)

    print(f"Checks passed: {passed}")

    print(f"Errors: {len(errors)}")

    if errors:

        for error in errors:

            print(f"ERROR: {error}")

        print("RELEASE PREFLIGHT FAILED")

        return 1

    print("RELEASE PREFLIGHT PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())