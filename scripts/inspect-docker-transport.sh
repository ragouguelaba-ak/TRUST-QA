#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT"

REPORT_DIR="$ROOT/reports/security/docker-transport"

mkdir -p "$REPORT_DIR"

VERSION="${1:-3.7.1}"

ARTIFACT="docker-java-transport-zerodep"

JAR="$HOME/.m2/repository/com/github/docker-java"
JAR="$JAR/$ARTIFACT/$VERSION/$ARTIFACT-$VERSION.jar"

echo "===================================================="
echo "TRUST-QA DOCKER TRANSPORT SECURITY INSPECTION"
echo "===================================================="

echo
echo "Docker Java version: $VERSION"

if [[ ! -f "$JAR" ]]; then

    echo "ERROR: Transport JAR not found"
    echo "$JAR"

    exit 1

fi

echo
echo "[1/6] Collecting artifact checksum"

sha256sum "$JAR" \
    | tee "$REPORT_DIR/checksum.txt"

echo
echo "[2/6] Collecting embedded dependencies"

unzip -p "$JAR" \
    'META-INF/maven/org.apache.httpcomponents.client5/httpclient5/pom.properties' \
    | tee "$REPORT_DIR/httpclient5.properties"

unzip -p "$JAR" \
    'META-INF/maven/org.apache.httpcomponents.core5/httpcore5/pom.properties' \
    | tee "$REPORT_DIR/httpcore5.properties"

echo
echo "[3/6] Collecting transport classes"

jar tf "$JAR" > "$REPORT_DIR/classes.txt"

grep -E \
    'ApacheDockerHttpClientImpl.class|ZerodepDockerHttpClient.class' \
    "$REPORT_DIR/classes.txt"

echo
echo "[4/6] Inspecting transport implementation"

javap -classpath "$JAR" \
    -c -p \
    com.github.dockerjava.zerodep.ApacheDockerHttpClientImpl \
    > "$REPORT_DIR/implementation.txt"

echo
echo "[5/6] Checking classic HTTP references"

grep -inE \
    'classic|CloseableHttpClient|HttpClients|HttpClientBuilder' \
    "$REPORT_DIR/implementation.txt" \
    > "$REPORT_DIR/classic-references.txt" || true

classic_count="$(
    wc -l < "$REPORT_DIR/classic-references.txt"
)"

echo "Classic references: $classic_count"

echo
echo "[6/6] Checking asynchronous HTTP references"

grep -inE \
    'async|HttpAsyncClients|CloseableHttpAsyncClient' \
    "$REPORT_DIR/implementation.txt" \
    > "$REPORT_DIR/async-references.txt" || true

async_count="$(
    wc -l < "$REPORT_DIR/async-references.txt"
)"

echo "Async references: $async_count"

echo
echo "===================================================="
echo "INSPECTION SUMMARY"
echo "===================================================="

echo "Version             : $VERSION"
echo "Classic references  : $classic_count"
echo "Async references    : $async_count"

if (( classic_count > 0 && async_count == 0 )); then

    echo "Observation: Classic HTTP references detected."
    echo "No direct asynchronous references detected."

elif (( async_count > 0 )); then

    echo "Observation: Asynchronous references detected."
    echo "Additional review required."

else

    echo "Observation: Inconclusive implementation evidence."

fi

echo
echo "Manual applicability review required."

echo
echo "Reports available in:"
echo "$REPORT_DIR"

echo "===================================================="