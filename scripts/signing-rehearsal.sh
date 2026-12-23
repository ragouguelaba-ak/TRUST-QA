#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

OUTPUT="$ROOT/target/signing-rehearsal"

EXPECTED_REPOSITORY="ragouguelaba-ak/TRUST-QA"

EXPECTED_WORKFLOW=".github/workflows/signing-rehearsal.yml"

ISSUER="https://token.actions.githubusercontent.com"

fail() {
    echo
    echo "[ERROR] $*" >&2
    exit 1
}

echo "=========================================================="
echo "TRUST-QA SIGSTORE SIGNING REHEARSAL"
echo "=========================================================="

echo
echo "[1/8] Validating execution environment"

[[ "${GITHUB_ACTIONS:-}" == "true" ]] ||
    fail "GitHub Actions execution required"

[[ "${GITHUB_EVENT_NAME:-}" == "workflow_dispatch" ]] ||
    fail "Manual workflow execution required"

[[ "${GITHUB_REPOSITORY:-}" == "$EXPECTED_REPOSITORY" ]] ||
    fail "Unexpected repository"

[[ "${GITHUB_REF:-}" == "refs/heads/main" ]] ||
    fail "Main branch required"

[[ "${RELEASE_PUBLISH_ENABLED:-}" == "false" ]] ||
    fail "Production publication must be disabled"

[[ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ]] ||
    fail "OIDC request URL unavailable"

[[ -n "${ACTIONS_ID_TOKEN_REQUEST_TOKEN:-}" ]] ||
    fail "OIDC request token unavailable"

command -v cosign >/dev/null ||
    fail "Cosign unavailable"

echo
echo "[2/8] Checking Cosign installation"

cosign version

mkdir -p "$OUTPUT"

SUBJECT="$OUTPUT/rehearsal.txt"
BUNDLE="$OUTPUT/rehearsal.sigstore.json"
MODIFIED="$OUTPUT/rehearsal-modified.txt"

IDENTITY="https://github.com/${EXPECTED_REPOSITORY}/${EXPECTED_WORKFLOW}@${GITHUB_REF}"

echo
echo "[3/8] Generating rehearsal document"

{
    echo "TRUST-QA SIGSTORE SIGNING REHEARSAL"
    echo "Purpose: Non-production signing verification"
    echo "Repository: $GITHUB_REPOSITORY"
    echo "Commit: $GITHUB_SHA"
    echo "Run: $GITHUB_RUN_ID"
    echo "Attempt: $GITHUB_RUN_ATTEMPT"
} > "$SUBJECT"

echo
echo "[4/8] Signing rehearsal document"

cosign sign-blob \
    --yes \
    --bundle "$BUNDLE" \
    "$SUBJECT"

[[ -s "$BUNDLE" ]] ||
    fail "Signature bundle missing"

echo
echo "[5/8] Verifying original document"

cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$SUBJECT"

echo "PASS: Original document verified"

echo
echo "[6/8] Testing modified document rejection"

cp "$SUBJECT" "$MODIFIED"

echo "Intentional modification" >> "$MODIFIED"

if cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$MODIFIED" \
    > "$OUTPUT/modified-document.log" 2>&1
then
    fail "Modified document incorrectly accepted"
fi

echo "PASS: Modified document rejected"

echo
echo "[7/8] Testing incorrect identity rejection"

if cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "https://github.com/example/invalid/.github/workflows/test.yml@refs/heads/main" \
    --certificate-oidc-issuer "$ISSUER" \
    "$SUBJECT" \
    > "$OUTPUT/incorrect-identity.log" 2>&1
then
    fail "Incorrect identity accepted"
fi

echo "PASS: Incorrect identity rejected"

echo
echo "[8/8] Final signature verification"

cosign verify-blob \
    --bundle "$BUNDLE" \
    --certificate-identity "$IDENTITY" \
    --certificate-oidc-issuer "$ISSUER" \
    "$SUBJECT"

(
    cd "$OUTPUT"

    sha256sum \
        rehearsal.txt \
        rehearsal.sigstore.json \
        > SHA256SUMS

    sha256sum -c SHA256SUMS
)

echo
echo "=========================================================="
echo "SIGSTORE SIGNING REHEARSAL PASSED"
echo "=========================================================="

echo "Signing identity: $IDENTITY"
echo "Commit: $GITHUB_SHA"
echo "Production publication: DISABLED"
echo "Production artifacts signed: NONE"
