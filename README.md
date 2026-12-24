# TRUST-QA

### Automated Quality Engineering and Secure Release Platform

[![Continuous Integration](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/tests.yml)
[![Security Verification](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/security.yml)
[![Software Bill of Materials](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/sbom.yml/badge.svg?branch=main)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/sbom.yml)
[![Release Automation](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/release.yml/badge.svg)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/release.yml)
[![GitHub Release](https://img.shields.io/github/v/release/ragouguelaba-ak/TRUST-QA)](https://github.com/ragouguelaba-ak/TRUST-QA/releases/latest)

![Java](https://img.shields.io/badge/Java-21-ED8B00)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-4-6DB33F)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED)
![Testing](https://img.shields.io/badge/Testing-JUnit%20%7C%20Mockito-25A162)
![Performance](https://img.shields.io/badge/Performance-k6-7D64FF)
![Supply Chain](https://img.shields.io/badge/Supply%20Chain-Sigstore-0052CC)

## Overview

TRUST-QA is a software quality engineering project demonstrating
automated testing, continuous verification, performance engineering
and secure software delivery for a Java Spring Boot application.

The application provides a course management REST API that serves
as the system under test.

The project exercises the software delivery lifecycle from
unit testing and database validation through signed release
publication and independent artifact verification.

## Engineering highlights

- Layered automated testing with JUnit and Mockito.
- REST API validation using MockMvc and REST Assured.
- PostgreSQL integration testing with Testcontainers.
- Database migration verification with Flyway.
- Concurrent request and optimistic locking tests.
- Transaction rollback verification.
- Performance testing across five k6 workload scenarios.
- Automated code coverage and mutation testing.
- Dependency vulnerability analysis.
- CycloneDX software inventory generation.
- GitHub Actions continuous integration.
- Sigstore keyless release signing.
- Independent release integrity and provenance verification.

## Release evidence

The following measurements were recorded during the
v0.3.0 release cycle.

| Engineering metric | Result |
|---|---:|
| Automated application tests | 218 |
| Surefire tests | 114 |
| Failsafe integration tests | 104 |
| Application test pass rate | 100% |
| JaCoCo line coverage | 97.56% |
| JaCoCo branch coverage | 88.46% |
| PIT mutation kill rate on configured targets | 100% |
| Runtime dependency findings in recorded scan | 0 |
| Full dependency findings in recorded scan | 0 |
| Performance scenarios | 5 |
| Final publication preflight checks | 39/39 |
| Post-release audit checks | 33/33 |
| Published release assets | 6 |
| Verified artifact attestations | 5/5 |

These measurements describe the recorded release cycle.
The workflow badges above reflect subsequent workflow executions.

## Architecture

```mermaid
flowchart TD
    A[REST API Clients] --> B[Spring Boot REST Controllers]
    B --> C[Service Layer]
    C --> D[Spring Data JPA]
    D --> E[(PostgreSQL)]
    F[Flyway Migrations] --> E

    G[MockMvc Tests] --> B
    H[Mockito Unit Tests] --> C
    I[Repository Integration Tests] --> D
    J[Testcontainers] --> E
    K[REST Assured] --> A
    L[k6 Performance Tests] --> A
```

## Technology stack

| Category | Technologies |
|---|---|
| Language | Java 21 |
| Application framework | Spring Boot 4 |
| Build automation | Maven |
| Unit testing | JUnit Jupiter |
| Mocking | Mockito |
| Controller testing | MockMvc |
| API testing | REST Assured |
| Persistence | Spring Data JPA |
| Databases | PostgreSQL, H2 |
| Database migrations | Flyway |
| Integration environment | Testcontainers |
| Containerization | Docker, Docker Compose |
| Performance testing | Grafana k6 |
| Code coverage | JaCoCo |
| Mutation testing | PIT |
| Test reporting | Allure |
| Dependency analysis | OWASP Dependency-Check |
| Software inventory | CycloneDX |
| CI/CD | GitHub Actions |
| Release signing | Sigstore Cosign |
| Artifact provenance | GitHub Artifact Attestations |
| Automation | Bash, Python |

## Test architecture

```mermaid
flowchart TD
    A[Automated Quality Verification]
    A --> B[Unit Tests]
    A --> C[Integration Tests]
    A --> D[Performance Tests]
    A --> E[Security and Release Tests]

    B --> B1[Entity Behavior]
    B --> B2[Business Rules]
    B --> B3[Mockito Interactions]

    C --> C1[REST API Contracts]
    C --> C2[PostgreSQL Persistence]
    C --> C3[Concurrency and Transactions]

    D --> D1[Smoke and Load]
    D --> D2[Stress and Spike]
    D --> D3[Soak]

    E --> E1[Dependency Analysis]
    E --> E2[SBOM Validation]
    E --> E3[Artifact Verification]
```

## Automated testing strategy

| Test level | Objective | Tools |
|---|---|---|
| Unit | Validate business logic and boundaries | JUnit, Mockito |
| Controller | Validate HTTP behavior and error responses | MockMvc |
| Repository | Validate persistence and database constraints | JPA, H2, PostgreSQL |
| Integration | Validate complete application workflows | REST Assured |
| Concurrency | Validate competing operations and consistency | Java concurrency utilities |
| Performance | Evaluate latency, throughput and stability | k6 |
| Mutation | Evaluate fault detection by automated tests | PIT |
| Security | Identify reported vulnerable dependencies | OWASP Dependency-Check |
| Release | Validate integrity and provenance | Cosign, GitHub CLI |

## Performance engineering

The performance suite uses isolated infrastructure to evaluate
application behavior under different workload patterns.

| Scenario | Objective |
|---|---|
| Smoke | Confirm basic API functionality |
| Load | Evaluate expected operational demand |
| Stress | Evaluate behavior under increasing demand |
| Spike | Evaluate sudden workload increases |
| Soak | Evaluate sustained execution |

### Recorded performance results

| Scenario | Requests | Requests/s | P95 | P99 | HTTP errors |
|---|---:|---:|---:|---:|---:|
| Smoke | 15 | 2.71 | 79.25 ms | 128.23 ms | 0.00% |
| Load | 3,339 | 27.58 | 50.70 ms | 69.75 ms | 0.00% |
| Stress | 11,595 | 64.07 | 44.61 ms | 70.53 ms | 0.00% |
| Spike | 7,728 | 151.91 | 100.25 ms | 183.37 ms | 0.00% |
| Soak | 12,603 | 13.99 | 41.53 ms | 63.43 ms | 0.00% |

The five selected executions contain 35,280 HTTP requests.
Seven recorded executions, including two additional smoke runs,
contain 35,310 HTTP requests.

Results depend on the test environment and workload configuration.
They are historical measurements and do not establish production
capacity guarantees.

## Quality gates

The release process enforces measurable quality requirements.

| Metric | Minimum requirement | Recorded result |
|---|---:|---:|
| Application tests | 218 | 218 |
| Line coverage | 95% | 97.56% |
| Branch coverage | 85% | 88.46% |
| Mutation kill rate | 90% | 100% |
| Blocking runtime vulnerabilities | 0 | 0 |
| Blocking full-scan vulnerabilities | 0 | 0 |

The mutation score applies to the configured mutation testing scope.

Dependency scan results reflect the configured analyzers,
dependency inventory and vulnerability data available at execution time.

## CI/CD pipeline

```mermaid
flowchart TD
    A[Push or Pull Request]
    A --> B[Build and Automated Tests]
    A --> C[Dependency Security Scan]
    A --> D[SBOM Generation]

    B --> E[Quality Gates]
    C --> E
    D --> E

    E --> F[Protected Main Branch]
    F --> G[Authorized Release Tag]
    G --> H[Release Verification]
    H --> I[Sigstore Signing]
    I --> J[Artifact Attestations]
    J --> K[GitHub Release]
    K --> L[Independent Consumer Verification]
```

## GitHub Actions workflows

| Workflow | Responsibility |
|---|---|
| [Continuous Integration](.github/workflows/tests.yml) | Regression tests and quality verification |
| [Security Verification](.github/workflows/security.yml) | Dependency security gates |
| [SBOM](.github/workflows/sbom.yml) | Software inventory generation |
| [Concurrency Stability](.github/workflows/concurrency.yml) | Concurrent execution verification |
| [Signing Rehearsal](.github/workflows/signing-rehearsal.yml) | Keyless signing validation |
| [Release Automation](.github/workflows/release.yml) | Release verification, signing and publication |

## Getting started

### Prerequisites

- Java 21
- Maven
- Docker with Docker Compose
- Python 3.12
- Git

Additional security and release operations require GitHub CLI
and Cosign.

### Clone the repository

```bash
git clone https://github.com/ragouguelaba-ak/TRUST-QA.git

cd TRUST-QA
```

### Verify the environment

```bash
java -version

mvn -version

python3 --version

docker --version

docker compose version
```

### Prepare the Docker transport dependency

```bash
bash scripts/bootstrap-docker-transport.sh
```

### Execute the automated test suite

```bash
mvn -B -ntp clean verify
```

### Generate test results

```bash
python3 scripts/test-summary.py

python3 scripts/quality-gate.py
```

### Execute individual test categories

```bash
mvn test -Dtest=CourseServiceTest

mvn test -Dtest=CourseControllerTest

mvn test -Dtest=CourseRepositoryTest
```

### Execute mutation testing

```bash
mvn -B -ntp test-compile \
  org.pitest:pitest-maven:mutationCoverage

python3 scripts/mutation-summary.py
```

### Execute performance testing

```bash
./scripts/run-performance.sh smoke

./scripts/run-performance.sh load

./scripts/run-performance.sh stress

./scripts/run-performance.sh spike

./scripts/run-performance.sh soak
```

Review the recorded results.

```bash
python3 scripts/performance-summary.py
```

### Execute dependency security analysis

```bash
bash scripts/run-security-checks.sh

python3 scripts/security-dashboard.py
```

Vulnerability data synchronization requires network access.
Initial synchronization can take additional time.

### Execute release verification

```bash
./scripts/release-check.sh dry-run

python3 scripts/release-dashboard.py
```

## Generated test reports

| Report | Location |
|---|---|
| Surefire | `target/surefire-reports/` |
| Failsafe | `target/failsafe-reports/` |
| JaCoCo | `target/site/jacoco/index.html` |
| PIT | `target/pit-reports/` |
| Allure results | `target/allure-results/` |
| Performance | `target/performance/` |
| Security | `target/security/` |
| SBOM | `target/sbom/` |
| Release candidate | `target/release/` |

## Software supply-chain security

The release process incorporates:

- Protected main branch.
- Restricted release tag creation.
- Release tag update and deletion restrictions.
- Production deployment environment restrictions.
- Automated dependency vulnerability scanning.
- CycloneDX JSON and XML software inventories.
- SHA-256 checksum manifests.
- Sigstore keyless signing.
- Certificate identity verification.
- GitHub artifact attestations.
- Independent consumer verification.

## Official release

### TRUST-QA v0.3.0

Published on December 24, 2026.

[Download the official release](https://github.com/ragouguelaba-ak/TRUST-QA/releases/tag/v0.3.0)

[View the production workflow](https://github.com/ragouguelaba-ak/TRUST-QA/actions/runs/51514801936)

Approved source commit:

```text
6934d471582b22147be3c58469cc0e143469e8a4
```

### Release artifacts

| File | Description |
|---|---|
| `trust-qa-0.3.0.jar` | Executable application |
| `trust-qa-sbom.json` | CycloneDX JSON inventory |
| `trust-qa-sbom.xml` | CycloneDX XML inventory |
| `release-metadata.json` | Release metadata |
| `SHA256SUMS` | SHA-256 integrity manifest |
| `SHA256SUMS.sigstore.json` | Sigstore signature bundle |

### Independent release verification

Use a trusted checkout of the verification scripts.

```bash
./scripts/download-release.sh v0.3.0
```

```bash
./scripts/verify-downloaded-release.sh \
  v0.3.0 \
  6934d471582b22147be3c58469cc0e143469e8a4 \
  "$HOME/TRUST-QA-downloads/v0.3.0"
```

See the [release verification guide](docs/releases/verification.md)
for additional instructions.

## Documentation

### Architecture documentation

| Document | Description |
|---|---|
| [System architecture](docs/architecture/system-architecture.md) | Application components and responsibilities |
| [Test architecture](docs/architecture/test-architecture.md) | Automated testing layers and execution |
| [Database architecture](docs/architecture/database-architecture.md) | Persistence, migrations and concurrency |
| [Release architecture](docs/architecture/release-architecture.md) | Secure software delivery |
| [Sequence diagrams](docs/architecture/sequence-diagrams.md) | Application and testing interactions |

### Test engineering documentation

| Document | Description |
|---|---|
| [Test strategy](docs/testing/test-strategy.md) | Testing objectives, scope, environments and quality gates |
| [Risk register](docs/testing/risk-register.md) | Risk assessment and testing priorities |
| [Test design techniques](docs/testing/test-design-techniques.md) | Equivalence partitioning, boundaries and decision tables |
| [Defect management](docs/testing/defect-management.md) | Defect classification, investigation and lifecycle |

### Requirements and test management

| Document | Description |
|---|---|
| [Test plan](docs/testing/test-plan.md) | Formal test execution approach |
| [Requirements inventory](docs/testing/data/requirements.csv) | Functional and non-functional requirements |
| [Test case catalog](docs/testing/data/test-cases.csv) | Detailed designed test scenarios |
| [Requirements traceability](docs/testing/requirements-traceability.md) | Requirements and execution evidence |
| [Automation mapping](docs/testing/data/automation-mapping.csv) | Reviewed automation references |

### Release documentation


- [Changelog](CHANGELOG.md)
- [Release notes](docs/releases/v0.3.0.md)
- [Release verification](docs/releases/verification.md)
- [Release checklist](docs/releases/release-checklist.md)

## Engineering roadmap

Planned development areas include:

- Playwright and TypeScript browser automation.
- Page Object Model implementation.
- Cross-browser testing.
- Accessibility testing.
- Visual regression testing.
- Consumer-driven API contract testing.
- Service virtualization.
- Authentication and authorization testing.
- Distributed test execution.

## Author

**Ragouguelaba AGODA-KOUSSEMA**

PhD in Science and Engineering  
Software Engineering | Test Automation | Cybersecurity

[GitHub Profile](https://github.com/ragouguelaba-ak)
