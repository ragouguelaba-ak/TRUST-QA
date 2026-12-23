#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(git rev-parse --show-toplevel)"

cd "$ROOT"

EXPECTED_BRANCH="feature/sprint-3-release-preparation"

BRANCH="$(git branch --show-current)"

POLICY="config/release/release-policy.json"

MODE="${1:-dry-run}"

fail() {
    echo
    echo "ERROR: $*" >&2
    exit 1
}

case "$MODE" in

    dry-run|prepare)
        ;;

    *)
        fail "Usage: $0 [dry-run|prepare]"
        ;;

esac

echo "=========================================================="
echo "TRUST-QA RELEASE CANDIDATE PREPARATION"
echo "=========================================================="

echo "Branch: $BRANCH"
echo "Mode: $MODE"

[[ "$BRANCH" == "$EXPECTED_BRANCH" ]] ||
    fail "Unexpected release preparation branch"

echo
echo "[1/8] Reading release policy"

CANDIDATE="$(
    python3 -c '
import json
from pathlib import Path

policy = json.loads(
    Path("config/release/release-policy.json").read_text()
)

if policy["publication_enabled"] is not False:
    raise SystemExit("Publication must be disabled")

print(policy["candidate_version"])
'
)"

CURRENT="$(python3 scripts/project-version.py get)"

echo "Current version: $CURRENT"
echo "Candidate version: $CANDIDATE"

echo
echo "[2/8] Validating release version"

python3 scripts/project-version.py validate "$CANDIDATE"

if [[ "$CURRENT" != "0.3.0-SNAPSHOT" &&
      "$CURRENT" != "$CANDIDATE" ]]; then

    fail "Unexpected starting version: $CURRENT"
fi

echo
echo "[3/8] Auditing repository"

python3 scripts/repository-audit.py

echo
echo "[4/8] Validating repository governance"

python3 scripts/validate-workflow-bootstrap.py

python3 scripts/validate-workflow-triggers.py

python3 scripts/validate-branch-protection.py

if [[ "$MODE" == "dry-run" ]]; then

    echo
    echo "PREPARATION DRY RUN PASSED"
    echo "No project version was modified."

    exit 0
fi

[[ -z "$(git status --porcelain)" ]] ||
    fail "Commit preparation files before updating the version"

echo
echo "[5/8] Preparing patched Docker transport"

bash scripts/bootstrap-docker-transport.sh

echo
echo "[6/8] Updating Maven version"

python3 scripts/project-version.py set "$CANDIDATE"

echo
echo "[7/8] Executing regression verification"

mvn -B -ntp clean verify

python3 scripts/test-summary.py

python3 scripts/quality-gate.py

python3 scripts/allure-quality-gate.py

echo
echo "[8/8] Validating release candidate"

python3 scripts/validate-release-candidate.py

echo
echo "=========================================================="
echo "RELEASE CANDIDATE BUILD PASSED"
echo "=========================================================="

echo "Candidate: $CANDIDATE"

echo "Publication remains disabled."

echo "Full release rehearsal is still required."

git status --short