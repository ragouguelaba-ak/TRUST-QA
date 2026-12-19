#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(
    cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo "TRUST-QA POSTGRESQL INFRASTRUCTURE CHECK"
echo "=========================================="

# ==========================================
# Environment configuration
# ==========================================

if [[ ! -f .env ]]; then

    echo "ERROR: Missing .env file"

    exit 1
fi

source .env

: "${POSTGRES_DB:?Missing POSTGRES_DB}"

: "${POSTGRES_PORT:?Missing POSTGRES_PORT}"

: "${APP_DB_USER:?Missing APP_DB_USER}"

: "${APP_DB_PASSWORD:?Missing APP_DB_PASSWORD}"

: "${POSTGRES_USER:?Missing POSTGRES_USER}"


# ==========================================
# Helper functions
# ==========================================

passed() {

    echo "[PASS] $1"
}

failed() {

    echo "[FAIL] $1"

    exit 1
}

execute_sql() {

    PGPASSWORD="$APP_DB_PASSWORD" \
    PGCONNECT_TIMEOUT=5 \
    psql \
        -X \
        -h 127.0.0.1 \
        -p "$POSTGRES_PORT" \
        -U "$APP_DB_USER" \
        -d "$POSTGRES_DB" \
        -v ON_ERROR_STOP=1 \
        -At \
        -c "$1"
}


# ==========================================
# INF-001: Docker availability
# ==========================================

if docker info > /dev/null 2>&1; then

    passed "Docker Engine is available"

else

    failed "Docker Engine is unavailable"

fi


# ==========================================
# INF-002: Compose configuration
# ==========================================

if docker compose config --quiet; then

    passed "Docker Compose configuration is valid"

else

    failed "Docker Compose configuration is invalid"

fi


# ==========================================
# INF-003: Container state
# ==========================================

CONTAINER_ID="$(
    docker compose ps -q postgres
)"

if [[ -n "$CONTAINER_ID" ]] &&
   [[ "$(docker inspect \
       --format '{{.State.Running}}' \
       "$CONTAINER_ID")" == "true" ]]
then

    passed "PostgreSQL container is running"

else

    failed "PostgreSQL container is not running"

fi


# ==========================================
# INF-004: PostgreSQL readiness
# ==========================================

if docker compose exec -T postgres \
    pg_isready \
    -h 127.0.0.1 \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" > /dev/null
then

    passed "PostgreSQL is accepting connections"

else

    failed "PostgreSQL is not ready"

fi


# ==========================================
# Verify PostgreSQL client
# ==========================================

if ! command -v psql > /dev/null 2>&1; then

    failed "Install postgresql-client first"

fi


# ==========================================
# INF-005: Application authentication
# ==========================================

if execute_sql "SELECT 1;" > /dev/null; then

    passed "Application authentication successful"

else

    failed "Application authentication failed"

fi


# ==========================================
# INF-006: Database name
# ==========================================

CURRENT_DATABASE="$(
    execute_sql "SELECT current_database();"
)"

if [[ "$CURRENT_DATABASE" == "$POSTGRES_DB" ]]; then

    passed "Connected to database $CURRENT_DATABASE"

else

    failed "Unexpected database"

fi


# ==========================================
# INF-007: Application user
# ==========================================

CURRENT_USER="$(
    execute_sql "SELECT current_user;"
)"

if [[ "$CURRENT_USER" == "$APP_DB_USER" ]]; then

    passed "Application user is $CURRENT_USER"

else

    failed "Unexpected application user"

fi


# ==========================================
# INF-008: Application schema
# ==========================================

CURRENT_SCHEMA="$(
    execute_sql "SELECT current_schema();"
)"

if [[ "$CURRENT_SCHEMA" == "trustqa" ]]; then

    passed "Application schema is trustqa"

else

    failed "Unexpected application schema"

fi


# ==========================================
# INF-009: Superuser privileges
# ==========================================

IS_SUPERUSER="$(
    execute_sql "
        SELECT rolsuper
        FROM pg_roles
        WHERE rolname = current_user;
    "
)"

if [[ "$IS_SUPERUSER" == "f" ]]; then

    passed "Application user has no superuser privileges"

else

    failed "Application user has superuser privileges"

fi


# ==========================================
# INF-010: Schema creation privileges
# ==========================================

CAN_CREATE="$(
    execute_sql "
        SELECT has_schema_privilege(
            current_user,
            'trustqa',
            'CREATE'
        );
    "
)"

if [[ "$CAN_CREATE" == "f" ]]; then

    passed "Application cannot create schema objects"

else

    failed "Unexpected schema creation privileges"

fi


# ==========================================
# INF-011: PostgreSQL major version
# ==========================================

PG_MAJOR_VERSION="$(
    execute_sql "
        SELECT current_setting(
            'server_version_num'
        )::integer / 10000;
    "
)"

if [[ "$PG_MAJOR_VERSION" == "17" ]]; then

    passed "PostgreSQL major version is 17"

else

    failed "Unexpected PostgreSQL version"

fi


# ==========================================
# INF-012: SQL execution
# ==========================================

SQL_RESULT="$(
    execute_sql "SELECT 10 + 20;"
)"

if [[ "$SQL_RESULT" == "30" ]]; then

    passed "SQL query executed successfully"

else

    failed "SQL query verification failed"

fi


# ==========================================
# Summary
# ==========================================

echo
echo "=========================================="
echo "ALL 12 INFRASTRUCTURE CHECKS PASSED"
echo "=========================================="