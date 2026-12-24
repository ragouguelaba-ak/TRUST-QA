# TRUST-QA Test Strategy

## 1. Document control

| Property | Value |
|---|---|
| Project | TRUST-QA |
| Document ID | TQA-STR-001 |
| Document type | Test Strategy |
| Version | 1.0 |
| Release baseline | v0.3.0 |
| Primary application | Course Management REST API |
| Methodology | Risk-based and automated testing |
| Reference framework | ISTQB CTFL v4.0.1 |

## 2. Purpose

This document defines the testing objectives, responsibilities,
techniques, environments, quality requirements and release
criteria for TRUST-QA.

The strategy establishes a repeatable approach to evaluating
application behavior, persistence, concurrency, performance
and software delivery integrity.

## 3. Testing objectives

The testing process aims to:

- Detect defects during development.
- Verify functional requirements.
- Validate REST API behavior.
- Protect existing functionality against regression.
- Verify database integrity.
- Evaluate concurrent operations.
- Measure application performance.
- Evaluate the effectiveness of automated tests.
- Identify reported dependency vulnerabilities.
- Verify release artifact integrity and provenance.

## 4. System under test

The primary system under test is a Spring Boot application
providing course management functionality.

The application contains:

- REST controllers.
- Request and response data transfer objects.
- Business services.
- Domain entities.
- Repository interfaces.
- Exception handling.
- Database migration scripts.
- PostgreSQL integration infrastructure.

The original quiz component remains part of the regression suite.

## 5. Test scope

### In scope

| Area | Verification objective |
|---|---|
| Course management | Verify supported business operations |
| Request validation | Reject invalid application input |
| Error handling | Verify HTTP error representations |
| Persistence | Verify stored application state |
| Database migrations | Verify schema initialization |
| Data integrity | Verify database constraints |
| Concurrency | Detect conflicting operations |
| Transactions | Verify rollback behavior |
| Performance | Evaluate latency and throughput |
| Dependency analysis | Identify reported vulnerabilities |
| Release integrity | Verify artifacts and source provenance |

### Outside the current automated scope

The following areas are excluded from the v0.3.0
automated testing baseline:

- Browser-based user interface testing.
- Cross-browser compatibility.
- Mobile device compatibility.
- Visual regression testing.
- Accessibility testing.
- Consumer-driven API contract testing.
- Production disaster recovery testing.
- Comprehensive authentication and authorization testing.
- Comprehensive application penetration testing.

These areas may be introduced in subsequent development phases.

## 6. Testing principles

The project applies the following engineering principles:

1. Begin testing during implementation.
2. Prioritize scenarios according to product risk.
3. Maintain repeatable automated tests.
4. Isolate test data and infrastructure where practical.
5. Evaluate successful and unsuccessful operations.
6. Verify observable outcomes.
7. Preserve regression coverage.
8. Investigate intermittent test failures.
9. Maintain traceable test evidence.
10. Review residual risk before release.

## 7. Risk-based testing

Testing priorities are informed by the likelihood and
impact of product failures.

The project uses a five-level ordinal scale for each dimension.

Risk score = Likelihood × Impact

| Score | Classification | Testing priority |
|---|---|---|
| 20–25 | Critical | Immediate |
| 12–19 | High | Before release |
| 6–11 | Medium | Planned regression |
| 1–5 | Low | Scheduled review |

The scoring model is a project-specific prioritization aid.
Scores are qualitative assessments rather than measured
failure probabilities.

See the [quality risk register](risk-register.md).

## 8. Test levels

```mermaid
flowchart TD
    A[Testing Strategy]

    A --> B[Component Testing]
    A --> C[Component Integration Testing]
    A --> D[System Testing]
    A --> E[Release Verification]

    B --> F[Domain Entities]
    B --> G[Business Services]

    C --> H[Controller Integration]
    C --> I[Repository Integration]

    D --> J[REST API Workflows]
    D --> K[Concurrency]
    D --> L[Performance]

    E --> M[Artifact Integrity]
    E --> N[Supply Chain Verification]
```

### Component testing

Component testing evaluates individual application units.

Tools:

- JUnit Jupiter.
- Mockito.

Examples:

- Course entity behavior.
- Service business operations.
- Repository interaction verification.
- Exceptional execution paths.

### Component integration testing

Component integration testing evaluates interactions
between application components.

Tools:

- Spring Boot Test.
- MockMvc.
- Spring Data JPA.
- H2.
- PostgreSQL.

Examples:

- HTTP request binding.
- Response serialization.
- Repository persistence.
- Database constraint enforcement.

### System testing

System testing evaluates the application through its
external interfaces.

Tools:

- REST Assured.
- PostgreSQL.
- Testcontainers.
- Docker Compose.

Examples:

- Complete course management workflows.
- End-to-end data persistence.
- Concurrent operations.
- Transaction consistency.

### Release verification

Release verification evaluates the packaged application
and supporting release evidence.

Tools:

- GitHub Actions.
- OWASP Dependency-Check.
- CycloneDX.
- Sigstore Cosign.
- GitHub CLI.
- Python.
- Bash.

## 9. Test types

| Test type | Objective | Implementation |
|---|---|---|
| Functional | Verify application behavior | JUnit and REST Assured |
| Regression | Detect unintended changes | Maven and GitHub Actions |
| Integration | Verify component interactions | Spring Boot Test |
| Database | Verify data integrity | JPA and PostgreSQL |
| Concurrency | Verify competing operations | Java concurrency tests |
| Performance | Evaluate workload behavior | k6 |
| Mutation | Evaluate test effectiveness | PIT |
| Dependency security | Analyze dependency findings | OWASP Dependency-Check |
| Release integrity | Verify distributed artifacts | Cosign and GitHub CLI |

## 10. Test design techniques

The test design process uses:

- Equivalence partitioning.
- Boundary value analysis.
- Decision table testing.
- State transition testing.
- Error guessing.
- Positive testing.
- Negative testing.
- Experience-based exploratory testing.

Detailed examples are provided in
[Test design techniques](test-design-techniques.md).

## 11. Test automation strategy

Automation is prioritized when a test:

- Protects a high-risk business operation.
- Is executed frequently.
- Has deterministic expected results.
- Requires multiple data combinations.
- Evaluates repeated regression behavior.
- Benefits from automated environment setup.
- Requires repeatable workload generation.

Manual review remains appropriate for:

- Exploratory investigation.
- Ambiguous requirements.
- Documentation review.
- User experience assessment.
- Risk acceptance decisions.
- Investigation of unexpected behavior.

## 12. Test automation architecture

```mermaid
flowchart TD
    A[Source Code Change] --> B[Automated Build]

    B --> C[Component Tests]
    C --> D[Integration Tests]
    D --> E[Coverage Analysis]

    E --> F[Mutation Testing]
    F --> G[Security Verification]
    G --> H[Release Verification]

    H --> I[Test Evidence]
```

This diagram presents logical verification stages.
GitHub Actions may execute independent workflows concurrently.

See the [test architecture](../architecture/test-architecture.md).

## 13. Test environments

| Environment | Purpose |
|---|---|
| Local development | Rapid feedback |
| H2 test environment | Lightweight persistence testing |
| PostgreSQL container | Database-specific integration testing |
| Docker Compose | Application infrastructure |
| Performance environment | Isolated workload testing |
| GitHub Actions | Continuous verification |
| Production release environment | Controlled artifact publication |

## 14. Test data management

Test data should be:

- Deterministic where practical.
- Independent between test scenarios.
- Identifiable during failure investigation.
- Representative of valid and invalid conditions.
- Free from real customer information.
- Cleaned up or isolated after execution.

Reusable test data components include:

- CourseTestDataFactory.
- CourseApiTestDataFactory.
- CourseData.
- PostgresTestDatabase.
- DatabaseAssertions.

## 15. Entry criteria

Testing can begin when the applicable requirements
are satisfied.

| ID | Entry criterion |
|---|---|
| ENT-001 | Source code is available |
| ENT-002 | Required dependencies resolve |
| ENT-003 | Required application components compile |
| ENT-004 | Required test environment is available |
| ENT-005 | Test data can be prepared |
| ENT-006 | Expected behavior is sufficiently defined |
| ENT-007 | Applicable database migrations are available |

## 16. Exit criteria

The release baseline defines the following automated
quality requirements.

| ID | Criterion | Required result |
|---|---|---|
| EXT-001 | Application test inventory | At least 218 |
| EXT-002 | Failed application tests | 0 |
| EXT-003 | Application test errors | 0 |
| EXT-004 | Unexpected skipped application tests | 0 |
| EXT-005 | Line coverage | At least 95% |
| EXT-006 | Branch coverage | At least 85% |
| EXT-007 | Mutation kill rate | At least 90% |
| EXT-008 | Blocking runtime dependency findings | 0 |
| EXT-009 | Blocking full-scan dependency findings | 0 |
| EXT-010 | SBOM validation | Pass |
| EXT-011 | Performance smoke verification | Pass |
| EXT-012 | Release artifact integrity | Pass |
| EXT-013 | Publication preflight | Pass |

Production publication additionally requires successful
signing and provenance verification.

The criteria describe the intended release policy.
Individual automated checks may be implemented in
different scripts and workflows.

## 17. Regression testing strategy

Regression execution is organized according to change scope.

| Change | Recommended regression scope |
|---|---|
| Entity | Entity and persistence tests |
| DTO | Validation and controller tests |
| Controller | Controller and API integration tests |
| Service | Service and API integration tests |
| Repository | Repository and PostgreSQL tests |
| Migration | Migration and database integration tests |
| Dependency | Full regression and security verification |
| Release workflow | Release tooling and workflow validation |
| Release candidate | Complete release verification |

Targeted execution provides rapid feedback during development.
Full verification remains necessary for release approval.

## 18. Defect management

Defects should include sufficient information for
reproduction, investigation and verification.

Required information includes:

- Defect identifier.
- Summary.
- Environment.
- Application version.
- Preconditions.
- Reproduction steps.
- Expected result.
- Actual result.
- Severity.
- Priority.
- Supporting evidence.
- Regression test reference.

See [defect management](defect-management.md).

## 19. Quality metrics

| Metric | Calculation |
|---|---|
| Test pass rate | Passed tests divided by executed tests |
| Line coverage | Covered lines divided by measurable lines |
| Branch coverage | Covered branches divided by measurable branches |
| Mutation kill rate | Killed mutations divided by generated mutations |
| HTTP failure rate | Failed requests divided by total requests |
| Throughput | Completed requests per second |
| P95 latency | 95th percentile response time |
| P99 latency | 99th percentile response time |

Percentages are calculated using the applicable measurement
population. Skipped tests and untested areas are reported
separately.

## 20. Recorded release baseline

| Metric | v0.3.0 result |
|---|---:|
| Application tests | 218 |
| Surefire tests | 114 |
| Failsafe tests | 104 |
| Application test failures | 0 |
| Application test errors | 0 |
| Skipped application tests | 0 |
| Line coverage | 97.56% |
| Branch coverage | 88.46% |
| Mutation kill rate | 100% |
| Publication preflight | 39/39 |
| Post-release audit | 33/33 |

The mutation score applies to the configured mutation
testing targets.

These results represent recorded executions during
the v0.3.0 release cycle.

## 21. Roles and responsibilities

TRUST-QA is an independently developed engineering project.

The following responsibilities describe functional roles.
They may be performed by the same project maintainer.

| Responsibility | Activities |
|---|---|
| Software development | Implementation and defect correction |
| Test engineering | Test design and automation |
| Quality engineering | Quality gates and measurement |
| Security engineering | Dependency and release integrity review |
| Release management | Publication authorization and verification |

## 22. Test reporting

Test evidence is generated through:

- Maven Surefire.
- Maven Failsafe.
- JaCoCo.
- PIT.
- Allure.
- k6.
- OWASP Dependency-Check.
- CycloneDX.
- GitHub Actions.
- Release audit scripts.

Generated build evidence is maintained separately from
application source code.

## 23. Residual risks

Remaining quality risks include:

- Differences between test and production infrastructure.
- Incomplete browser-level coverage.
- Unmeasured production workload characteristics.
- Concurrency schedules outside executed test scenarios.
- Dependencies with undisclosed vulnerabilities.
- Mutation operators outside the configured scope.
- Service failures outside controlled integration environments.

Positive test results reduce uncertainty within the
evaluated scope. They do not guarantee defect-free software.

## 24. Continuous improvement

Future improvements include:

- Browser automation.
- Cross-browser verification.
- Accessibility testing.
- API contract testing.
- Service virtualization.
- Expanded mutation testing.
- Authentication and authorization verification.
- Test stability monitoring.
- Historical quality trend reporting.

## 25. References

- [Project overview](../../README.md)
- [Test architecture](../architecture/test-architecture.md)
- [System architecture](../architecture/system-architecture.md)
- [Database architecture](../architecture/database-architecture.md)
- [Release architecture](../architecture/release-architecture.md)
- [Performance benchmarks](../performance/sprint-3-benchmarks.md)
- [Release verification](../releases/verification.md)
- [ISTQB Foundation Level](https://www.istqb.org/certifications/certified-tester-foundation-level)
