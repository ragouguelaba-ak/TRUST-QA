#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(
    cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
)"

cd "$PROJECT_ROOT"

echo "=========================================="
echo "TRUST-QA POSTGRESQL APPLICATION"
echo "=========================================="

# Verify environment file

if [[ ! -f .env ]]; then

    echo "ERROR: Missing .env file"

    exit 1
fi

# Load trusted local configuration

source .env

# Check required configuration

: "${POSTGRES_DB:?POSTGRES_DB is required}"

: "${POSTGRES_PORT:?POSTGRES_PORT is required}"

: "${APP_DB_USER:?APP_DB_USER is required}"

: "${APP_DB_PASSWORD:?APP_DB_PASSWORD is required}"

APP_PORT="${APP_PORT:-8085}"

echo
echo "Starting PostgreSQL infrastructure"

docker compose up \
    -d \
    --wait \
    --wait-timeout 120 \
    postgres

echo
echo "Checking database infrastructure"

./scripts/check-postgres.sh

echo
echo "Database: $POSTGRES_DB"
echo "PostgreSQL port: $POSTGRES_PORT"
echo "Application port: $APP_PORT"

# Export application configuration only

export POSTGRES_DB
export POSTGRES_PORT
export APP_DB_USER
export APP_DB_PASSWORD
export APP_PORT

unset POSTGRES_PASSWORD
unset POSTGRES_USER

echo
echo "Starting Spring Boot with postgres profile"

exec mvn spring-boot:run \
    -Dspring-boot.run.profiles=postgres