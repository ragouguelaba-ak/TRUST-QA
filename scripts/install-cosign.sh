#!/usr/bin/env bash

set -Eeuo pipefail

VERSION="${COSIGN_VERSION:-v3.1.5}"

REPOSITORY="sigstore/cosign"

INSTALL_DIR="${HOME}/.local/bin"

TEMP_DIR="$(mktemp -d)"

cleanup() {
    rm -rf -- "$TEMP_DIR"
}

trap cleanup EXIT

fail() {
    echo "[ERROR] $*" >&2
    exit 1
}

echo "===================================================="
echo "TRUST-QA COSIGN INSTALLATION"
echo "===================================================="

echo "Version: $VERSION"

for dependency in gh curl sha256sum python3 install uname
do
    command -v "$dependency" >/dev/null 2>&1 ||
        fail "Missing dependency: $dependency"
done

[[ "$VERSION" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] ||
    fail "Invalid Cosign version"

case "$(uname -m)" in

    x86_64)
        ARCH="amd64"
        ;;

    aarch64|arm64)
        ARCH="arm64"
        ;;

    *)
        fail "Unsupported architecture: $(uname -m)"
        ;;

esac

[[ "$(uname -s)" == "Linux" ]] ||
    fail "This installer supports Linux only"

ASSET="cosign-linux-${ARCH}"

echo "Architecture: $ARCH"
echo "Asset: $ASSET"

echo
echo "[1/5] Retrieving release metadata"

gh api \
    "repos/${REPOSITORY}/releases/tags/${VERSION}" \
    > "$TEMP_DIR/release.json"

echo
echo "[2/5] Validating release metadata"

EXPECTED_SHA256="$(
    python3 - "$TEMP_DIR/release.json" "$VERSION" "$ASSET" <<'PYTHON'
import json
import re
import sys
from pathlib import Path

metadata = json.loads(
    Path(sys.argv[1]).read_text(encoding="utf-8")
)

version = sys.argv[2]
asset_name = sys.argv[3]

if metadata.get("tag_name") != version:
    raise SystemExit("Unexpected release version")

if metadata.get("draft") or metadata.get("prerelease"):
    raise SystemExit("Release is not stable")

assets = [
    asset
    for asset in metadata.get("assets", [])
    if asset.get("name") == asset_name
]

if len(assets) != 1:
    raise SystemExit("Expected exactly one matching binary")

digest = assets[0].get("digest") or ""

if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", digest):
    raise SystemExit("Missing or invalid SHA-256 digest")

print(digest.split(":", 1)[1].lower())
PYTHON
)"

echo "Expected SHA-256: $EXPECTED_SHA256"

echo
echo "[3/5] Downloading Cosign"

curl \
    --fail \
    --show-error \
    --silent \
    --location \
    --proto '=https' \
    --proto-redir '=https' \
    --retry 3 \
    --output "$TEMP_DIR/$ASSET" \
    "https://github.com/${REPOSITORY}/releases/download/${VERSION}/${ASSET}"

echo
echo "[4/5] Verifying binary integrity"

(
    cd "$TEMP_DIR"

    printf '%s  %s\n' \
        "$EXPECTED_SHA256" \
        "$ASSET" |
        sha256sum --check -
)

echo
echo "[5/5] Installing Cosign"

mkdir -p "$INSTALL_DIR"

install \
    -m 0755 \
    "$TEMP_DIR/$ASSET" \
    "$INSTALL_DIR/cosign"

"$INSTALL_DIR/cosign" version

echo
echo "===================================================="
echo "COSIGN INSTALLATION SUCCESSFUL"
echo "===================================================="

echo "Installed at: $INSTALL_DIR/cosign"
