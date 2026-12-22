#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

TAG="${1:?A release tag is required}"

DIRECTORY="${2:-target/release}"

REPOSITORY="ragouguelaba-ak/TRUST-QA"

if [[ ! "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then

    echo "Invalid release tag."

    exit 1
fi

command -v cosign >/dev/null

IDENTITY="https://github.com/${REPOSITORY}/.github/workflows/release.yml@refs/tags/${TAG}"

ISSUER="https://token.actions.githubusercontent.com"

echo "===================================================="
echo "TRUST-QA SIGNATURE VERIFICATION"
echo "===================================================="

cosign verify-blob \
    --bundle "$DIRECTORY/SHA256SUMS.sigstore.json" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$DIRECTORY/SHA256SUMS"

python3 scripts/verify-release.py \
    --directory "$DIRECTORY"

python3 - "$DIRECTORY" "$TAG" <<'PYTHON'
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])
tag = sys.argv[2]

metadata = json.loads(
    (directory / "release-metadata.json").read_text()
)

if metadata.get("mode") != "release":
    raise SystemExit("Unexpected artifact mode")

if metadata.get("tag") != tag:
    raise SystemExit("Release tag mismatch")

if metadata.get("version") != tag[1:]:
    raise SystemExit("Release version mismatch")

if metadata.get("repository") != "ragouguelaba-ak/TRUST-QA":
    raise SystemExit("Repository mismatch")

print("Release metadata verified")
PYTHON

echo "RELEASE SIGNATURE AND ARTIFACTS VERIFIED"