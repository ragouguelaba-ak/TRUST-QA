#!/usr/bin/env python3

import hashlib
import json
import sys
import zipfile

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT_DIR = ROOT / "reports" / "security" / "allure"

DEPENDENCIES = REPORT_DIR / "dependencies"

OUTPUT = REPORT_DIR / "inventory.json"


GENERATOR_MARKERS = (
    "ReportGenerator.class",
    "Allure2Plugin.class",
    "XcTestPlugin.class",
    "AttachmentReader.class",
    "allure-generator/"
)


def calculate_checksum(file):

    digest = hashlib.sha256()

    with file.open("rb") as stream:

        for block in iter(
            lambda: stream.read(65536),
            b""
        ):
            digest.update(block)

    return digest.hexdigest()


def inspect_jar(file):

    with zipfile.ZipFile(file) as archive:

        invalid = archive.testzip()

        if invalid is not None:

            raise ValueError(
                f"Invalid archive member: {invalid}"
            )

        entries = archive.namelist()

        classes = [
            item for item in entries
            if item.endswith(".class")
        ]

        markers = [
            item for item in entries
            if any(
                marker.lower() in item.lower()
                for marker in GENERATOR_MARKERS
            )
        ]

        nested_jars = [
            item for item in entries
            if item.endswith(".jar")
        ]

        return {
            "artifact": file.name,
            "sha256": calculate_checksum(file),
            "classes": len(classes),
            "generatorMarkers": markers,
            "nestedJars": nested_jars
        }


def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    files = sorted(
        DEPENDENCIES.glob("*.jar")
    )

    if not files:

        print("ERROR: No Allure dependencies found.")

        return 2

    inventory = []

    review_required = False

    print("=" * 90)

    print("TRUST-QA ALLURE DEPENDENCY INVENTORY")

    print("=" * 90)

    for file in files:

        try:

            result = inspect_jar(file)

        except (
            OSError,
            zipfile.BadZipFile,
            ValueError
        ) as error:

            print(f"ERROR: {error}")

            return 2

        inventory.append(result)

        print(f"Artifact : {result['artifact']}")

        print(f"Classes  : {result['classes']}")

        print(f"SHA-256  : {result['sha256']}")

        print(
            "Generator markers : "
            f"{len(result['generatorMarkers'])}"
        )

        print(
            "Nested JARs       : "
            f"{len(result['nestedJars'])}"
        )

        if (
            result["generatorMarkers"]
            or result["nestedJars"]
            or file.name.startswith("allure-generator-")
        ):

            review_required = True

            print("Status: MANUAL REVIEW REQUIRED")

            for marker in result["generatorMarkers"]:
                print(f"  {marker}")

            for jar in result["nestedJars"]:
                print(f"  {jar}")

        else:

            print("Status: NO SELECTED MARKERS FOUND")

        print("-" * 90)

    OUTPUT.write_text(
        json.dumps(inventory, indent=2),
        encoding="utf-8"
    )

    print(f"Dependencies inspected: {len(inventory)}")

    print(f"Evidence saved to: {OUTPUT}")

    print("=" * 90)

    if review_required:

        print("ADDITIONAL REVIEW REQUIRED")

        return 1

    print("INVENTORY COLLECTION COMPLETED")

    return 0


if __name__ == "__main__":
    sys.exit(main())