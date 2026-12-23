#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(git rev-parse --show-toplevel)"

cd "$ROOT"

echo "=========================================================="
echo "TRUST-QA BRANCH ANCESTRY VERIFICATION"
echo "=========================================================="

git fetch origin --prune

CURRENT_BRANCH="$(git branch --show-current)"
CURRENT_COMMIT="$(git rev-parse --short HEAD)"

echo "Current branch: $CURRENT_BRANCH"
echo "Current commit: $CURRENT_COMMIT"
echo

FAILED=0

check_ancestor() {

    local branch="$1"
    local label="$2"

    if ! git rev-parse --verify \
        "${branch}^{commit}" >/dev/null 2>&1
    then
        echo "[ERROR] Missing branch: $branch"
        FAILED=1
        return
    fi

    if git merge-base --is-ancestor "$branch" HEAD
    then
        echo "[PASS] $label is included"
    else
        echo "[REVIEW] $label is not a direct ancestor"

        echo "Commits requiring comparison:"

        git log \
            --oneline \
            --cherry-pick \
            --left-only \
            "$branch...HEAD"

        FAILED=1
    fi

    echo
}

check_ancestor \
    "origin/feature/sprint-3-testcontainers" \
    "PR #2 - Testcontainers"

check_ancestor \
    "origin/feature/sprint-3-performance" \
    "PR #4 - Performance testing"

check_ancestor \
    "origin/main" \
    "Latest main"

echo "=========================================================="
echo "BRANCH DIVERGENCE"
echo "=========================================================="

read -r BEHIND AHEAD < <(
    git rev-list --left-right --count origin/main...HEAD
)

echo "Behind main: $BEHIND"
echo "Ahead of main: $AHEAD"

echo
echo "Common ancestor:"

git merge-base origin/main HEAD

echo
echo "=========================================================="

if [[ "$FAILED" -ne 0 ]]; then
    echo "BRANCH REVIEW REQUIRED"
    exit 1
fi

echo "BRANCH ANCESTRY VERIFIED"