#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

ITERATIONS="${1:-5}"

if ! [[ "$ITERATIONS" =~ ^[1-9][0-9]*$ ]]; then
    echo "ERROR: Iterations must be a positive integer."
    exit 1
fi

echo "===================================================="
echo "TRUST-QA CONCURRENCY STABILITY TESTING"
echo "===================================================="

echo
echo "Iterations: $ITERATIONS"
echo "Tests per iteration: 6"

for tool in mvn docker python3; do

    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "ERROR: $tool is unavailable."
        exit 1
    fi

done

if ! docker info >/dev/null 2>&1; then
    echo "ERROR: Docker daemon is inaccessible."
    exit 1
fi

echo
echo "Compiling project"

mvn -B --no-transfer-progress clean test-compile

RESULTS_DIR="target/concurrency-results"

mkdir -p "$RESULTS_DIR"

REPORT="target/surefire-reports/TEST-qa.course.integration.CourseConcurrencyIT.xml"

PASSED_RUNS=0

for ((i=1; i<=ITERATIONS; i++)); do

    echo
    echo "===================================================="
    echo "Iteration $i of $ITERATIONS"
    echo "===================================================="

    rm -f "$REPORT"

    LOG_FILE="$RESULTS_DIR/iteration-${i}.log"

    if ! mvn -B --no-transfer-progress \
        test \
        -Dtest=CourseConcurrencyIT \
        -Dsurefire.failIfNoSpecifiedTests=true \
        -DfailIfNoTests=true \
        >"$LOG_FILE" 2>&1; then

        echo "ERROR: Concurrency iteration $i failed."

        tail -n 80 "$LOG_FILE"

        exit 1

    fi

    python3 - "$REPORT" <<'PY'
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

report = Path(sys.argv[1])

if not report.exists():
    raise SystemExit("ERROR: Missing concurrency report.")

root = ET.parse(report).getroot()

tests = int(root.attrib["tests"])
failures = int(root.attrib["failures"])
errors = int(root.attrib["errors"])
skipped = int(root.attrib["skipped"])

print(f"Tests    : {tests}")
print(f"Failures : {failures}")
print(f"Errors   : {errors}")
print(f"Skipped  : {skipped}")

if tests != 6:
    raise SystemExit(
        f"ERROR: Expected 6 tests, received {tests}."
    )

if failures or errors or skipped:
    raise SystemExit("ERROR: Concurrency validation failed.")
PY

    cp "$REPORT" \
        "$RESULTS_DIR/iteration-${i}.xml"

    PASSED_RUNS=$((PASSED_RUNS + 1))

    echo "Iteration $i passed."

done

TOTAL_TESTS=$((PASSED_RUNS * 6))

echo
echo "===================================================="
echo "CONCURRENCY STABILITY SUMMARY"
echo "===================================================="

echo "Requested iterations : $ITERATIONS"
echo "Successful iterations: $PASSED_RUNS"
echo "Total test executions: $TOTAL_TESTS"
echo "Failures             : 0"
echo "Errors               : 0"
echo "Skipped              : 0"

echo
echo "All concurrency iterations passed."
echo "Reports: $RESULTS_DIR"