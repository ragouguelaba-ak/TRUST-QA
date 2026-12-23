#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(git rev-parse --show-toplevel)"

cd "$ROOT"

EXPECTED_BRANCH="fix/sprint-3-docker-transport-security"

REFERENCE_COMMIT="17a859f"

MODE="${1:-dry-run}"

fail() {
    echo
    echo "[ERROR] $*" >&2
    exit 1
}

echo "=========================================================="
echo "TRUST-QA SPRINT 3 MAIN INTEGRATION"
echo "=========================================================="

case "$MODE" in
    dry-run|apply)
        ;;
    *)
        fail "Usage: $0 [dry-run|apply]"
        ;;
esac

CURRENT_BRANCH="$(git branch --show-current)"

[[ "$CURRENT_BRANCH" == "$EXPECTED_BRANCH" ]] ||
    fail "Unexpected branch: $CURRENT_BRANCH"

echo "Branch: $CURRENT_BRANCH"
echo "Mode: $MODE"

echo
echo "[1/7] Checking working directory"

[[ -z "$(git status --porcelain)" ]] ||
    fail "Commit or safely store working directory changes first"

echo
echo "[2/7] Fetching remote branches"

git fetch origin --prune

MAIN="$(git rev-parse origin/main)"
CURRENT="$(git rev-parse HEAD)"

echo "Main: $MAIN"
echo "Current: $CURRENT"

echo
echo "[3/7] Checking existing ancestry"

if git merge-base --is-ancestor "$MAIN" HEAD
then
    echo "Main is already integrated."
    exit 0
fi

git merge-base --is-ancestor "$REFERENCE_COMMIT" HEAD ||
    fail "Reference commit is missing from current history"

echo
echo "[4/7] Comparing repository trees"

MAIN_TREE="$(git rev-parse "${MAIN}^{tree}")"

REFERENCE_TREE="$(
    git rev-parse "${REFERENCE_COMMIT}^{tree}"
)"

echo "Main tree: $MAIN_TREE"
echo "Reference tree: $REFERENCE_TREE"

if [[ "$MAIN_TREE" != "$REFERENCE_TREE" ]]; then

    echo
    echo "Different repository trees detected."

    git diff --stat "$MAIN" "$REFERENCE_COMMIT"

    fail "Manual merge review required"
fi

echo "PASS: Main matches an existing ancestor tree"

echo
echo "[5/7] Checking branch divergence"

git rev-list --left-right --count "$MAIN...HEAD"

if [[ "$MODE" == "dry-run" ]]; then

    echo
    echo "DRY RUN PASSED"
    echo "No branch history was modified."

    exit 0
fi

echo
echo "[6/7] Creating recovery branch"

BACKUP="backup/sprint3-$(date +%Y%m%d-%H%M%S)"

git branch "$BACKUP" HEAD

echo "Recovery branch: $BACKUP"

BEFORE_TREE="$(git rev-parse 'HEAD^{tree}')"

echo
echo "[7/7] Integrating equivalent main history"

git merge \
    --no-ff \
    -s ours \
    "$MAIN" \
    -m "Integrate equivalent Sprint 3 repository history from main"

AFTER_TREE="$(git rev-parse 'HEAD^{tree}')"

[[ "$BEFORE_TREE" == "$AFTER_TREE" ]] ||
    fail "Unexpected repository content modification"

git merge-base --is-ancestor "$MAIN" HEAD ||
    fail "Main ancestry verification failed"

echo
echo "=========================================================="
echo "MAIN INTEGRATION SUCCESSFUL"
echo "=========================================================="

echo "Previous tree: $BEFORE_TREE"
echo "Current tree: $AFTER_TREE"
echo "Recovery branch: $BACKUP"

git status