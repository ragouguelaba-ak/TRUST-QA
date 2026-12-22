#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

REPORT_DIR="$ROOT/target/sbom"

mkdir -p "$REPORT_DIR"

echo "===================================================="
echo "TRUST-QA SOFTWARE BILL OF MATERIALS"
echo "===================================================="

echo
echo "[1/5] Checking environment"

command -v mvn >/dev/null

command -v python3 >/dev/null

command -v sha256sum >/dev/null

echo
echo "[2/5] Removing previous generated SBOM files"

rm -f \
    "$REPORT_DIR/trust-qa-sbom.json" \
    "$REPORT_DIR/trust-qa-sbom.xml" \
    "$REPORT_DIR/summary.json" \
    "$REPORT_DIR/summary.txt" \
    "$REPORT_DIR/SHA256SUMS"

echo
echo "[3/5] Generating CycloneDX SBOM"

mvn -B -ntp \
    org.cyclonedx:cyclonedx-maven-plugin:makeBom

echo
echo "[4/5] Validating SBOM"

python3 scripts/sbom-summary.py \
    | tee "$REPORT_DIR/summary.txt"

echo
echo "[5/5] Generating artifact checksums"

(
    cd "$REPORT_DIR"

    sha256sum \
        trust-qa-sbom.json \
        trust-qa-sbom.xml \
        > SHA256SUMS

    sha256sum -c SHA256SUMS
)

echo
echo "===================================================="
echo "SBOM GENERATION SUCCESSFUL"
echo "===================================================="

echo "Reports available in:"

echo "$REPORT_DIR"

ls -lh "$REPORT_DIR"