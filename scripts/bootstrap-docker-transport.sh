#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

CONFIG="$ROOT/infrastructure/docker-transport"

PATCH="$CONFIG/http-security.patch"
CHECKSUM="$CONFIG/http-security.patch.sha256"
POM="$CONFIG/patched-pom.xml"
COMMIT_FILE="$CONFIG/upstream-commit.txt"

VERIFIER="$ROOT/scripts/verify-docker-transport.py"

UPSTREAM="https://github.com/docker-java/docker-java.git"

EXPECTED_COMMIT="7b7fabd4567573e4957e549365dc0df8c2e54ab9"

VERSION="3.7.1-trustqa.1"

WORK_DIR="$(mktemp -d)"

SOURCE="$WORK_DIR/docker-java"

cleanup() {
    rm -rf -- "$WORK_DIR"
}

trap cleanup EXIT

fail() {
    echo
    echo "ERROR: $*" >&2
    exit 1
}

echo "=========================================================="
echo "TRUST-QA DOCKER TRANSPORT BOOTSTRAP"
echo "=========================================================="

echo
echo "[1/9] Checking environment"

for command in git mvn java python3 sha256sum cmp; do
    command -v "$command" >/dev/null 2>&1 ||
        fail "Missing command: $command"
done

for file in \
    "$PATCH" \
    "$CHECKSUM" \
    "$POM" \
    "$COMMIT_FILE" \
    "$VERIFIER"
do
    [[ -s "$file" ]] || fail "Missing file: $file"
done

echo
echo "[2/9] Verifying patch integrity"

(
    cd "$CONFIG"
    sha256sum -c "$(basename "$CHECKSUM")"
)

COMMIT="$(tr -d '[:space:]' < "$COMMIT_FILE")"

[[ "$COMMIT" == "$EXPECTED_COMMIT" ]] ||
    fail "Unexpected upstream commit"

echo "Verified commit: $COMMIT"

echo
echo "[3/9] Downloading pinned upstream source"

git init -q "$SOURCE"

git -C "$SOURCE" remote add origin "$UPSTREAM"

git -C "$SOURCE" fetch \
    --depth=1 \
    origin "$COMMIT"

git -C "$SOURCE" checkout \
    --detach \
    FETCH_HEAD

ACTUAL_COMMIT="$(git -C "$SOURCE" rev-parse HEAD)"

[[ "$ACTUAL_COMMIT" == "$COMMIT" ]] ||
    fail "Upstream commit verification failed"

echo
echo "[4/9] Applying security patch"

git -C "$SOURCE" apply --check "$PATCH"

git -C "$SOURCE" apply "$PATCH"

git -C "$SOURCE" diff --check

git -C "$SOURCE" diff --stat

echo
echo "[5/9] Building patched Docker transport"

(
    cd "$SOURCE"

    mvn -B -ntp \
        -pl docker-java-transport-zerodep \
        -am \
        clean package \
        -DskipTests
)

JAR="$SOURCE/docker-java-transport-zerodep/target/docker-java-transport-zerodep-0-SNAPSHOT.jar"

[[ -s "$JAR" ]] ||
    fail "Patched JAR was not generated"

echo
echo "[6/9] Verifying patched dependencies"

python3 "$VERIFIER" "$JAR"

echo
echo "[7/9] Installing patched Maven artifact"

cd "$ROOT"

mvn -B -ntp \
    org.apache.maven.plugins:maven-install-plugin:3.1.4:install-file \
    -Dfile="$JAR" \
    -DpomFile="$POM"

echo
echo "[8/9] Verifying installed artifact"

LOCAL_REPO="$(mvn -q \
    -Dstyle.color=never \
    help:evaluate \
    -Dexpression=settings.localRepository \
    -DforceStdout)"

INSTALLED="$LOCAL_REPO/com/github/docker-java/docker-java-transport-zerodep/$VERSION/docker-java-transport-zerodep-$VERSION.jar"

[[ -s "$INSTALLED" ]] ||
    fail "Installed Maven artifact was not found"

cmp -s "$JAR" "$INSTALLED" ||
    fail "Installed artifact differs from generated artifact"

sha256sum "$INSTALLED"

echo
echo "[9/9] Confirming dependency selection"

TREE="$WORK_DIR/dependency-tree.txt"

mvn -B -ntp dependency:tree \
    -Dincludes=com.github.docker-java:docker-java-transport-zerodep \
    -DoutputFile="$TREE"

cat "$TREE"

grep -Fq \
    "com.github.docker-java:docker-java-transport-zerodep:jar:${VERSION}:test" \
    "$TREE" ||
    fail "Maven did not select the patched test dependency"

echo
echo "=========================================================="
echo "DOCKER TRANSPORT BOOTSTRAP PASSED"
echo "=========================================================="

echo "Upstream commit: $COMMIT"
echo "Internal version: $VERSION"
echo "Artifact: $INSTALLED"