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
    -Dtest=PostgresContainerIT \
    -Dsurefire.failIfNoSpecifiedTests=true \
    -DfailIfNoTests=true

echo
echo "[5/5] Verifying test execution"

python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET

report = Path(
    "target/surefire-reports/"
    "TEST-qa.course.integration.PostgresContainerIT.xml"
)

if not report.exists():
    raise SystemExit(
        "ERROR: PostgreSQL test report was not generated."
    )

root = ET.parse(report).getroot()

tests = int(root.attrib["tests"])
failures = int(root.attrib["failures"])
errors = int(root.attrib["errors"])
skipped = int(root.attrib["skipped"])

print(f"Tests    : {tests}")
print(f"Failures : {failures}")
print(f"Errors   : {errors}")
print(f"Skipped  : {skipped}")

if tests != 15:
    raise SystemExit(
        f"ERROR: Expected 15 tests, received {tests}."
    )

if failures or errors or skipped:
    raise SystemExit(
        "ERROR: PostgreSQL quality checks failed."
    )

print("All PostgreSQL integration tests passed.")
PY

echo
echo "===================================================="
echo "POSTGRESQL TEST VALIDATION SUCCESSFUL"
echo "===================================================="