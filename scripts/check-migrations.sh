#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(
    cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo "TRUST-QA FLYWAY MIGRATION VERIFICATION"
echo "=========================================="

# Verify environment file

if [[ ! -f .env ]]; then

    echo "ERROR: Missing .env file"

    exit 1
fi

source .env

# Validate configuration

: "${POSTGRES_PORT:?Missing POSTGRES_PORT}"

: "${POSTGRES_DB:?Missing POSTGRES_DB}"

: "${APP_DB_PASSWORD:?Missing APP_DB_PASSWORD}"

: "${MIGRATION_DB_PASSWORD:?Missing MIGRATION_DB_PASSWORD}"

if [[ "$POSTGRES_DB" != "trustqa" ]]; then

    echo "ERROR: Unexpected database"

    exit 1
fi

# Infrastructure verification

./scripts/check-postgres.sh

# Export credentials

export POSTGRES_PORT

export APP_DB_PASSWORD

export MIGRATION_DB_PASSWORD

unset POSTGRES_PASSWORD
unset POSTGRES_USER

echo
echo "Checking Flyway migration history"

PGPASSWORD="$MIGRATION_DB_PASSWORD" \
PGCONNECT_TIMEOUT=5 \
psql \
    -X \
    -h 127.0.0.1 \
    -p "$POSTGRES_PORT" \
    -U trustqa_migrator \
    -d trustqa \
    -v ON_ERROR_STOP=1 \
    -c "
        SELECT
            version,
            description,
            installed_by,
            success
        FROM trustqa.flyway_schema_history
        ORDER BY installed_rank;
    "

echo
echo "Executing PostgreSQL migration tests"

mvn -B \
    --no-transfer-progress \
    test \
    -Dtest=CourseMigrationCheck

echo
echo "=========================================="
echo "POSTGRESQL MIGRATION CHECKS PASSED"
echo "=========================================="