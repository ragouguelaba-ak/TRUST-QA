#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(
    cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo "TRUST-QA POSTGRESQL AND FLYWAY"
echo "=========================================="

# Verify configuration file

if [[ ! -f .env ]]; then

    echo "ERROR: Missing .env file"

    exit 1
fi

# Load trusted local configuration

source .env

# Validate configuration

: "${POSTGRES_DB:?Missing POSTGRES_DB}"

: "${POSTGRES_PORT:?Missing POSTGRES_PORT}"

: "${APP_DB_USER:?Missing APP_DB_USER}"

: "${APP_DB_PASSWORD:?Missing APP_DB_PASSWORD}"

: "${MIGRATION_DB_USER:?Missing MIGRATION_DB_USER}"

: "${MIGRATION_DB_PASSWORD:?Missing MIGRATION_DB_PASSWORD}"

APP_PORT="${APP_PORT:-8085}"

# Start PostgreSQL

echo
echo "Starting PostgreSQL infrastructure"

docker compose up \
    -d \
    --wait \
    --wait-timeout 120 \
    postgres

# Verify infrastructure

echo
echo "Verifying PostgreSQL infrastructure"

./scripts/check-postgres.sh

# Verify migration account

echo
echo "Verifying Flyway migration credentials"

PGPASSWORD="$MIGRATION_DB_PASSWORD" \
PGCONNECT_TIMEOUT=5 \
psql \
    -X \
    -h 127.0.0.1 \
    -p "$POSTGRES_PORT" \
    -U "$MIGRATION_DB_USER" \
    -d "$POSTGRES_DB" \
    -v ON_ERROR_STOP=1 \
    -c "SELECT current_user, current_schema();"

# Export Spring Boot variables

export POSTGRES_DB
export POSTGRES_PORT

export APP_DB_USER
export APP_DB_PASSWORD

export MIGRATION_DB_USER
export MIGRATION_DB_PASSWORD

export APP_PORT

# Remove administrator credentials
# from the application environment

unset POSTGRES_USER
unset POSTGRES_PASSWORD

echo
echo "Database: $POSTGRES_DB"
echo "Application user: $APP_DB_USER"
echo "Migration user: $MIGRATION_DB_USER"
echo "Application port: $APP_PORT"

echo
echo "Starting Spring Boot application"

exec mvn spring-boot:run \
    -Dspring-boot.run.profiles=postgres