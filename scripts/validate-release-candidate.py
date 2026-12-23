#!/usr/bin/env python3

import json
import subprocess
import sys
import zipfile
from pathlib import Path
import argparse


ROOT = Path(__file__).resolve().parents[1]

POLICY_FILE = ROOT / "config" / "release" / "release-policy.json"


def project_version():

    return subprocess.check_output(
        [
            sys.executable,
            str(ROOT / "scripts" / "project-version.py"),
            "get",
        ],
        cwd=ROOT,
        text=True,
    ).strip()


def main():
    
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--stage",
        choices=["candidate", "final"],
        default="candidate",
    )

    args = parser.parse_args()

    try:

        policy = json.loads(
            POLICY_FILE.read_text(encoding="utf-8")
        )

        version = project_version()

        candidate = (
            policy["candidate_version"]
            if args.stage == "candidate"
            else policy["target_version"]
        )

        artifact = policy["artifact_id"]

        jar = ROOT / "target" / f"{artifact}-{version}.jar"

        errors = []

        print("=" * 75)
        print("TRUST-QA RELEASE CANDIDATE VALIDATION")
        print("=" * 75)

        print(f"Project version  : {version}")
        print(f"Expected version : {candidate}")

        if version != candidate:
            errors.append(
                f"Expected {candidate}, found {version}"
            )

        if policy["publication_enabled"] is not False:
            errors.append(
                "Publication must remain disabled during preparation"
            )

        print("-" * 75)

        for document in policy["required_documents"]:

            path = ROOT / document

            if not path.is_file() or path.stat().st_size == 0:
                errors.append(f"Missing document: {document}")
            else:
                print(f"[PASS] {document}")

        changelog = ROOT / "CHANGELOG.md"

        if changelog.exists():

            content = changelog.read_text(encoding="utf-8")

            target = policy["target_version"]

            if f"[{target}]" not in content:
                errors.append(
                    f"CHANGELOG missing version {target}"
                )

        if not jar.is_file():

            errors.append(f"Missing application JAR: {jar.name}")

        else:

            print(f"Artifact: {jar.name}")
            print(f"Size: {jar.stat().st_size / 1024 / 1024:.2f} MB")

            with zipfile.ZipFile(jar) as archive:

                corrupt = archive.testzip()

                if corrupt is not None:
                    errors.append(
                        f"Corrupt JAR entry: {corrupt}"
                    )

                entries = archive.namelist()

                if "META-INF/MANIFEST.MF" not in entries:
                    errors.append("Missing JAR manifest")

                if not any(
                    entry.startswith("BOOT-INF/classes/")
                    and entry.endswith(".class")
                    for entry in entries
                ):
                    errors.append(
                        "Missing Spring Boot application classes"
                    )

                prohibited = (
                    "testcontainers-",
                    "docker-java-",
                    "mockito-",
                    "allure-",
                    "junit-",
                )

                for entry in entries:

                    if not entry.startswith("BOOT-INF/lib/"):
                        continue

                    name = Path(entry).name.lower()

                    if name.startswith(prohibited):
                        errors.append(
                            f"Test dependency packaged: {name}"
                        )

        print("-" * 75)

        if errors:

            for error in errors:
                print(f"[FAIL] {error}")

            print("RELEASE CANDIDATE VALIDATION FAILED")
            return 1

        print("RELEASE CANDIDATE VALIDATION PASSED")
        return 0

    except (
        OSError,
        ValueError,
        KeyError,
        zipfile.BadZipFile,
        subprocess.CalledProcessError,
    ) as error:

        print(f"ERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())