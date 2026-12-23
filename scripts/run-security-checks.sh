#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

REPORT_DIR="$ROOT/target/security"

mkdir -p "$REPORT_DIR"

echo "===================================================="
echo "TRUST-QA SECURITY VERIFICATION"
echo "===================================================="

echo
echo "[1/5] Checking environment"

command -v mvn >/dev/null
command -v python3 >/dev/null

echo
echo "Validating vulnerability suppression policy"

python3 scripts/validate-suppressions.py

mvn -version

echo
echo "[2/5] Validating Maven security profiles"

for scope in runtime full
do

    actual_scope="$(
        mvn -q \
            -Dstyle.color=never \
            -P"security-$scope" \
            help:evaluate \
            -Dexpression=security.scan.scope \
            -DforceStdout
    )"

    if [[ "$actual_scope" != "$scope" ]]; then

        echo "ERROR: Invalid Maven profile security-$scope"
        echo "Expected: $scope"
        echo "Received: $actual_scope"

        exit 2
    fi

    echo "Profile security-$scope verified"

done

runtime_status=0
full_status=0
dashboard_status=0

rm -f \
    "$REPORT_DIR/runtime/dependency-check-report.json" \
    "$REPORT_DIR/runtime/dependency-check-report.html" \
    "$REPORT_DIR/full/dependency-check-report.json" \
    "$REPORT_DIR/full/dependency-check-report.html" \
    "$REPORT_DIR/dashboard.json" \
    "$REPORT_DIR/dashboard.txt"

echo
echo "[3/5] Runtime dependency security scan"

mvn -B -ntp \
    -Psecurity-runtime \
    org.owasp:dependency-check-maven:check \
    2>&1 | tee "$REPORT_DIR/runtime.log" \
    || runtime_status=$?

echo
echo "[4/5] Full dependency security scan"

mvn -B -ntp \
    -Psecurity-full \
    org.owasp:dependency-check-maven:check \
    2>&1 | tee "$REPORT_DIR/full.log" \
    || full_status=$?

echo
echo "[5/5] Generating security dashboard"

python3 scripts/security-dashboard.py \
    2>&1 | tee "$REPORT_DIR/dashboard.txt" \
    || dashboard_status=$?

echo
echo "===================================================="
echo "SECURITY EXECUTION SUMMARY"
echo "===================================================="

echo "Runtime scan exit code : $runtime_status"
echo "Full scan exit code    : $full_status"
echo "Dashboard exit code    : $dashboard_status"

echo
echo "Reports available in:"
echo "$REPORT_DIR"

if (( runtime_status != 0 ||
      full_status != 0 ||
      dashboard_status != 0 )); then

    echo
    echo "SECURITY VERIFICATION FAILED"

    exit 1
fi

echo
echo "SECURITY VERIFICATION PASSED"

exit 0