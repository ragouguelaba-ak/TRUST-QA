#!/usr/bin/env bash
set -euo pipefail

tag=${1:-}
sha=${2:-}
dir=${3:-target/release}

repo=ragouguelaba-ak/TRUST-QA

number='(0|[1-9][0-9]*)'
pattern="^v${number}[.]${number}[.]${number}$"

fail() {
    echo "ERROR: $*" >&2
    exit 1
}

[[ $tag =~ $pattern ]] ||
    fail "Invalid stable tag"

[[ $sha =~ ^[0-9a-f]{40}$ ]] ||
    fail "Invalid source commit"

[[ -d $dir && ! -L $dir ]] ||
    fail "Invalid release directory"

cd -- "$dir"

files=(
    "trust-qa-${tag#v}.jar"
    trust-qa-sbom.json
    trust-qa-sbom.xml
    release-metadata.json
    SHA256SUMS
)

for file in "${files[@]}"; do

    [[ -f $file && -s $file && ! -L $file ]] ||
        fail "Invalid artifact $file"

done

for file in "${files[@]}"; do

    echo "Checking $file"

    gh attestation verify "./$file" \
        --repo "$repo" \
        --signer-workflow "$repo/.github/workflows/release.yml" \
        --source-digest "$sha" \
        --source-ref "refs/tags/$tag" ||
        fail "Verification failed for $file"

done

echo "Verified all five artifacts"
