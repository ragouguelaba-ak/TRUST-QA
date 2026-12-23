#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

MODE="${1:-smoke}"

# =====================================================
# Validate performance mode
# =====================================================

case "$MODE" in

    smoke|load|stress|spike|soak)
        ;;

    *)
        echo "ERROR: Unsupported performance mode."
        echo "Available modes:"
        echo "  smoke"
        echo "  load"
        echo "  stress"
        echo "  spike"
        echo "  soak"
        exit 2
        ;;

esac

echo "===================================================="
echo "TRUST-QA PERFORMANCE TESTING"
echo "===================================================="

echo "Scenario: $MODE"

# =====================================================
# 1. Verify prerequisites
# =====================================================

echo
echo "[1/9] Checking environment"

for tool in mvn docker python3 openssl; do

    if ! command -v "$tool" >/dev/null 2>&1; then

        echo "ERROR: $tool is unavailable."

        exit 1

    fi

done

docker info >/dev/null

docker compose version

# =====================================================
# 2. Build Spring Boot application
# =====================================================

echo
echo "[2/9] Packaging Spring Boot application"

mvn -B -ntp -DskipTests package

shopt -s nullglob

JARS=("$PWD"/target/trust-qa-*.jar)

if [[ ${#JARS[@]} -ne 1 ]]; then

    echo "ERROR: Expected exactly one application JAR."

    printf '%s\n' "${JARS[@]}"

    exit 1

fi

export APP_JAR="${JARS[0]}"

echo "Application JAR: $APP_JAR"

# =====================================================
# 3. Generate unique execution environment
# =====================================================

echo
echo "[3/9] Preparing isolated performance environment"

RUN_ID="$(openssl rand -hex 6)"

PROJECT_NAME="trustqa-perf-${RUN_ID}"

export OUT="$PWD/target/performance/${MODE}-${RUN_ID}"

mkdir -p "$OUT"

echo "Docker project: $PROJECT_NAME"
echo "Report directory: $OUT"

# =====================================================
# 4. Generate temporary database credentials
# =====================================================

for variable in ADMIN_PW APP_PW MIG_PW; do

    secret="$(openssl rand -hex 24)"

    export "$variable=$secret"

done

# =====================================================
# Dedicated Docker Compose command
# =====================================================

COMPOSE=(

    docker compose

    --env-file /dev/null

    -p "$PROJECT_NAME"

    -f performance/compose.yaml

)

# =====================================================
# Automatic environment cleanup
# =====================================================

cleanup() {

    local exit_code=$?

    trap - EXIT

    echo
    echo "Collecting service logs"

    "${COMPOSE[@]}" logs \
        --no-color api db \
        >"$OUT/services.log" 2>&1 || true

    echo "Removing isolated performance environment"

    "${COMPOSE[@]}" down \
        -v \
        --remove-orphans || exit_code=1

    echo
    echo "Reports available in:"
    echo "$OUT"

    exit "$exit_code"

}

trap cleanup EXIT

trap 'exit 130' INT

trap 'exit 143' TERM

# =====================================================
# 5. Validate Compose configuration
# =====================================================

echo
echo "[4/9] Validating Docker Compose configuration"

"${COMPOSE[@]}" config --quiet

# =====================================================
# 6. Start database and application
# =====================================================

echo
echo "[5/9] Starting PostgreSQL and Spring Boot"

"${COMPOSE[@]}" up -d db api

# =====================================================
# 7. Wait for application readiness
# =====================================================

echo
echo "[6/9] Waiting for application readiness"

if ! "${COMPOSE[@]}" run \
    --rm \
    -T \
    ready; then

    echo
    echo "=============================================="
    echo "ERROR: Spring Boot readiness check failed"
    echo "=============================================="

    echo
    echo "Container status"

    "${COMPOSE[@]}" ps -a || true

    echo
    echo "Spring Boot logs"

    "${COMPOSE[@]}" logs \
        --no-color \
        --tail 150 \
        api || true

    echo
    echo "PostgreSQL logs"

    "${COMPOSE[@]}" logs \
        --no-color \
        --tail 50 \
        db || true

    exit 1

fi

echo
echo "Spring Boot application is ready."

# =====================================================
# 8. Execute Grafana k6
# =====================================================

echo
echo "[7/9] Running k6 performance scenario"

K6_STATUS=0

"${COMPOSE[@]}" run \
    --rm \
    -T \
    --user "$(id -u):$(id -g)" \
    k6 \
    run \
    --quiet \
    -e "MODE=$MODE" \
    /test.js \
    2>&1 | tee "$OUT/k6.log" || K6_STATUS=$?

# =====================================================
# 9. Independent PostgreSQL consistency verification
# =====================================================

echo
echo "[8/9] Verifying PostgreSQL database consistency"

"${COMPOSE[@]}" exec \
    -T \
    db \
    psql \
    -XAt \
    -v ON_ERROR_STOP=1 \
    -U postgres \
    -d trustqa_perf \
    -c "
        SELECT
            COUNT(*),
            COUNT(*) FILTER (
                WHERE status = 'PUBLISHED'
                  AND version = 1
            )
        FROM trustqa.courses;
    " > "$OUT/database.txt"

# =====================================================
# 10. Validate generated reports
# =====================================================

echo
echo "[9/9] Checking performance quality gates"

for report in result.json summary.json report.html; do

    if [[ ! -s "$OUT/$report" ]]; then

        echo "ERROR: Missing or empty report: $report"

        exit 1

    fi

done

python3 - "$OUT" <<'PY'

import json
import sys

from pathlib import Path

directory = Path(sys.argv[1])

result = json.loads(
    (directory / "result.json").read_text()
)

database = (
    directory / "database.txt"
).read_text().strip()

total_rows, published_rows = map(
    int,
    database.split("|")
)

completed = result["completed"]

requests = result["requests"]

latency = result.get("latency_ms") or {}

print()
print("=" * 60)
print("TRUST-QA PERFORMANCE SUMMARY")
print("=" * 60)

print(f"Scenario            : {result['mode']}")
print(f"HTTP requests       : {requests}")
print(f"Completed workflows : {completed}")
print(f"Database records    : {total_rows}")
print(f"Published records   : {published_rows}")

print(f"Requests per second : {result.get('rps', 0):.2f}")

print(f"Average latency     : {latency.get('avg', 0):.2f} ms")
print(f"Median latency      : {latency.get('med', 0):.2f} ms")
print(f"P95 latency         : {latency.get('p(95)', 0):.2f} ms")
print(f"P99 latency         : {latency.get('p(99)', 0):.2f} ms")
print(f"Maximum latency     : {latency.get('max', 0):.2f} ms")

print(f"HTTP failure rate   : {result.get('failed', 1) * 100:.2f}%")
print(f"Check success rate  : {result.get('checks', 0) * 100:.2f}%")

problems = []

if completed <= 0:
    problems.append("No business workflow completed.")

if total_rows != completed:
    problems.append(
        "Database row count differs from completed workflows."
    )

if published_rows != completed:
    problems.append(
        "Unexpected course status or entity version."
    )

if requests != completed * 3:
    problems.append(
        "Unexpected number of HTTP requests."
    )

if result["mode"] == "smoke" and completed != 5:
    problems.append(
        "Smoke test must complete exactly five workflows."
    )

if problems:

    print()

    for problem in problems:
        print(f"ERROR: {problem}")

    raise SystemExit(1)

print()
print("Database consistency verification passed.")

PY

# =====================================================
# 11. Preserve k6 threshold failure status
# =====================================================

if [[ "$K6_STATUS" -ne 0 ]]; then

    echo
    echo "ERROR: k6 execution or performance thresholds failed."

    exit "$K6_STATUS"

fi

echo
echo "===================================================="
echo "PERFORMANCE QUALITY GATES PASSED"
echo "===================================================="