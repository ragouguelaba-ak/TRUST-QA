#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

echo "===================================================="
echo "TRUST-QA POSTGRESQL INTEGRATION TESTS"
echo "===================================================="

echo
echo "[1/5] Checking development tools"

for tool in mvn docker python3; do

    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "ERROR: $tool is unavailable."
        exit 1
    fi

done

mvn -version

echo
echo "[2/5] Checking Docker"

if ! docker info >/dev/null 2>&1; then
    echo "ERROR: Docker daemon is inaccessible."
    exit 1
fi

echo "Docker is available."

echo
echo "[3/5] Checking PostgreSQL image"

if ! docker image inspect postgres:17 >/dev/null 2>&1; then
    docker pull postgres:17
fi

echo
echo "[4/5] Running PostgreSQL integration tests"

TEST_CLASSES="PostgresContainerIT"
TEST_CLASSES+=",CourseRepositoryPostgresIT"
TEST_CLASSES+=",CoursePostgresApiIT"
TEST_CLASSES+=",CourseConcurrencyIT"

mvn -B --no-transfer-progress \
    clean test \
    "-Dtest=${TEST_CLASSES}" \
    -Dsurefire.failIfNoSpecifiedTests=true \
    -DfailIfNoTests=true

echo
echo "[5/5] Verifying PostgreSQL test reports"

python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET

expected = {
    "qa.course.integration.PostgresContainerIT": 15,
    "qa.course.integration.CourseRepositoryPostgresIT": 25,
    "qa.course.integration.CoursePostgresApiIT": 30,
    "qa.course.integration.CourseConcurrencyIT": 6,
}

directory = Path("target/surefire-reports")

total = 0
total_failures = 0
total_errors = 0
total_skipped = 0

problems = []

for class_name, expected_count in expected.items():

    report = directory / f"TEST-{class_name}.xml"

    if not report.exists():
        problems.append(f"Missing report: {class_name}")
        continue

    root = ET.parse(report).getroot()

    tests = int(root.attrib["tests"])
    failures = int(root.attrib["failures"])
    errors = int(root.attrib["errors"])
    skipped = int(root.attrib["skipped"])

    total += tests
    total_failures += failures
    total_errors += errors
    total_skipped += skipped

    print()
    print(class_name)
    print(f"  Tests    : {tests}")
    print(f"  Failures : {failures}")
    print(f"  Errors   : {errors}")
    print(f"  Skipped  : {skipped}")

    if tests != expected_count:
        problems.append(
            f"{class_name}: expected {expected_count}, got {tests}"
        )

    if failures or errors or skipped:
        problems.append(
            f"{class_name}: failures, errors or skipped tests detected"
        )

print()
print("=" * 55)
print("POSTGRESQL AUTOMATED TEST SUMMARY")
print("=" * 55)

passed = total - total_failures - total_errors - total_skipped

print(f"Total tests : {total}")
print(f"Passed      : {passed}")
print(f"Failures    : {total_failures}")
print(f"Errors      : {total_errors}")
print(f"Skipped     : {total_skipped}")

if total:
    print(f"Pass rate   : {passed / total * 100:.2f}%")

if total != sum(expected.values()):
    problems.append("Unexpected PostgreSQL test count.")

if problems:
    for problem in problems:
        print(f"ERROR: {problem}")

    raise SystemExit(1)

print()
print("All PostgreSQL integration tests passed.")
PY

echo
echo "===================================================="
echo "POSTGRESQL QUALITY VALIDATION SUCCESSFUL"
echo "===================================================="