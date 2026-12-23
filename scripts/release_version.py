#!/usr/bin/env python3

import re


NUMBER = r"(?:0|[1-9][0-9]*)"

BASE_VERSION = rf"{NUMBER}\.{NUMBER}\.{NUMBER}"

VERSION_PATTERN = re.compile(
    rf"{BASE_VERSION}(?:-SNAPSHOT|-RC[1-9][0-9]*)?"
)

FINAL_PATTERN = re.compile(BASE_VERSION)

CANDIDATE_PATTERN = re.compile(
    rf"{BASE_VERSION}-RC[1-9][0-9]*"
)

SNAPSHOT_PATTERN = re.compile(
    rf"{BASE_VERSION}-SNAPSHOT"
)


def validate_version(version):

    if not isinstance(version, str):
        raise ValueError("Version must be a string")

    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError(
            f"Invalid project version: {version}"
        )

    return version


def is_snapshot(version):

    return bool(
        SNAPSHOT_PATTERN.fullmatch(version)
    )


def is_candidate(version):

    return bool(
        CANDIDATE_PATTERN.fullmatch(version)
    )


def is_final(version):

    return bool(
        FINAL_PATTERN.fullmatch(version)
    )


def classify_version(version):

    validate_version(version)

    if is_snapshot(version):
        return "SNAPSHOT"

    if is_candidate(version):
        return "RELEASE_CANDIDATE"

    return "RELEASE"


def validate_release_version(
    version,
    mode="dry-run",
    tag=None,
):

    validate_version(version)

    if mode not in {"dry-run", "release"}:
        raise ValueError(
            f"Invalid release mode: {mode}"
        )

    if mode == "dry-run":
        return version

    if not is_final(version):
        raise ValueError(
            "Only final versions can be published"
        )

    expected_tag = f"v{version}"

    if tag != expected_tag:
        raise ValueError(
            f"Expected tag {expected_tag}, received {tag}"
        )

    return version