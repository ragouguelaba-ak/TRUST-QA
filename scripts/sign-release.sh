#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

if [[ "${GITHUB_ACTIONS:-}" != "true" ]]; then

    echo "Signing is restricted to GitHub Actions."

    exit 1
fi

if [[ "${GITHUB_REPOSITORY:-}" != "ragouguelaba-ak/TRUST-QA" ]]; then

    echo "Unexpected repository."

    exit 1
fi

if [[ "${GITHUB_EVENT_NAME:-}" != "push" ]]; then

    echo "Signing requires an authorized tag push."

    exit 1
fi

if [[ ! "${GITHUB_REF:-}" =~ ^refs/tags/v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then

    echo "A stable release tag is required."

    exit 1
fi

command -v cosign >/dev/null

python3 scripts/validate-version.py \
    --mode release \
    --tag "$GITHUB_REF_NAME"

python3 scripts/verify-release.py \
    --commit "$GITHUB_SHA"

cd target/release

echo "===================================================="
echo "TRUST-QA KEYLESS ARTIFACT SIGNING"
echo "===================================================="

cosign sign-blob \
    --yes \
    --bundle SHA256SUMS.sigstore.json \
    SHA256SUMS

test -s SHA256SUMS.sigstore.json

echo "CHECKSUM MANIFEST SIGNED"