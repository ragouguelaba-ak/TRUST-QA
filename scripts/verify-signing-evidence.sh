#!/usr/bin/env bash

set -Eeuo pipefail

RUN_ID="${1:-}"

REPOSITORY="ragouguelaba-ak/TRUST-QA"

WORKFLOW=".github/workflows/signing-rehearsal.yml"

ISSUER="https://token.actions.githubusercontent.com"

IDENTITY="https://github.com/${REPOSITORY}/${WORKFLOW}@refs/heads/main"

fail() {
    echo
    echo "[ERROR] $*" >&2
    exit 1
}

[[ "$RUN_ID" =~ ^[0-9]+$ ]] ||
    fail "Usage: $0 <github-run-id>"

for command in gh cosign sha256sum python3; do

    command -v "$command" >/dev/null 2>&1 ||
        fail "Missing dependency: $command"

done

OUTPUT="$(mktemp -d)"

cleanup() {
    rm -rf -- "$OUTPUT"
}

trap cleanup EXIT

echo "=========================================================="
echo "TRUST-QA INDEPENDENT SIGNATURE VERIFICATION"
echo "=========================================================="

echo "Run ID: $RUN_ID"

echo
echo "[1/7] Verifying GitHub workflow execution"

RUN_DATA="$(
    gh api \
      "repos/$REPOSITORY/actions/runs/$RUN_ID"
)"

export RUN_DATA

EXPECTED_COMMIT="$(
    python3 - <<'PYTHON'
import json
import os

data = json.loads(os.environ["RUN_DATA"])

expected = {
    "status": "completed",
    "conclusion": "success",
    "event": "workflow_dispatch",
    "head_branch": "main",
    "path": ".github/workflows/signing-rehearsal.yml",
}

for key, value in expected.items():

    if data.get(key) != value:
        raise SystemExit(
            f"Unexpected {key}: {data.get(key)}"
        )

print(data["head_sha"])
PYTHON
)"

unset RUN_DATA

echo "Commit: $EXPECTED_COMMIT"

echo
echo "[2/7] Downloading signing evidence"

gh run download "$RUN_ID" \
    --repo "$REPOSITORY" \
    --name "signing-rehearsal-$RUN_ID" \
    --dir "$OUTPUT"

SUBJECT="$OUTPUT/rehearsal.txt"

BUNDLE="$OUTPUT/rehearsal.sigstore.json"

MANIFEST="$OUTPUT/SHA256SUMS"

for file in "$SUBJECT" "$BUNDLE" "$MANIFEST"; do

    [[ -s "$file" && ! -L "$file" ]] ||
        fail "Missing or invalid evidence file: $file"

done

echo
echo "[3/7] Checking evidence inventory and checksums"

python3 - "$MANIFEST" <<'PYTHON'
import re
import sys
from pathlib import Path

manifest = Path(sys.argv[1])

expected = {
    "rehearsal.txt",
    "rehearsal.sigstore.json",
}

found = set()

for line in manifest.read_text().splitlines():

    match = re.fullmatch(
        r"[a-fA-F0-9]{64}  (rehearsal\.txt|rehearsal\.sigstore\.json)",
        line,
    )

    if not match:
        raise SystemExit("Invalid checksum manifest entry")

    name = match.group(1)

    if name in found:
        raise SystemExit("Duplicate checksum entry")

    found.add(name)

if found != expected:
    raise SystemExit("Incomplete checksum manifest")

print("PASS: Evidence inventory verified")
PYTHON

(
    cd "$OUTPUT"
    sha256sum -c SHA256SUMS
)

echo
echo "[4/7] Verifying Sigstore signature"

cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$SUBJECT"

echo
echo "[5/7] Verifying signed document metadata"

grep -Fxq "Repository: $REPOSITORY" "$SUBJECT" ||
    fail "Repository mismatch"

grep -Fxq "Commit: $EXPECTED_COMMIT" "$SUBJECT" ||
    fail "Commit mismatch"

grep -Fxq "Run: $RUN_ID" "$SUBJECT" ||
    fail "Workflow run mismatch"

echo "PASS: Signed metadata verified"

echo
echo "[6/7] Testing modified document rejection"

MODIFIED="$OUTPUT/modified.txt"

cp "$SUBJECT" "$MODIFIED"

echo "Intentional negative test" >> "$MODIFIED"

if cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$MODIFIED" \
    > "$OUTPUT/negative.log" 2>&1
then

    fail "Modified document incorrectly accepted"

fi

echo "Modified document verification failed as expected"
cat "$OUTPUT/negative.log"

echo
echo "[7/7] Rechecking original signature"

cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$SUBJECT"

echo
echo "=========================================================="
echo "INDEPENDENT SIGNATURE VERIFICATION PASSED"
echo "=========================================================="

echo "Repository: $REPOSITORY"
echo "Commit: $EXPECTED_COMMIT"
echo "Run ID: $RUN_ID"
echo "Signing identity: $IDENTITY"
