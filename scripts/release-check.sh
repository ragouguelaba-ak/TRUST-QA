#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

MODE="${1:-dry-run}"

TAG="${2:-}"

echo "===================================================="
echo "TRUST-QA RELEASE CHECKS"
echo "===================================================="

echo "Mode: $MODE"
echo "Tag: ${TAG:-none}"

echo
echo "[1/11] Validating project version"

python3 scripts/validate-version.py \
    --mode "$MODE" \
    --tag "$TAG"

echo
echo "[2/11] Running clean regression build"

mvn -B -ntp clean verify

echo
echo "[3/11] Verifying automated tests"

python3 scripts/test-summary.py

python3 scripts/quality-gate.py

python3 scripts/allure-quality-gate.py

echo
echo "[4/11] Enforcing release coverage thresholds"

python3 -c '
import json
import xml.etree.ElementTree as ET
from pathlib import Path

config = json.loads(
    Path("config/release/release.json").read_text()
)

root = ET.parse("target/site/jacoco/jacoco.xml").getroot()

for metric, key in [
    ("LINE", "minimumLineCoverage"),
    ("BRANCH", "minimumBranchCoverage")
]:
    counter = root.find("./counter[@type=\"{}\"]".format(metric))

    if counter is None:
        raise SystemExit("Missing coverage metric: " + metric)

    covered = int(counter.get("covered"))
    missed = int(counter.get("missed"))

    if covered + missed == 0:
        raise SystemExit("Empty coverage metric: " + metric)

    score = 100 * covered / (covered + missed)

    print("{} coverage: {:.2f}%".format(metric, score))

    if score < config[key]:
        raise SystemExit("Coverage threshold failed")
'

echo
echo "[5/11] Executing mutation testing"

mvn -B -ntp test-compile \
    org.pitest:pitest-maven:mutationCoverage

python3 scripts/mutation-summary.py

echo
echo "[6/11] Verifying SBOM"

python3 scripts/sbom-summary.py

echo
echo "[7/11] Preparing candidate artifacts"

python3 scripts/prepare-release.py \
    --mode "$MODE" \
    --tag "$TAG"

echo
echo "[8/11] Verifying release integrity"

python3 scripts/verify-release.py \
    --commit "$(git rev-parse HEAD)"

echo
echo "[9/11] Testing release automation"

echo "Testing shared version policy"

python3 scripts/test_release_version.py

echo "Testing release validation and artifact integrity"

python3 scripts/test-release-tools.py

echo
echo "[10/11] Running performance smoke test"

bash scripts/run-performance.sh smoke

echo
echo "[11/11] Executing release security gates"

python3 scripts/validate-suppressions.py

bash scripts/run-security-checks.sh

python3 scripts/verify-release.py \
    --commit "$(git rev-parse HEAD)"

echo
echo "===================================================="
echo "ALL RELEASE CHECKS PASSED"
echo "===================================================="