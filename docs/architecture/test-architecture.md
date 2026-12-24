# TRUST-QA Test Automation Architecture

## 1. Purpose

The automated test suite evaluates application behavior,
business rules, HTTP contracts, database persistence,
concurrency and release integrity.

Test responsibilities are distributed across multiple
verification levels to support defect diagnosis.

## 2. Testing architecture

```mermaid
flowchart TD
    A[Quality Engineering]

    A --> B[Application Tests]
    A --> C[Non-functional Tests]
    A --> D[Release Verification]

    B --> E[Entity and Service Tests]
    B --> F[Controller Tests]
    B --> G[Repository Tests]
    B --> H[End-to-End API Tests]

    C --> I[Concurrency Tests]
    C --> J[Performance Tests]
    C --> K[Mutation Testing]

    D --> L[Dependency Analysis]
    D --> M[SBOM Verification]
    D --> N[Signature and Provenance Checks]
```

## 3. Test execution baseline

The v0.3.0 release cycle recorded the following
application test results.

| Execution engine | Tests | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|
| Maven Surefire | 114 | 0 | 0 | 0 |
| Maven Failsafe | 104 | 0 | 0 | 0 |
| Total | 218 | 0 | 0 | 0 |

Surefire and Failsafe are execution categories.
They do not independently establish the architectural
level of every test.

## 4. Test execution lifecycle

```mermaid
flowchart TD
    A[Maven Clean Verify] --> B[Compile Application]
    B --> C[Compile Tests]
    C --> D[Surefire]
    D --> E[Package Application]
    E --> F[Failsafe Integration Tests]
    F --> G[Verification]
    G --> H[Coverage Reports]
    H --> I[Additional Quality Gates]
```

## 5. Unit and business rule testing

### Entity tests

- [CourseTest.java](../../src/test/java/qa/course/entity/CourseTest.java)
- [QuizTest.java](../../src/test/java/qa/QuizTest.java)

Objectives include domain behavior, state changes and
behavioral regression detection.

### Service tests

- [CourseServiceTest.java](../../src/test/java/qa/course/service/CourseServiceTest.java)

Mockito supports isolation of service behavior from
database infrastructure.

```mermaid
flowchart LR
    A[JUnit Test] --> B[CourseService]
    B --> C[Mock CourseRepository]
    C --> B
    B --> D[Assertions]
    A --> E[Interaction Verification]
```

Service tests support verification of:

- Successful business operations.
- Missing resources.
- Duplicate course codes.
- Invalid business conditions.
- Repository interactions.
- Exceptional execution paths.

## 6. Controller and validation testing

- [CourseControllerTest.java](../../src/test/java/qa/course/controller/CourseControllerTest.java)
- [CourseValidationTest.java](../../src/test/java/qa/course/controller/CourseValidationTest.java)

The controller test layer evaluates HTTP behavior using
Spring testing infrastructure.

Verification areas include:

- HTTP status codes.
- Request body binding.
- Response serialization.
- Invalid input.
- Validation boundaries.
- Exception mapping.
- Error response structure.

## 7. Repository testing

- [CourseRepositoryTest.java](../../src/test/java/qa/course/repository/CourseRepositoryTest.java)
- [CourseRepositoryPostgresIT.java](../../src/test/java/qa/course/integration/CourseRepositoryPostgresIT.java)

Repository tests evaluate persistence behavior,
database queries and integrity constraints.

PostgreSQL-backed tests provide database-specific
verification.

## 8. End-to-end API testing

- [CourseApiIT.java](../../src/test/java/qa/course/integration/CourseApiIT.java)
- [CoursePostgresApiIT.java](../../src/test/java/qa/course/integration/CoursePostgresApiIT.java)

```mermaid
flowchart LR
    A[REST Assured] --> B[HTTP Request]
    B --> C[Spring Boot Application]
    C --> D[(Test Database)]
    C --> E[HTTP Response]
    E --> F[API Assertions]
    D --> G[Database Assertions]
```

The API integration layer supports verification of
complete request processing and persistence.

Database assertions provide an additional observation
point for checking stored application state.

## 9. Concurrency testing

- [CourseConcurrencyIT.java](../../src/test/java/qa/course/integration/CourseConcurrencyIT.java)

Concurrency verification evaluates competing operations,
optimistic locking and transaction behavior.

The principal quality risks include:

- Lost updates.
- Duplicate persistence.
- Inconsistent state.
- Incorrect transaction rollback.
- Unexpected concurrent request outcomes.

## 10. Test infrastructure

| Component | Responsibility |
|---|---|
| AbstractPostgresIT | Shared PostgreSQL integration infrastructure |
| AbstractPostgresApiIT | Shared PostgreSQL API test infrastructure |
| PostgresContainerIT | PostgreSQL container verification |
| PostgresTestDatabase | Test database support |
| DatabaseAssertions | Database assertion utilities |
| CourseMigrationCheck | Migration verification support |
| CourseData | Course test data representation |
| CourseTestDataFactory | Reusable course fixtures |
| CourseApiTestDataFactory | API test data construction |

Source locations:

- [Integration test directory](../../src/test/java/qa/course/integration/)
- [Fixture directory](../../src/test/java/qa/course/fixture/)

## 11. Framework integration tests

The project also contains tests for supporting framework
integration.

| Test | Purpose |
|---|---|
| TrustQaApplicationTest | Spring application initialization |
| DatabaseIntegrationTest | Database integration |
| MockitoIntegrationTest | Mockito integration |
| MockMvcIntegrationTest | Spring MVC testing integration |
| QuizApiTest | Original quiz HTTP behavior |

## 12. Test data management

Test data factories centralize fixture creation.

The intended testing approach is to:

- Keep tests independent.
- Generate identifiable test records.
- Reduce duplicated setup.
- Separate valid and invalid test scenarios.
- Verify persistent effects independently.
- Avoid reliance on test execution order.

## 13. Mutation testing

PIT evaluates the ability of the selected tests to
detect artificial changes in application behavior.

Recorded mutation testing results:

| Metric | Result |
|---|---:|
| Generated mutations | 31 |
| Killed mutations | 31 |
| Surviving mutations | 0 |
| Mutations without coverage | 0 |
| Mutation kill rate | 100% |

These results apply to the configured mutation targets
for the recorded execution.

## 14. Coverage and reporting

| Tool | Responsibility |
|---|---|
| JaCoCo | Line and branch coverage |
| PIT | Mutation testing |
| Allure | Automated test reporting |
| Surefire | Test execution reports |
| Failsafe | Integration test execution reports |
| Python scripts | Consolidated quality verification |

## 15. Performance testing

Performance testing covers five workload types:

- Smoke.
- Load.
- Stress.
- Spike.
- Soak.

See the [Sprint 3 benchmarks](../performance/sprint-3-benchmarks.md).

## 16. Release tooling tests

Python regression tests exercise release automation,
including artifact integrity and verification behavior.

- [Release tooling tests](../../scripts/test-release-tools.py)
- [Provenance tests](../../scripts/test-provenance.py)
- [Consumer verification tests](../../scripts/test-consumer-verification.py)

These checks are tracked separately from the Java
application test inventory.

## 17. Test execution commands

### Full regression

```bash
mvn -B -ntp clean verify
```

### Service tests

```bash
mvn test -Dtest=CourseServiceTest
```

### Controller validation tests

```bash
mvn test -Dtest=CourseValidationTest
```

### PostgreSQL repository integration tests

```bash
mvn verify -Dit.test=CourseRepositoryPostgresIT
```

### Concurrency integration tests

```bash
mvn verify -Dit.test=CourseConcurrencyIT
```

### Release tooling regression tests

```bash
python3 scripts/test-provenance.py
python3 scripts/test-consumer-verification.py
```

## 18. Further reading

- [System architecture](system-architecture.md)
- [Database architecture](database-architecture.md)
- [Release architecture](release-architecture.md)
- [Sequence diagrams](sequence-diagrams.md)
