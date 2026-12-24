# TRUST-QA Database Architecture

## 1. Purpose

TRUST-QA uses lightweight database testing and
PostgreSQL-backed integration testing to evaluate
persistence behavior across different environments.

## 2. Database architecture

```mermaid
flowchart TD
    A[CourseService] --> B[CourseRepository]
    B --> C[Spring Data JPA]

    C --> D[(H2 Test Database)]
    C --> E[(PostgreSQL)]

    F[Testcontainers] --> E
    G[Docker Compose] --> E
    H[Flyway] --> E

    I[Database Assertions] --> E
```

The database environments represent separate execution
contexts. Application tests do not require simultaneous
connections to both database engines.

## 3. Database environments

| Environment | Purpose |
|---|---|
| H2 | Lightweight database verification |
| PostgreSQL | Database-specific integration behavior |
| Testcontainers | Isolated integration infrastructure |
| Docker Compose | Local application infrastructure |
| Performance database | Isolated workload execution |

## 4. Course persistence model

The following diagram provides a conceptual representation
of the course entity.

```mermaid
erDiagram
    COURSES {
        UUID id PK
        string code UK
        string title
        string description
        integer duration_minutes
        string status
        datetime created_at
        datetime updated_at
        long version
    }
```

The versioned Flyway SQL files define the authoritative
physical schema, SQL types, indexes and constraints.

## 5. Data integrity

| Data element | Quality consideration |
|---|---|
| id | Unique record identity |
| code | Course code uniqueness |
| title | Valid course representation |
| description | Optional descriptive information |
| duration_minutes | Duration validation |
| status | Valid application state |
| created_at | Creation audit information |
| updated_at | Modification audit information |
| version | Concurrent modification detection |

## 6. Schema migrations

Flyway manages versioned database migrations.

| Version | Migration | Responsibility |
|---|---|---|
| V1 | [Create courses table](../../src/main/resources/db/migration/V1__create_courses_table.sql) | Initial schema |
| V2 | [Add course indexes](../../src/main/resources/db/migration/V2__add_course_indexes.sql) | Index definitions |
| V3 | [Add course constraints](../../src/main/resources/db/migration/V3__add_course_constraints.sql) | Database integrity constraints |

```mermaid
flowchart LR
    A[Empty Database] --> B[V1 Create Table]
    B --> C[V2 Add Indexes]
    C --> D[V3 Add Constraints]
    D --> E[Schema Verification]
```

Applied migrations should remain versioned and reproducible.
New schema changes should be introduced through subsequent
migration files.

## 7. Integration test infrastructure

Database integration support includes:

- [AbstractPostgresIT.java](../../src/test/java/qa/course/integration/AbstractPostgresIT.java)
- [AbstractPostgresApiIT.java](../../src/test/java/qa/course/integration/AbstractPostgresApiIT.java)
- [PostgresTestDatabase.java](../../src/test/java/qa/course/integration/PostgresTestDatabase.java)
- [DatabaseAssertions.java](../../src/test/java/qa/course/integration/DatabaseAssertions.java)
- [CourseMigrationCheck.java](../../src/test/java/qa/course/integration/CourseMigrationCheck.java)

## 8. Test database initialization

```mermaid
sequenceDiagram
    participant T as Integration Test
    participant C as Testcontainers
    participant P as PostgreSQL
    participant F as Flyway

    T->>C: Request test database
    C->>P: Start PostgreSQL
    P-->>C: Database available
    C-->>T: Connection configuration
    F->>P: Apply schema migrations
    P-->>F: Migration results
    T->>P: Execute database assertions
    P-->>T: Stored state
```

The diagram illustrates the conceptual lifecycle of
database-backed integration tests.

## 9. Transaction integrity

Transaction testing evaluates whether failed operations
leave persistent data in an expected state.

Key verification areas include:

- Successful persistence.
- Database constraint enforcement.
- Duplicate course code handling.
- Rollback behavior.
- Consistency after failed operations.

## 10. Optimistic concurrency control

```mermaid
sequenceDiagram
    participant A as Client A
    participant B as Client B
    participant D as Database

    A->>D: Read course version N
    B->>D: Read course version N

    A->>D: Update using version N
    D-->>A: Update accepted

    B->>D: Update using stale version N
    D-->>B: Concurrent modification detected
```

The expected behavior is to prevent an outdated
modification from silently overwriting a newer version.

## 11. Database configuration

| Configuration file | Purpose |
|---|---|
| [application.yml](../../src/main/resources/application.yml) | Application defaults |
| [application-postgres.yml](../../src/main/resources/application-postgres.yml) | PostgreSQL profile |
| [application-test.yml](../../src/test/resources/application-test.yml) | Test profile |
| [application-pgcontainer.yml](../../src/test/resources/application-pgcontainer.yml) | Container integration profile |
| [01-roles.sql](../../src/test/resources/db/bootstrap/01-roles.sql) | Test database role initialization |

## 12. Further reading

- [PostgreSQL documentation](../postgresql.md)
- [Test architecture](test-architecture.md)
- [System architecture](system-architecture.md)
