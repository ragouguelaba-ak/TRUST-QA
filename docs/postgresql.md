# TRUST-QA PostgreSQL Infrastructure

## Overview

TRUST-QA uses PostgreSQL 17 for production-like local
database development.

The existing automated tests use isolated H2 databases.

## Requirements

- Java 21
- Maven
- Docker Engine
- Docker Compose
- PostgreSQL client
- OpenSSL

## Database configuration

| Property | Value |
|---|---|
| Database | trustqa |
| Application schema | trustqa |
| PostgreSQL version | 17 |
| Host | 127.0.0.1 |
| Host port | 5436 |
| Container port | 5432 |
| Application port | 8085 |
| Docker volume | trustqa_postgres_data |
| Docker network | trustqa_network |

## Environment configuration

Copy the template.

```bash
cp .env.example .env
chmod 600 .env
```

Replace both password placeholders with separate
randomly generated credentials before starting PostgreSQL.

Do not commit the .env file.

## Start PostgreSQL

```bash
docker compose up -d --wait postgres
```

## Verify PostgreSQL

```bash
./scripts/check-postgres.sh
```

## Start Spring Boot

```bash
./scripts/start-postgres-app.sh
```

## Inspect logs

```bash
docker compose logs -f postgres
```

## Stop PostgreSQL

```bash
docker compose stop postgres
```

## Remove the container while preserving data

```bash
docker compose down
```

## Run regression testing

```bash
mvn clean verify
python3 scripts/test-summary.py
python3 scripts/quality-gate.py
```

## Database migrations

Flyway migrations will manage application tables
starting in Sprint 3, Step 2.

## Security

- PostgreSQL is bound to localhost.
- Application credentials are stored locally.
- The application account has restricted privileges.
- Database administration uses a separate account.
- Database initialization scripts contain no passwords.