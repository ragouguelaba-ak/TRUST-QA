#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

echo "===================================================="
echo "TRUST-QA POSTGRESQL INTEGRATION TESTS"
echo "===================================================="

echo
echo "[1/5] Checking Maven"

if ! command -v mvn >/dev/null 2>&1; then
    echo "ERROR: Maven is unavailable."
    exit 1
fi

mvn -version

echo
echo "[2/5] Checking Docker"

if ! command -v docker >/dev/null 2>&1; then
    echo "ERROR: Docker is unavailable."
    exit 1
fi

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

mvn -B --no-transfer-progress \
    clean test \
    -Dtest=PostgresContainerIT,CourseRepositoryPostgresIT \
    -Dsurefire.failIfNoSpecifiedTests=true \
    -DfailIfNoTests=true

echo
echo "[5/5] Verifying integration test reports"

python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET

expected = {
    "qa.course.integration.PostgresContainerIT": 15,
    "qa.course.integration.CourseRepositoryPostgresIT": 25,
}

report_directory = Path("target/surefire-reports")

total = 0
problems = []

for class_name, expected_count in expected.items():

    report = report_directory / f"TEST-{class_name}.xml"

    if not report.exists():
        problems.append(f"Missing report: {class_name}")
        continue

    root = ET.parse(report).getroot()

    tests = int(root.attrib["tests"])
    failures = int(root.attrib["failures"])
    errors = int(root.attrib["errors"])
    skipped = int(root.attrib["skipped"])

    total += tests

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
            f"{class_name}: unsuccessful or skipped tests"
        )

print()
print(f"Total PostgreSQL tests: {total}")

if problems:
    for problem in problems:
        print(f"ERROR: {problem}")

    raise SystemExit(1)

print("All PostgreSQL integration tests passed.")
PY

echo
echo "===================================================="
echo "POSTGRESQL QUALITY VALIDATION SUCCESSFUL"
echo "===================================================="