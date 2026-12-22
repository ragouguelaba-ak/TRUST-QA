#!/usr/bin/env python3

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET


REPOSITORY = "https://repo.maven.apache.org/maven2"


DEPENDENCIES = [

    (
        "org.testcontainers",
        "testcontainers",
        "2.0.5"
    ),

    (
        "com.github.docker-java",
        "docker-java-transport-zerodep",
        "3.7.1"
    ),

    (
        "com.github.docker-java",
        "docker-java-transport-httpclient5",
        "3.7.1"
    ),

    (
        "io.qameta.allure",
        "allure-jupiter",
        "2.35.4"
    ),

    (
        "org.apache.httpcomponents.client5",
        "httpclient5",
        "5.5.1"
    ),

    (
        "org.apache.httpcomponents.core5",
        "httpcore5",
        "5.3.6"
    ),

    (
        "org.owasp",
        "dependency-check-maven",
        "12.2.2"
    )
]


def version_key(version):

    return tuple(
        int(part)
        for part in version.split(".")
    )


def latest_version(group, artifact):

    path = group.replace(".", "/")

    url = (
        f"{REPOSITORY}/{path}/"
        f"{artifact}/maven-metadata.xml"
    )

    with urllib.request.urlopen(
        url,
        timeout=30
    ) as response:

        root = ET.fromstring(response.read())

    versions = [

        element.text.strip()

        for element in root.findall(
            "./versioning/versions/version"
        )

        if element.text
        and re.fullmatch(
            r"\d+(?:\.\d+)+",
            element.text.strip()
        )
    ]

    if not versions:
        raise ValueError("No stable numeric version found")

    return max(versions, key=version_key)


def main():

    errors = 0

    print("=" * 92)

    print("TRUST-QA SECURITY DEPENDENCY VERSION CHECK")

    print("=" * 92)

    print(
        f"{'Artifact':<44}"
        f"{'Current':<14}"
        f"{'Latest':<14}"
        f"{'Status':<18}"
    )

    print("-" * 92)

    for group, artifact, current in DEPENDENCIES:

        try:

            latest = latest_version(group, artifact)

            status = (
                "UPDATE AVAILABLE"
                if version_key(latest) > version_key(current)
                else "CURRENT"
            )

            print(
                f"{artifact:<44}"
                f"{current:<14}"
                f"{latest:<14}"
                f"{status:<18}"
            )

        except (
            OSError,
            ValueError,
            ET.ParseError
        ) as error:

            errors += 1

            print(f"{artifact}: ERROR - {error}")

    print("=" * 92)

    print(
        "Availability does not guarantee compatibility "
        "or security remediation."
    )

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())