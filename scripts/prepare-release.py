#!/usr/bin/env python3

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

TARGET = ROOT / "target"

RELEASE = TARGET / "release"

SBOM = TARGET / "sbom"

CONFIG = ROOT / "config" / "release" / "release.json"

NS = {
    "m": "http://maven.apache.org/POM/4.0.0"
}


def checksum(file):

    digest = hashlib.sha256()

    with file.open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


def git_commit():

    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True
    ).strip()


def verify_jar(file):

    with zipfile.ZipFile(file) as archive:

        entries = archive.namelist()

        if "META-INF/MANIFEST.MF" not in entries:
            raise ValueError("JAR manifest missing")

        if not any(
            entry.startswith("BOOT-INF/classes/")
            for entry in entries
        ):

            raise ValueError("Spring Boot classes missing")

        if not any(
            entry.startswith("BOOT-INF/lib/")
            for entry in entries
        ):

            raise ValueError("Application libraries missing")

        invalid = archive.testzip()

        if invalid is not None:
            raise ValueError(
                f"Invalid JAR entry: {invalid}"
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["dry-run", "release"],
        default="dry-run"
    )

    parser.add_argument("--tag", default="")

    args = parser.parse_args()

    subprocess.run(
        [
            sys.executable,
            "scripts/validate-version.py",
            "--mode",
            args.mode,
            "--tag",
            args.tag
        ],
        cwd=ROOT,
        check=True
    )

    config = json.loads(
        CONFIG.read_text(encoding="utf-8")
    )

    pom = ET.parse(ROOT / "pom.xml").getroot()

    version = pom.findtext(
        "m:version",
        namespaces=NS
    ).strip()

    project = config["project"]

    jar = TARGET / f"{project}-{version}.jar"

    json_sbom = SBOM / "trust-qa-sbom.json"

    xml_sbom = SBOM / "trust-qa-sbom.xml"

    sources = [jar, json_sbom, xml_sbom]

    for source in sources:

        if not source.is_file() or source.is_symlink():
            raise ValueError(
                f"Missing or invalid artifact: {source}"
            )

        if source.stat().st_size == 0:
            raise ValueError(
                f"Empty artifact: {source}"
            )

    verify_jar(jar)

    inventory = json.loads(
        json_sbom.read_text(encoding="utf-8")
    )

    component = inventory["metadata"]["component"]

    if component.get("version") != version:
        raise ValueError("SBOM and Maven versions differ")

    if component.get("name") != project:
        raise ValueError("SBOM and project names differ")

    ET.parse(xml_sbom)

    if RELEASE.is_symlink():
        raise ValueError("Invalid release directory")

    if RELEASE.exists():
        shutil.rmtree(RELEASE)

    RELEASE.mkdir(parents=True)

    artifacts = []

    for source in sources:

        destination = RELEASE / source.name

        shutil.copy2(source, destination)

        artifacts.append({
            "name": destination.name,
            "size": destination.stat().st_size,
            "sha256": checksum(destination)
        })

    metadata = {
        "project": project,
        "version": version,
        "mode": args.mode,
        "tag": args.tag or None,
        "commit": git_commit(),
        "repository": config["repository"],
        "generatedAt": datetime.now(
            timezone.utc
        ).isoformat(),
        "artifacts": artifacts
    }

    metadata_file = RELEASE / "release-metadata.json"

    metadata_file.write_text(
        json.dumps(metadata, indent=2) + "\n",
        encoding="utf-8"
    )

    files = sorted(RELEASE.iterdir())

    checksums = RELEASE / "SHA256SUMS"

    with checksums.open(
        "w",
        encoding="utf-8"
    ) as stream:

        for file in files:

            stream.write(
                f"{checksum(file)}  {file.name}\n"
            )

    print("=" * 75)
    print("TRUST-QA RELEASE CANDIDATE")
    print("=" * 75)

    print(f"Version: {version}")
    print(f"Mode: {args.mode}")
    print(f"Commit: {metadata['commit']}")

    for file in sorted(RELEASE.iterdir()):

        print(
            f"{file.name:<50}"
            f"{file.stat().st_size:>15,} bytes"
        )

    print("=" * 75)
    print("RELEASE CANDIDATE PREPARED")
    print("Publication requires successful release gates.")

    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        ET.ParseError,
        zipfile.BadZipFile,
        subprocess.CalledProcessError
    ) as error:

        print(f"RELEASE PREPARATION FAILED: {error}")

        sys.exit(1)