# TRUST-QA Test Plan

## 1. Document control

| Property | Value |
|---|---|
| Document ID | TQA-PLN-001 |
| Project | TRUST-QA |
| Version | 1.0 |
| Application baseline | v0.3.0 |
| Test approach | Risk-based automated verification |
| Primary interface | Course Management REST API |
| Test management format | Markdown and CSV |

## 2. Purpose

This test plan defines the verification activities
for the TRUST-QA course management application.

The plan connects application behavior, product risks,
test cases and automated execution evidence.

## 3. Test objectives

- Verify course creation and retrieval.
- Verify course modification.
- Verify publication and archival operations.
- Validate request constraints.
- Verify business rule enforcement.
- Verify database integrity.
- Evaluate concurrent modifications.
- Validate standardized error responses.
- Prevent regression of existing functionality.
- Establish requirements traceability.

## 4. Test items

| Component | Verification responsibility |
|---|---|
| CourseController | REST API contract |
| CourseRequest | Input constraints and normalization |
| CourseResponse | Output representation |
| CourseService | Business rules |
| CourseRepository | Persistence |
| Course | Domain behavior |
| CourseStatus | State transitions |
| GlobalExceptionHandler | Error mapping |
| Flyway migrations | Database schema |
| Release tooling | Distribution integrity |

## 5. Functional scope

| ID | Function | Method | Resource |
|---|---|---|---|
| API-001 | Create course | POST | /api/courses |
| API-002 | List courses | GET | /api/courses |
| API-003 | Retrieve course | GET | /api/courses/{id} |
| API-004 | Update course | PUT | /api/courses/{id} |
| API-005 | Publish course | PATCH | /api/courses/{id}/publish |
| API-006 | Archive course | PATCH | /api/courses/{id}/archive |
| API-007 | List published courses | GET | /api/courses/published |

## 6. Input validation

| Field | Constraint |
|---|---|
| code | Required nonblank string up to 50 characters |
| title | Required nonblank string up to 200 characters |
| description | Optional string up to 2000 characters |
| durationMinutes | Required integer with minimum value 1 |

Course code and title have surrounding whitespace
removed by the request constructor.

## 7. Business rules

- Existing course codes cannot be reused for creation.
- Updating a course with its existing code is permitted.
- Updating a course to another existing code is rejected.
- Only draft courses can be published.
- Draft and published courses can be archived.
- Archived courses cannot be edited.
- Archived courses cannot be published.
- Archived courses cannot be archived again.
- Published course retrieval filters by published status.

## 8. Test approach

```mermaid
flowchart TD
    A[Application Requirements] --> B[Product Risk Analysis]
    B --> C[Test Scenario Design]
    C --> D[Test Cases]
    D --> E[Automation Mapping]
    E --> F[Test Execution]
    F --> G[Execution Evidence]
    G --> H[Traceability Review]
    H --> I[Release Decision]
```

## 9. Test environments

| ID | Environment | Purpose |
|---|---|---|
| ENV-001 | Java 21 and Maven | Application build |
| ENV-002 | H2 | Lightweight database testing |
| ENV-003 | PostgreSQL Testcontainers | Integration testing |
| ENV-004 | Docker Compose | Isolated infrastructure |
| ENV-005 | GitHub Actions | Continuous integration |
| ENV-006 | k6 performance environment | Workload evaluation |

## 10. Test data

A representative valid request is:

```json
{
  "code": "DRV-001",
  "title": "Road Signs",
  "description": "Introduction to road signs",
  "durationMinutes": 30
}
```

Test data should cover:

- Valid course records.
- Duplicate course codes.
- Missing identifiers.
- Invalid UUID values.
- Minimum numeric boundaries.
- Maximum string lengths.
- Empty and whitespace-only fields.
- Draft courses.
- Published courses.
- Archived courses.
- Concurrent modifications.

Each test should establish its own required state.

## 11. Test execution phases

| Phase | Activity |
|---|---|
| TP-01 | Environment verification |
| TP-02 | Component testing |
| TP-03 | Controller validation |
| TP-04 | Repository and migration testing |
| TP-05 | End-to-end API verification |
| TP-06 | Concurrency verification |
| TP-07 | Mutation testing |
| TP-08 | Performance evaluation |
| TP-09 | Dependency security analysis |
| TP-10 | Release verification |
| TP-11 | Requirements traceability reporting |

## 12. Entry criteria

- Application source is available.
- Required build dependencies resolve.
- Application compilation succeeds.
- Required test infrastructure is available.
- Test data can be prepared.
- Applicable requirements are documented.

## 13. Exit criteria

| Criterion | Target |
|---|---|
| Application tests | At least 218 |
| Test failures | 0 |
| Test errors | 0 |
| Unexpected skipped tests | 0 |
| Line coverage | At least 95% |
| Branch coverage | At least 85% |
| Mutation kill rate | At least 90% |
| Blocking dependency findings | 0 |
| Documented requirements with designed test cases | 100% |

Automation mapping completeness is measured independently.

A designed test case is not considered executed until
corresponding execution evidence has been reviewed.

## 14. Suspension criteria

Testing may be suspended when:

- Required infrastructure cannot initialize.
- The application cannot compile.
- Database initialization fails.
- Test fixtures cannot establish valid preconditions.
- An environment issue invalidates the test results.

## 15. Resumption criteria

Testing resumes after the blocking condition has been
corrected and the affected environment has been verified.

## 16. Deliverables

- Test strategy.
- Product risk register.
- Test plan.
- Requirements inventory.
- Test case catalog.
- Requirements traceability matrix.
- Automated execution reports.
- Coverage reports.
- Release verification evidence.

## 17. Related documentation

- [Test strategy](test-strategy.md)
- [Risk register](risk-register.md)
- [Test design techniques](test-design-techniques.md)
- [Defect management](defect-management.md)
- [Requirements traceability](requirements-traceability.md)
- [Requirements inventory](data/requirements.csv)
- [Test case catalog](data/test-cases.csv)
