#!/usr/bin/env python3

import argparse
import hashlib
import json
import sys
import zipfile

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT_DIR = (
    ROOT
    / "reports"
    / "security"
    / "docker-remediation"
)


EXPECTED_DEPENDENCIES = {

    (
        "org.apache.httpcomponents.client5",
        "httpclient5"
    ): "5.6.4",

    (
        "org.apache.httpcomponents.core5",
        "httpcore5"
    ): "5.4.3",

    (
        "org.apache.httpcomponents.core5",
        "httpcore5-h2"
    ): "5.4.3"
}


REQUIRED_CLASSES = [

    "com/github/dockerjava/zerodep/"
    "ZerodepDockerHttpClient.class",

    "com/github/dockerjava/zerodep/"
    "ApacheDockerHttpClientImpl.class",

    "com/github/dockerjava/zerodep/"
    "ZerodepDockerHttpClient$Builder.class",

    "com/github/dockerjava/zerodep/shaded/"
    "org/apache/hc/client5/http/impl/classic/"
    "CloseableHttpClient.class"
]


def calculate_checksum(file):

    digest = hashlib.sha256()

    with file.open("rb") as stream:

        for block in iter(
            lambda: stream.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


def read_properties(archive, group, artifact):

    path = (
        f"META-INF/maven/{group}/"
        f"{artifact}/pom.properties"
    )

    content = archive.read(path).decode("utf-8")

    properties = {}

    for line in content.splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if "=" in line:

            key, value = line.split("=", 1)

            properties[key.strip()] = value.strip()

    return properties


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "jar",
        type=Path
    )

    args = parser.parse_args()

    file = args.jar.resolve()

    if not file.is_file():

        print(f"ERROR: Missing JAR: {file}")

        return 2

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    errors = []

    dependencies = []

    print("=" * 85)

    print("TRUST-QA PATCHED DOCKER TRANSPORT VERIFICATION")

    print("=" * 85)

    print(f"Artifact: {file.name}")

    checksum = calculate_checksum(file)

    print(f"SHA-256: {checksum}")

    try:

        with zipfile.ZipFile(file) as archive:

            invalid = archive.testzip()

            if invalid is not None:

                raise ValueError(
                    f"Corrupted archive entry: {invalid}"
                )

            entries = archive.namelist()

            print("\nEmbedded HTTP dependencies")

            print("-" * 85)

            for coordinates, expected in (
                EXPECTED_DEPENDENCIES.items()
            ):

                group, artifact = coordinates

                properties = read_properties(
                    archive,
                    group,
                    artifact
                )

                actual = properties.get("version")

                passed = (
                    actual == expected
                    and properties.get("groupId") == group
                    and properties.get("artifactId") == artifact
                )

                status = "PASS" if passed else "FAIL"

                print(
                    f"{artifact:<25}"
                    f"Expected: {expected:<12}"
                    f"Actual: {str(actual):<12}"
                    f"{status}"
                )

                dependencies.append({
                    "group": group,
                    "artifact": artifact,
                    "expected": expected,
                    "actual": actual,
                    "passed": passed
                })

                if not passed:

                    errors.append(
                        f"Invalid dependency: {artifact}"
                    )

            print("\nRequired transport classes")

            print("-" * 85)

            for name in REQUIRED_CLASSES:

                if entries.count(name) != 1:

                    errors.append(
                        f"Missing or duplicated class: {name}"
                    )

                    print(f"FAIL: {name}")

                else:

                    print(f"PASS: {name}")

            unshaded = [

                entry for entry in entries

                if entry.startswith(
                    "org/apache/hc/"
                )

                and entry.endswith(".class")
            ]

            if unshaded:

                errors.append(
                    "Unrelocated Apache HTTP classes detected"
                )

    except (
        OSError,
        KeyError,
        ValueError,
        zipfile.BadZipFile
    ) as error:

        print(f"ERROR: {error}")

        return 2

    report = {
        "artifact": file.name,
        "sha256": checksum,
        "dependencies": dependencies,
        "errors": errors,
        "passed": not errors
    }

    output = (
        REPORT_DIR
        / "patched-transport-verification.json"
    )

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("=" * 85)

    if errors:

        for error in errors:
            print(f"ERROR: {error}")

        print("DOCKER TRANSPORT VERIFICATION FAILED")

        return 1

    print("DOCKER TRANSPORT VERIFICATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())