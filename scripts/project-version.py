#!/usr/bin/env python3

import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

POM = ROOT / "pom.xml"

NAMESPACE = {
    "m": "http://maven.apache.org/POM/4.0.0"
}

VERSION_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(?:-SNAPSHOT|-RC[1-9]\d*)?$"
)


def current_version():

    root = ET.parse(POM).getroot()

    version = root.find("m:version", NAMESPACE)

    if version is None or not version.text:
        raise ValueError("Project version missing from pom.xml")

    return version.text.strip()


def validate_version(version):

    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError(
            f"Unsupported project version: {version}"
        )


def classify(version):

    validate_version(version)

    if version.endswith("-SNAPSHOT"):
        return "SNAPSHOT"

    if "-RC" in version:
        return "RELEASE_CANDIDATE"

    return "RELEASE"


def set_version(version):

    validate_version(version)

    original = current_version()

    if original == version:
        print(f"Version already set to {version}")
        return

    subprocess.run(
        [
            "mvn",
            "-B",
            "-ntp",
            "org.codehaus.mojo:versions-maven-plugin:2.18.0:set",
            f"-DnewVersion={version}",
            "-DgenerateBackupPoms=false",
        ],
        cwd=ROOT,
        check=True,
    )

    updated = current_version()

    if updated != version:
        raise ValueError("Version update verification failed")

    print(f"Previous version: {original}")
    print(f"Current version: {updated}")


def main():

    parser = argparse.ArgumentParser(
        description="TRUST-QA Maven version management"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    commands.add_parser("get")
    commands.add_parser("info")

    validate = commands.add_parser("validate")
    validate.add_argument("version")

    update = commands.add_parser("set")
    update.add_argument("version")

    args = parser.parse_args()

    try:

        if args.command == "get":
            print(current_version())

        elif args.command == "info":

            version = current_version()

            print("=" * 60)
            print("TRUST-QA VERSION INFORMATION")
            print("=" * 60)
            print(f"Version : {version}")
            print(f"Type    : {classify(version)}")
            print(f"JAR     : trust-qa-{version}.jar")
            print("=" * 60)

        elif args.command == "validate":

            validate_version(args.version)

            print(f"Valid version: {args.version}")

        elif args.command == "set":

            set_version(args.version)

    except (
        ValueError,
        OSError,
        ET.ParseError,
        subprocess.CalledProcessError,
    ) as error:

        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())