#!/usr/bin/env python3

import json
import sys
import xml.etree.ElementTree as ET

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SBOM_DIR = ROOT / "target" / "sbom"

JSON_FILE = SBOM_DIR / "trust-qa-sbom.json"

XML_FILE = SBOM_DIR / "trust-qa-sbom.xml"

SUMMARY_FILE = SBOM_DIR / "summary.json"


FORBIDDEN_GROUPS = {
    "org.testcontainers",
    "org.mockito",
    "org.junit.jupiter",
    "org.junit.platform",
    "io.qameta.allure",
    "io.rest-assured",
    "com.github.docker-java"
}


REQUIRED_COMPONENTS = {
    ("org.springframework", "spring-core"),
    ("org.springframework.boot", "spring-boot"),
    ("org.postgresql", "postgresql"),
    ("org.flywaydb", "flyway-core")
}


def load_sbom():

    if not JSON_FILE.is_file():
        raise FileNotFoundError(JSON_FILE)

    if not XML_FILE.is_file():
        raise FileNotFoundError(XML_FILE)

    data = json.loads(
        JSON_FILE.read_text(encoding="utf-8")
    )

    xml_root = ET.parse(XML_FILE).getroot()

    expected_root = (
        "{http://cyclonedx.org/schema/bom/1.6}bom"
    )

    if xml_root.tag != expected_root:
        raise ValueError("Unexpected CycloneDX XML format")

    if data.get("bomFormat") != "CycloneDX":
        raise ValueError("Invalid CycloneDX JSON format")

    if data.get("specVersion") != "1.6":
        raise ValueError("Unexpected CycloneDX version")

    return data


def main():

    SUMMARY_FILE.unlink(missing_ok=True)

    try:
        data = load_sbom()

    except (
        OSError,
        ValueError,
        ET.ParseError,
        AttributeError
    ) as error:

        print(f"SBOM ERROR: {error}")

        return 2

    metadata = data.get("metadata") or {}

    project = metadata.get("component") or {}

    components = data.get("components") or []

    dependencies = data.get("dependencies") or []

    errors = []

    warnings = []

    if not components:
        errors.append("Empty component inventory")

    if project.get("name") != "trust-qa":
        errors.append("Unexpected project name")

    if not project.get("version"):
        errors.append("Missing project version")

    groups = Counter()

    types = Counter()

    component_ids = set()

    identifiers = set()

    missing_licenses = []

    print("=" * 85)
    print("TRUST-QA SOFTWARE BILL OF MATERIALS")
    print("=" * 85)

    print(f"Project          : {project.get('name')}")
    print(f"Version          : {project.get('version')}")
    print(f"Format           : {data.get('bomFormat')}")
    print(f"Specification    : {data.get('specVersion')}")
    print(f"Components       : {len(components)}")
    print(f"Dependency nodes : {len(dependencies)}")

    for component in components:

        group = component.get("group", "")

        name = component.get("name", "")

        version = component.get("version", "")

        component_type = component.get(
            "type",
            "unknown"
        )

        reference = component.get("bom-ref")

        groups[group] += 1

        types[component_type] += 1

        component_ids.add((group, name))

        identifier = f"{group}:{name}:{version}"

        if not name or not version:

            errors.append(
                f"Missing component metadata: {identifier}"
            )

        if group in FORBIDDEN_GROUPS:

            errors.append(
                f"Test dependency in runtime SBOM: {identifier}"
            )

        if not reference:

            errors.append(
                f"Missing bom-ref: {identifier}"
            )

        elif reference in identifiers:

            errors.append(
                f"Duplicate bom-ref: {reference}"
            )

        else:

            identifiers.add(reference)

        if not component.get("licenses"):

            missing_licenses.append(identifier)

    for group, name in sorted(REQUIRED_COMPONENTS):

        if (group, name) not in component_ids:

            errors.append(
                f"Required component missing: {group}:{name}"
            )

    if missing_licenses:

        warnings.append(
            f"{len(missing_licenses)} components "
            "have no reported license metadata"
        )

    print("-" * 85)
    print("COMPONENT TYPES")
    print("-" * 85)

    for name, count in types.most_common():
        print(f"{name:<55} {count:>8}")

    print("-" * 85)
    print("TOP DEPENDENCY GROUPS")
    print("-" * 85)

    for group, count in groups.most_common(15):
        print(f"{group:<55} {count:>8}")

    print("-" * 85)
    print("REQUIRED COMPONENTS")
    print("-" * 85)

    for group, name in sorted(REQUIRED_COMPONENTS):

        status = (
            "PASS"
            if (group, name) in component_ids
            else "FAIL"
        )

        print(f"{group}:{name}  {status}")

    print("-" * 85)

    for warning in warnings:
        print(f"WARNING: {warning}")

    for error in errors:
        print(f"ERROR: {error}")

    summary = {
        "project": project.get("name"),
        "version": project.get("version"),
        "format": data.get("bomFormat"),
        "specification": data.get("specVersion"),
        "components": len(components),
        "dependencyNodes": len(dependencies),
        "missingLicenses": missing_licenses,
        "warnings": warnings,
        "errors": errors,
        "passed": not errors
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("=" * 85)

    if errors:

        print("SBOM QUALITY GATE FAILED")

        return 1

    print("SBOM QUALITY GATE PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())