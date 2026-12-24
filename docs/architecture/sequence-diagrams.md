# TRUST-QA Sequence Diagrams

## 1. Purpose

These diagrams illustrate application interactions,
test observations and expected failure handling.

They describe conceptual flows rather than exact Java
method signatures.

## 2. Successful course creation

```mermaid
sequenceDiagram
    actor Client
    participant C as CourseController
    participant S as CourseService
    participant R as CourseRepository
    participant D as PostgreSQL

    Client->>C: Submit course request
    C->>C: Validate request
    C->>S: Request course creation
    S->>R: Check existing course code
    R->>D: Execute lookup
    D-->>R: No matching course
    R-->>S: Course code available
    S->>R: Persist course
    R->>D: Insert record
    D-->>R: Stored record
    R-->>S: Persistent entity
    S-->>C: Course response
    C-->>Client: Successful HTTP response
```

### Verification objectives

- Valid request accepted.
- Required fields persisted.
- Generated identifier returned.
- Response matches stored data.
- Database state remains consistent.

## 3. Invalid request handling

```mermaid
sequenceDiagram
    actor Client
    participant W as Spring MVC
    participant V as Request Validation
    participant E as GlobalExceptionHandler

    Client->>W: Submit invalid course
    W->>V: Validate input
    V-->>W: Validation failure
    W->>E: Handle validation exception
    E-->>Client: HTTP error response
```

### Verification objectives

- Invalid input rejected.
- Expected HTTP error returned.
- Error response contains appropriate details.
- Invalid input does not create a persistent record.

## 4. Duplicate course code

```mermaid
sequenceDiagram
    actor Client
    participant C as CourseController
    participant S as CourseService
    participant R as CourseRepository
    participant E as GlobalExceptionHandler

    Client->>C: Submit existing course code
    C->>S: Request creation
    S->>R: Check course code
    R-->>S: Existing course
    S-->>E: DuplicateCourseCodeException
    E-->>Client: Conflict response
```

### Verification objectives

- Duplicate operation rejected.
- Existing course preserved.
- Duplicate database record prevented.

Database constraints provide an additional enforcement
layer for competing requests.

## 5. Missing course retrieval

```mermaid
sequenceDiagram
    actor Client
    participant C as CourseController
    participant S as CourseService
    participant R as CourseRepository
    participant E as GlobalExceptionHandler

    Client->>C: Request unknown identifier
    C->>S: Retrieve course
    S->>R: Find course
    R-->>S: No matching record
    S-->>E: CourseNotFoundException
    E-->>Client: Not found response
```

## 6. Concurrent modification

```mermaid
sequenceDiagram
    participant A as Request A
    participant B as Request B
    participant S as Application
    participant D as PostgreSQL

    A->>S: Load course
    B->>S: Load same course
    S->>D: Read current version
    D-->>S: Version N

    A->>S: Submit modification
    S->>D: Update version N
    D-->>S: Update successful

    B->>S: Submit outdated modification
    S->>D: Update version N
    D-->>S: No matching version

    S-->>B: Concurrent modification failure
```

### Verification objectives

- Detect stale modifications.
- Prevent silent lost updates.
- Preserve committed data.
- Verify consistent final database state.

## 7. Transaction rollback

```mermaid
sequenceDiagram
    participant T as Integration Test
    participant S as Service
    participant D as Database

    T->>S: Execute transactional operation
    S->>D: Begin transaction
    S->>D: Perform database operation
    D-->>S: Operation failure
    S->>D: Roll back transaction
    S-->>T: Expected exception
    T->>D: Verify persistent state
    D-->>T: Rollback result
```

## 8. End-to-end API verification

```mermaid
sequenceDiagram
    participant T as REST Assured
    participant A as Spring Boot
    participant D as PostgreSQL
    participant V as Database Assertions

    T->>A: Send HTTP request
    A->>D: Persist application state
    D-->>A: Persistence result
    A-->>T: HTTP response

    T->>T: Validate status and response body

    T->>V: Request independent database check
    V->>D: Read stored state
    D-->>V: Database result
    V-->>T: Assertion result
```

## 9. Performance testing

```mermaid
sequenceDiagram
    participant K as k6
    participant A as Spring Boot API
    participant P as Performance Database
    participant Q as Quality Gates

    K->>A: Generate workload
    A->>P: Execute database operations
    P-->>A: Return results
    A-->>K: HTTP responses

    K->>Q: Submit performance measurements
    P->>Q: Supply database verification results
    Q-->>K: Pass or fail
```

## 10. Related documentation

- [System architecture](system-architecture.md)
- [Test architecture](test-architecture.md)
- [Database architecture](database-architecture.md)
- [Release architecture](release-architecture.md)
