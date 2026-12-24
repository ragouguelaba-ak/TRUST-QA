#!/usr/bin/env bash

set -Eeuo pipefail

REPOSITORY="ragouguelaba-ak/TRUST-QA"

TAG="${1:-}"

BASE="${2:-$HOME/TRUST-QA-downloads}"

fail() {
    echo "[ERROR] $*" >&2
    exit 1
}

NUMBER='(0|[1-9][0-9]*)'

PATTERN="^v${NUMBER}[.]${NUMBER}[.]${NUMBER}$"

[[ "$TAG" =~ $PATTERN ]] ||
    fail "Usage: $0 vMAJOR.MINOR.PATCH [download-directory]"

command -v gh >/dev/null ||
    fail "GitHub CLI is missing"

command -v python3 >/dev/null ||
    fail "Python 3 is missing"

VERSION="${TAG#v}"

DESTINATION="$BASE/$TAG"

mkdir -p -- "$BASE"

[[ ! -e "$DESTINATION" && ! -L "$DESTINATION" ]] ||
    fail "Destination already exists: $DESTINATION"

TEMP_DIR="$(mktemp -d "$BASE/.download.XXXXXXXX")"

cleanup() {
    rm -rf -- "$TEMP_DIR"
}

trap cleanup EXIT

echo "========================================================"
echo "TRUST-QA RELEASE DOWNLOAD"
echo "========================================================"

echo "Repository  : $REPOSITORY"
echo "Version     : $VERSION"
echo "Tag         : $TAG"
echo "Destination : $DESTINATION"

echo
echo "[1/4] Retrieving GitHub release metadata"

gh api \
    "repos/$REPOSITORY/releases/tags/$TAG" \
    > "$TEMP_DIR/github-release.json"

echo
echo "[2/4] Validating GitHub release metadata"

python3 - "$TEMP_DIR/github-release.json" "$TAG" <<'PYTHON'
import json
import sys

from pathlib import Path

release = json.loads(
    Path(sys.argv[1]).read_text(encoding="utf-8")
)

tag = sys.argv[2]

version = tag[1:]

if release.get("tag_name") != tag:
    raise SystemExit("Unexpected release tag")

if release.get("draft") is not False:
    raise SystemExit("Draft release rejected")

if release.get("prerelease") is not False:
    raise SystemExit("Prerelease rejected")

expected = {
    f"trust-qa-{version}.jar",
    "trust-qa-sbom.json",
    "trust-qa-sbom.xml",
    "release-metadata.json",
    "SHA256SUMS",
    "SHA256SUMS.sigstore.json"
}

assets = release.get("assets", [])

for name in sorted(expected):

    matches = [
        asset
        for asset in assets
        if asset.get("name") == name
    ]

    if len(matches) != 1:
        raise SystemExit(
            f"Missing or duplicate asset: {name}"
        )

    asset = matches[0]

    if asset.get("size", 0) <= 0:
        raise SystemExit(
            f"Empty asset: {name}"
        )

    if asset.get("state") != "uploaded":
        raise SystemExit(
            f"Invalid asset state: {name}"
        )

    print(f"[PASS] {name}")

print("GitHub release inventory verified")
PYTHON

mkdir "$TEMP_DIR/assets"

echo
echo "[3/4] Downloading release artifacts"

gh release download "$TAG" \
    --repo "$REPOSITORY" \
    --dir "$TEMP_DIR/assets" \
    --pattern "trust-qa-${VERSION}.jar" \
    --pattern "trust-qa-sbom.json" \
    --pattern "trust-qa-sbom.xml" \
    --pattern "release-metadata.json" \
    --pattern "SHA256SUMS" \
    --pattern "SHA256SUMS.sigstore.json"

echo
echo "[4/4] Validating downloaded files"

FILES=(
    "trust-qa-${VERSION}.jar"
    "trust-qa-sbom.json"
    "trust-qa-sbom.xml"
    "release-metadata.json"
    "SHA256SUMS"
    "SHA256SUMS.sigstore.json"
)

for file in "${FILES[@]}"
do
    path="$TEMP_DIR/assets/$file"

    [[ -f "$path" && -s "$path" && ! -L "$path" ]] ||
        fail "Invalid downloaded artifact: $file"

    echo "[PASS] $file"
done

mv -T --no-clobber \
    "$TEMP_DIR/assets" \
    "$DESTINATION"

[[ ! -d "$TEMP_DIR/assets" ]] ||
    fail "Destination appeared during download"

echo
echo "========================================================"
echo "RELEASE DOWNLOAD COMPLETED"
echo "========================================================"

echo "Directory: $DESTINATION"
echo "Artifacts downloaded: ${#FILES[@]}"
echo
echo "Signature and provenance verification still required."
