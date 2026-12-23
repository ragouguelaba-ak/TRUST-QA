#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(git rev-parse --show-toplevel)"

cd "$ROOT"

REPO="ragouguelaba-ak/TRUST-QA"

CONFIG="config/github/main-protection.json"

MODE="${1:-dry-run}"

echo "=========================================================="
echo "TRUST-QA BRANCH PROTECTION DEPLOYMENT"
echo "=========================================================="

case "$MODE" in
    dry-run|apply)
        ;;
    *)
        echo "Usage: $0 [dry-run|apply]"
        exit 1
        ;;
esac

echo "Repository: $REPO"
echo "Branch: main"
echo "Mode: $MODE"

gh auth status

CURRENT_REPO="$(
    gh repo view \
        --json nameWithOwner \
        --jq '.nameWithOwner'
)"

if [[ "$CURRENT_REPO" != "$REPO" ]]; then
    echo "ERROR: Unexpected repository"
    exit 1
fi

python3 scripts/validate-branch-protection.py

echo
echo "Proposed configuration"

python3 -m json.tool "$CONFIG"

if [[ "$MODE" == "dry-run" ]]; then

    echo
    echo "DRY RUN COMPLETED"
    echo "No GitHub settings were modified."

    exit 0
fi

PROTECTED="$(
    gh api \
      "repos/$REPO/branches/main" \
      --jq '.protected'
)"

if [[ "$PROTECTED" != "false" ]]; then
    echo "Existing protection detected."
    echo "Review existing rules before replacing them."
    exit 1
fi

echo
echo "Applying branch protection"

gh api \
    --method PUT \
    "repos/$REPO/branches/main/protection" \
    --input "$CONFIG" \
    --silent

echo
echo "Verifying remote configuration"

python3 scripts/validate-branch-protection.py --remote

echo
echo "BRANCH PROTECTION SUCCESSFULLY APPLIED"