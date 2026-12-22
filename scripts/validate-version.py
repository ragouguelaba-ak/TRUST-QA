#!/usr/bin/env python3

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "config" / "release" / "release.json"

POM = ROOT / "pom.xml"

NS = {
    "m": "http://maven.apache.org/POM/4.0.0"
}

VERSION_PATTERN = re.compile(
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(-SNAPSHOT)?"
)


def load_project():

    root = ET.parse(POM).getroot()

    artifact = root.findtext(
        "m:artifactId",
        namespaces=NS
    )

    version = root.findtext(
        "m:version",
        namespaces=NS
    )

    group = root.findtext(
        "m:groupId",
        namespaces=NS
    )

    if not artifact or not version or not group:
        raise ValueError("Missing Maven project coordinates")

    return {
        "artifact": artifact.strip(),
        "version": version.strip(),
        "group": group.strip()
    }


def validate(version, mode, tag, prefix="v"):

    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError(
            f"Invalid project version: {version}"
        )

    snapshot = version.endswith("-SNAPSHOT")

    if mode == "release":

        if snapshot:
            raise ValueError(
                "Snapshot versions cannot be published"
            )

        expected_tag = f"{prefix}{version}"

        if tag != expected_tag:
            raise ValueError(
                f"Expected tag {expected_tag}, received {tag}"
            )

    return not snapshot


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["dry-run", "release"],
        default="dry-run"
    )

    parser.add_argument(
        "--tag",
        default=""
    )

    args = parser.parse_args()

    try:

        config = json.loads(
            CONFIG.read_text(encoding="utf-8")
        )

        project = load_project()

        if project["artifact"] != config["project"]:
            raise ValueError("Unexpected project artifact")

        if project["group"] != config["groupId"]:
            raise ValueError("Unexpected Maven group")

        stable = validate(
            project["version"],
            args.mode,
            args.tag,
            config["tagPrefix"]
        )

    except (
        OSError,
        ValueError,
        KeyError,
        ET.ParseError
    ) as error:

        print(f"VERSION VALIDATION FAILED: {error}")

        return 1

    print("=" * 70)
    print("TRUST-QA RELEASE VERSION VALIDATION")
    print("=" * 70)

    print(f"Project       : {project['artifact']}")
    print(f"Group         : {project['group']}")
    print(f"Version       : {project['version']}")
    print(f"Mode          : {args.mode}")
    print(f"Stable version: {stable}")
    print(f"Git tag       : {args.tag or 'Not required'}")

    print("=" * 70)

    print("VERSION VALIDATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())