#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
import sys

from pathlib import Path
from release_version import VERSION_PATTERN


ROOT = Path(__file__).resolve().parents[1]


def digest(file):

    result = hashlib.sha256()

    with file.open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b""
        ):

            result.update(block)

    return result.hexdigest()


def verify(directory, expected_commit=None):

    metadata_file = directory / "release-metadata.json"

    checksum_file = directory / "SHA256SUMS"

    for file in (metadata_file, checksum_file):

        if not file.is_file() or file.is_symlink():
            raise ValueError(
                f"Missing or invalid file: {file.name}"
            )

    metadata = json.loads(
        metadata_file.read_text(encoding="utf-8")
    )

    if metadata["project"] != "trust-qa":
        raise ValueError("Wrong project")

    version = metadata["version"]

    if not re.fullmatch(
        VERSION_PATTERN,
        version
    ):
        raise ValueError("Invalid version")

    if expected_commit:

        if metadata["commit"] != expected_commit:
            raise ValueError("Commit mismatch")

    expected = {
        f"trust-qa-{version}.jar",
        "trust-qa-sbom.json",
        "trust-qa-sbom.xml",
        "release-metadata.json"
    }

    manifest = {}

    for line in checksum_file.read_text(
        encoding="utf-8"
    ).splitlines():

        match = re.fullmatch(
            r"([a-f0-9]{64})  ([A-Za-z0-9._-]+)",
            line
        )

        if not match:
            raise ValueError("Malformed checksum entry")

        checksum, name = match.groups()

        if name in manifest:
            raise ValueError(
                f"Duplicate checksum: {name}"
            )

        manifest[name] = checksum

    if set(manifest) != expected:
        raise ValueError(
            "Checksum inventory does not match expected files"
        )

    for name, expected_hash in manifest.items():

        file = directory / name

        if not file.is_file() or file.is_symlink():
            raise ValueError(f"Invalid artifact: {name}")

        if digest(file) != expected_hash:
            raise ValueError(
                f"Checksum mismatch: {name}"
            )

        print(f"PASS: {name}")

    artifacts = metadata["artifacts"]

    artifact_names = {
        artifact["name"]
        for artifact in artifacts
    }

    if (
        len(artifacts) != 3
        or artifact_names != expected - {"release-metadata.json"}
    ):
        raise ValueError("Invalid artifact inventory")

    for artifact in artifacts:

        name = artifact["name"]

        file = directory / name

        if artifact["sha256"] != manifest[name]:
            raise ValueError(
                f"Metadata checksum mismatch: {name}"
            )

        if artifact["size"] != file.stat().st_size:
            raise ValueError(
                f"Artifact size mismatch: {name}"
            )

    sbom = json.loads(
        (directory / "trust-qa-sbom.json").read_text(
            encoding="utf-8"
        )
    )

    component = sbom["metadata"]["component"]

    if component["version"] != version:
        raise ValueError("SBOM version mismatch")

    if component["name"] != "trust-qa":
        raise ValueError("SBOM project mismatch")

    print("RELEASE INTEGRITY VERIFIED")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--directory",
        type=Path,
        default=ROOT / "target" / "release"
    )

    parser.add_argument("--commit")

    args = parser.parse_args()

    try:

        verify(args.directory, args.commit)

        return 0

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError
    ) as error:

        print(f"RELEASE VERIFICATION FAILED: {error}")

        return 1


if __name__ == "__main__":
    sys.exit(main())