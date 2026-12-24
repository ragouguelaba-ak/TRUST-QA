# TRUST-QA System Architecture

## 1. Purpose

TRUST-QA is a Java-based software quality engineering
project built around a Spring Boot course management API.

The application provides a system under test for exercising
business rules, API validation, persistence, concurrent
operations and automated release verification.

## 2. System context

```mermaid
flowchart LR
    A[API Consumer] --> B[TRUST-QA REST API]
    C[Automated API Tests] --> B
    D[k6 Performance Tests] --> B
    B --> E[(PostgreSQL)]
    F[Flyway] --> E
    G[GitHub Actions] --> H[Automated Verification]
    H --> B
```

## 3. Architectural style

The course management application follows a layered
architecture with separate responsibilities for HTTP
request handling, business logic and persistence.

| Layer | Responsibility |
|---|---|
| Controller | HTTP request and response handling |
| DTO | Input and output representation |
| Service | Business operations and validation |
| Repository | Persistence operations |
| Entity | Persistent domain representation |
| Exception handling | Consistent application error handling |

## 4. Component architecture

```mermaid
flowchart TD
    A[HTTP Client] --> B[CourseController]

    B --> C[CourseRequest]
    B --> D[CourseService]

    D --> E[CourseRepository]
    D --> F[Course]

    F --> G[CourseStatus]

    E --> H[Spring Data JPA]
    H --> I[(Database)]

    D --> J[CourseResponse]
    J --> B

    B -. Exceptions .-> K[GlobalExceptionHandler]
    D -. Exceptions .-> K

    K --> L[ApiErrorResponse]
    L --> A
```

## 5. Application entry point

The Spring Boot entry point is:

- [TrustQaApplication.java](../../src/main/java/qa/TrustQaApplication.java)

It initializes the application context and application
components.

## 6. REST API layer

The controller exposes course management operations
through the `/api/courses` resource.

Implementation:

- [CourseController.java](../../src/main/java/qa/course/controller/CourseController.java)

Responsibilities include:

- Receiving HTTP requests.
- Binding request data.
- Applying request validation.
- Delegating operations to the service layer.
- Returning HTTP responses.

## 7. Data transfer objects

| Component | Responsibility |
|---|---|
| CourseRequest | Course request representation |
| CourseResponse | Course response representation |
| StrictMinutes | Duration input validation support |

Source files:

- [CourseRequest.java](../../src/main/java/qa/course/dto/CourseRequest.java)
- [CourseResponse.java](../../src/main/java/qa/course/dto/CourseResponse.java)
- [StrictMinutes.java](../../src/main/java/qa/course/dto/StrictMinutes.java)

The DTO boundary supports independent testing of request
validation and response serialization.

## 8. Business layer

The service layer coordinates course operations and
business rules.

Implementation:

- [CourseService.java](../../src/main/java/qa/course/service/CourseService.java)

The corresponding automated tests exercise business
behavior and repository interactions.

- [CourseServiceTest.java](../../src/test/java/qa/course/service/CourseServiceTest.java)

## 9. Domain model

The course domain includes a persistent entity and a
course status enumeration.

- [Course.java](../../src/main/java/qa/course/entity/Course.java)
- [CourseStatus.java](../../src/main/java/qa/course/enums/CourseStatus.java)

Course information includes:

- Unique identifier.
- Course code.
- Title.
- Description.
- Duration.
- Status.
- Creation and update timestamps.
- Version information.

Version information supports optimistic concurrency
control.

## 10. Persistence layer

The repository separates persistence operations from
business logic.

Implementation:

- [CourseRepository.java](../../src/main/java/qa/course/repository/CourseRepository.java)

Persistence behavior is tested against lightweight and
PostgreSQL-backed database environments.

## 11. Exception handling

```mermaid
flowchart TD
    A[Application Request] --> B{Operation succeeds?}
    B -->|Yes| C[CourseResponse]
    B -->|No| D[Exception]

    D --> E[GlobalExceptionHandler]
    E --> F[ApiErrorResponse]
    F --> G[HTTP Error Response]
```

| Exception | Business condition |
|---|---|
| CourseNotFoundException | Requested course cannot be found |
| DuplicateCourseCodeException | Course code conflicts with an existing course |
| InvalidCourseStatusException | Requested status operation is invalid |

Implementation:

- [GlobalExceptionHandler.java](../../src/main/java/qa/course/exception/GlobalExceptionHandler.java)
- [ApiErrorResponse.java](../../src/main/java/qa/course/exception/ApiErrorResponse.java)
- [CourseNotFoundException.java](../../src/main/java/qa/course/exception/CourseNotFoundException.java)
- [DuplicateCourseCodeException.java](../../src/main/java/qa/course/exception/DuplicateCourseCodeException.java)
- [InvalidCourseStatusException.java](../../src/main/java/qa/course/exception/InvalidCourseStatusException.java)

## 12. Configuration

| Configuration | Purpose |
|---|---|
| application.yml | Default application configuration |
| application-postgres.yml | PostgreSQL application configuration |
| application-test.yml | Automated test configuration |
| application-pgcontainer.yml | PostgreSQL container test configuration |

## 13. Original quiz component

The project retains its initial quiz implementation and
associated automated tests.

- [Quiz.java](../../src/main/java/qa/Quiz.java)
- [QuizTest.java](../../src/test/java/qa/QuizTest.java)
- [QuizApiTest.java](../../src/test/java/qa/QuizApiTest.java)
- [QuizServer.java](../../src/test/java/qa/QuizServer.java)

The quiz component provides regression coverage for the
earlier development stage.

## 14. Quality attributes

| Attribute | Supporting mechanism |
|---|---|
| Testability | Layered components and isolated tests |
| Maintainability | Separation of responsibilities |
| Data integrity | Database constraints and validation |
| Concurrency correctness | Optimistic locking tests |
| Reliability | Regression and integration tests |
| Performance | k6 workload scenarios |
| Traceability | Release metadata and Git history |
| Supply-chain integrity | Signed release artifacts and attestations |

## 15. Further reading

- [Test architecture](test-architecture.md)
- [Database architecture](database-architecture.md)
- [Release architecture](release-architecture.md)
- [Sequence diagrams](sequence-diagrams.md)
- [Project overview](../../README.md)
