#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

MAX_FILE_SIZE = 5 * 1024 * 1024

GENERATED_DIRECTORIES = (
    "target/",
    "build/",
    "node_modules/",
    "allure-results/",
    "allure-report/",
    "__pycache__/",
)

GENERATED_EXTENSIONS = (
    ".class",
    ".pyc",
    ".exec",
    ".dump",
    ".dumpstream",
)

LOCAL_FILES = {
    ".env",
    ".env.local",
    ".env.production",
    "application-local.yml",
    "application-local.properties",
    "id_rsa",
    "id_ed25519",
}

ARCHIVE_EXTENSIONS = (
    ".jar",
    ".war",
    ".zip",
    ".tar.gz",
)

ALLOWED_FILES = {
    ".mvn/wrapper/maven-wrapper.jar",
}


def tracked_files():

    output = subprocess.check_output(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
    )

    return [
        item.decode("utf-8", errors="surrogateescape")
        for item in output.split(b"\0")
        if item
    ]


def audit_file(relative):

    errors = []
    warnings = []

    path = ROOT / relative

    if relative in ALLOWED_FILES:
        return errors, warnings

    if path.is_symlink():
        warnings.append("Symbolic link requires review")
        return errors, warnings

    if not path.is_file():
        errors.append("Tracked file missing")
        return errors, warnings

    if relative.startswith(GENERATED_DIRECTORIES):
        errors.append("Generated directory tracked")

    if relative.endswith(GENERATED_EXTENSIONS):
        errors.append("Generated binary tracked")

    if path.name in LOCAL_FILES:
        errors.append("Potentially sensitive local file")

    if relative.endswith(ARCHIVE_EXTENSIONS):
        warnings.append("Archive requires review")

    if relative.startswith("reports/performance/"):
        warnings.append("Performance output tracked")

    size = path.stat().st_size

    if size > MAX_FILE_SIZE:
        warnings.append(
            f"Large file: {size / 1024 / 1024:.2f} MB"
        )

    return errors, warnings


def main():

    files = tracked_files()

    errors = []
    warnings = []

    total_bytes = 0

    print("=" * 80)
    print("TRUST-QA REPOSITORY AUDIT")
    print("=" * 80)

    for relative in files:

        path = ROOT / relative

        if path.is_file() and not path.is_symlink():
            total_bytes += path.stat().st_size

        file_errors, file_warnings = audit_file(relative)

        for message in file_errors:
            errors.append((relative, message))

        for message in file_warnings:
            warnings.append((relative, message))

    for path, message in errors:
        print(f"[ERROR] {path}")
        print(f"        {message}")

    for path, message in warnings:
        print(f"[WARN]  {path}")
        print(f"        {message}")

    print("-" * 80)
    print(f"Tracked files  : {len(files)}")
    print(f"Tracked size   : {total_bytes / 1024 / 1024:.2f} MB")
    print(f"Errors         : {len(errors)}")
    print(f"Warnings       : {len(warnings)}")
    print("=" * 80)

    if errors:
        print("REPOSITORY AUDIT FAILED")
        return 1

    print("REPOSITORY AUDIT PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())