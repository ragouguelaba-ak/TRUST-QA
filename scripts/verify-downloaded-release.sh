#!/usr/bin/env bash

set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)

tag=${1:?tag}

sha=${2:?commit}

dir=${3:?directory}

[[ $tag =~ ^v(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}$ &&
   $sha =~ ^[0-9a-f]{40}$ &&
   -d $dir &&
   ! -L $dir ]] || exit 2

cd -- "$dir"

python3 - "$tag" <<'PYTHON'
import hashlib
import re
import sys

from pathlib import Path


files = {
    "trust-qa-" + sys.argv[1][1:] + ".jar",
    "release-metadata.json",
    "trust-qa-sbom.json",
    "trust-qa-sbom.xml"
}

expected = files | {
    "SHA256SUMS",
    "SHA256SUMS.sigstore.json"
}

if {p.name for p in Path(".").iterdir()} != expected:
    sys.exit("Unexpected inventory")

for name in expected:

    p = Path(name)

    if (
        p.is_symlink()
        or not p.is_file()
        or not p.stat().st_size
    ):
        sys.exit("Unsafe or empty file: " + name)

for line in Path("SHA256SUMS").read_text().splitlines():

    m = re.fullmatch(
        r"([0-9a-f]{64})  (.+)",
        line
    )

    if not m or m[2] not in files:
        sys.exit("Invalid manifest entry")

    files.remove(m[2])

    with open(m[2], "rb") as f:

        if hashlib.file_digest(
            f, "sha256"
        ).hexdigest() != m[1]:

            sys.exit(
                "Checksum mismatch: " + m[2]
            )

if files:
    sys.exit("Incomplete manifest")
PYTHON

bash "$here/verify-signatures.sh" \
    "$tag" \
    "$PWD"

python3 "$here/verify-release.py" \
    --directory "$PWD" \
    --commit "$sha"

bash "$here/verify-provenance.sh" \
    "$tag" \
    "$sha" \
    "$PWD"

echo "Verified $tag at $sha"
