# TRUST-QA

### Automated Quality Engineering and Software Testing Platform

[![Continuous Integration](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/tests.yml/badge.svg)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/tests.yml)
[![Security Verification](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/security.yml/badge.svg)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/security.yml)
[![Software Bill of Materials](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/sbom.yml/badge.svg)](https://github.com/ragouguelaba-ak/TRUST-QA/actions/workflows/sbom.yml)

![Java](https://img.shields.io/badge/Java-21-orange)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-4-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![Maven](https://img.shields.io/badge/Build-Maven-red)

## Overview

TRUST-QA is a Java-based quality engineering platform
demonstrating automated software testing throughout the
software development lifecycle.

The project uses a Spring Boot course management application
as the system under test.

It combines functional testing, database verification,
performance engineering, mutation testing, dependency
security analysis and continuous integration.

## Engineering objectives

- Detect software regressions early.
- Verify application behavior through real HTTP requests.
- Validate database persistence and transaction integrity.
- Evaluate concurrent application behavior.
- Measure performance under different workloads.
- Assess automated test effectiveness.
- Automate software supply chain verification.
- Enforce measurable release quality requirements.

## Verified engineering results

The following measurements were recorded during Sprint 3
release candidate preparation.

| Metric | Result |
|---|---:|
| Automated application tests | 218 |
| Surefire tests | 114 |
| Failsafe integration tests | 104 |
| Test failures | 0 |
| Test errors | 0 |
| Skipped tests | 0 |
| Line coverage | 97.56% |
| Branch coverage | 88.46% |
| Targeted mutation kill rate | 100% |
| Performance workload scenarios | 5 |

These are recorded baseline measurements. GitHub Actions
provides the current workflow execution results.

## Architecture

```mermaid
flowchart TD

    A[GitHub Actions] --> B[Maven Build]

    B --> C[Unit Testing]
    B --> D[Integration Testing]
    B --> E[Performance Testing]
    B --> F[Security Verification]

    C --> G[JUnit 5 and Mockito]
    C --> H[MockMvc]

    D --> I[REST Assured]
    D --> J[Testcontainers]

    J --> K[PostgreSQL]
    I --> L[Spring Boot API]
    L --> K

    E --> M[Grafana k6]

    F --> N[OWASP Dependency-Check]
    F --> O[CycloneDX SBOM]

    G --> P[Quality Gates]
    H --> P
    I --> P
    K --> P
    M --> P
    N --> P
    O --> P

    P --> Q[Release Verification]
```

## Technology stack

| Category | Technology |
|---|---|
| Programming language | Java 21 |
| Application framework | Spring Boot 4 |
| Build automation | Maven |
| Unit testing | JUnit 5 |
| Mocking | Mockito |
| Controller testing | MockMvc |
| API automation | REST Assured |
| Relational database | PostgreSQL 17 |
| In-memory database | H2 |
| Database migrations | Flyway |
| Container testing | Testcontainers |
| Container orchestration | Docker Compose |
| Performance testing | Grafana k6 |
| Code coverage | JaCoCo |
| Mutation testing | PIT |
| Test reporting | Allure |
| Security analysis | OWASP Dependency-Check |
| Software inventory | CycloneDX |
| CI/CD | GitHub Actions |
| Automation scripting | Python and Bash |

## Testing strategy

### Unit testing

Unit tests verify isolated application behavior.

Coverage includes:

- Business rules
- Entity behavior
- Service logic
- Input validation
- Exception handling
- Repository interaction verification

### Controller testing

MockMvc verifies the HTTP interface and controller behavior.

Test scenarios include:

- Successful API operations
- Invalid request payloads
- Missing resources
- Duplicate resources
- HTTP response codes
- JSON response validation
- Exception mapping

### Database integration testing

PostgreSQL integration tests use isolated Testcontainers
environments.

Verification includes:

- Entity persistence
- Database constraints
- Unique course codes
- Repository queries
- Transaction rollback
- Optimistic locking
- Flyway migration execution

### End-to-end API testing

REST Assured sends HTTP requests to a running Spring Boot
application.

Tests evaluate interactions between application layers,
HTTP responses and persisted database state.

### Concurrency testing

Concurrent execution scenarios assess application behavior
when multiple requests interact with shared resources.

The test suite evaluates transaction consistency, duplicate
operations and optimistic locking behavior.

### Mutation testing

PIT evaluates the effectiveness of automated tests by
introducing controlled changes into selected application
classes.

The recorded Sprint 3 mutation analysis achieved a 100%
kill rate for the selected mutation scope.

### Performance testing

Grafana k6 evaluates application behavior under five
workload models.

| Scenario | Purpose |
|---|---|
| Smoke | Basic performance verification |
| Load | Expected workload behavior |
| Stress | Increased workload evaluation |
| Spike | Sudden traffic changes |
| Soak | Sustained execution stability |

## Performance benchmark

| Scenario | Requests | RPS | P95 ms | P99 ms | HTTP errors |
|---|---:|---:|---:|---:|---:|
| Smoke | 15 | 2.71 | 79.25 | 128.23 | 0.00% |
| Load | 3,339 | 27.58 | 50.70 | 69.75 | 0.00% |
| Stress | 11,595 | 64.07 | 44.61 | 70.53 | 0.00% |
| Spike | 7,728 | 151.91 | 100.25 | 183.37 | 0.00% |
| Soak | 12,603 | 13.99 | 41.53 | 63.43 | 0.00% |

These measurements were obtained in an isolated development
environment. Results may vary with hardware and workload
configuration.

[Detailed performance benchmarks](docs/performance/sprint-3-benchmarks.md)

## Project structure

```text
TRUST-QA/
├── .github/
│   ├── workflows/
│   ├── CODEOWNERS
│   └── pull_request_template.md
├── config/
│   ├── github/
│   ├── release/
│   └── security/
├── docs/
│   ├── performance/
│   └── releases/
├── infrastructure/
│   └── docker-transport/
├── scripts/
├── src/
│   ├── main/
│   │   ├── java/
│   │   └── resources/
│   └── test/
│       ├── java/
│       └── resources/
├── CHANGELOG.md
├── README.md
└── pom.xml
```

## Getting started

### Prerequisites

- Java 21
- Maven
- Git
- Docker
- Docker Compose
- Python 3
- PyYAML
- Bash
- Node.js and npm for Allure report generation

### Clone the repository

```bash
git clone https://github.com/ragouguelaba-ak/TRUST-QA.git

cd TRUST-QA
```

### Verify the environment

```bash
java -version

mvn -version

docker version

docker compose version

python3 --version
```

### Prepare the test dependency environment

The project maintains a patched Docker transport dependency
for its Testcontainers integration.

```bash
bash scripts/bootstrap-docker-transport.sh
```

The bootstrap process verifies the pinned upstream source,
applies the maintained patch and installs the resulting
artifact into the local Maven repository.

### Execute the automated test suite

```bash
mvn clean verify
```

### Generate the automated test summary

```bash
python3 scripts/test-summary.py
```

### Validate quality gates

```bash
python3 scripts/quality-gate.py
```

### Validate Allure completeness

```bash
python3 scripts/allure-quality-gate.py
```

## Performance testing

Run the performance scenarios individually.

```bash
./scripts/run-performance.sh smoke
```

```bash
./scripts/run-performance.sh load
```

```bash
./scripts/run-performance.sh stress
```

```bash
./scripts/run-performance.sh spike
```

```bash
./scripts/run-performance.sh soak
```

Generate the performance summary.

```bash
python3 scripts/performance-summary.py
```

## Mutation testing

```bash
mvn test-compile \
  org.pitest:pitest-maven:mutationCoverage
```

Generated mutation reports are available under:

```text
target/pit-reports/
```

## Security verification

The project uses separate runtime and full dependency scans.

```bash
./scripts/run-security-checks.sh
```

Display the security dashboard.

```bash
python3 scripts/security-dashboard.py
```

Security controls include:

- Dependency vulnerability analysis
- CVSS-based quality gates
- Suppression policy validation
- Dependency integrity verification
- Security regression monitoring
- Software Bill of Materials generation

The configured blocking CVSS threshold is 7.0.

Security scan results depend on vulnerability database
freshness and enabled analyzers. Passing a dependency scan
does not guarantee the absence of vulnerabilities.

## Quality gates

| Quality indicator | Release policy |
|---|---:|
| Minimum application tests | 218 |
| Minimum line coverage | 95% |
| Minimum branch coverage | 85% |
| Minimum mutation kill rate | 90% |
| Maximum test failures | 0 |
| Maximum test errors | 0 |
| Maximum runtime security blockers | 0 |
| Maximum full security blockers | 0 |
| Performance P95 latency | Below 500 ms |
| Performance P99 latency | Below 1,000 ms |

## Continuous integration

GitHub Actions automates the following workflows.

| Workflow | Responsibility |
|---|---|
| Continuous Integration | Build, tests and quality checks |
| Security Verification | Dependency vulnerability analysis |
| Software Bill of Materials | CycloneDX generation and validation |
| Concurrency Stability | Repeated concurrent testing |
| Release Automation | Release candidate verification |

The main branch is protected by required status checks.

## Test reports

| Report | Location |
|---|---|
| Surefire | `target/surefire-reports/` |
| Failsafe | `target/failsafe-reports/` |
| JaCoCo | `target/site/jacoco/` |
| Allure results | `target/allure-results/` |
| PIT mutation testing | `target/pit-reports/` |
| Performance | `target/performance/` |
| Security analysis | `target/security/` |

## Release management

Check the current project version.

```bash
python3 scripts/project-version.py info
```

Validate release preparation.

```bash
./scripts/prepare-release-candidate.sh dry-run
```

Validate a packaged release candidate.

```bash
python3 scripts/validate-release-candidate.py
```

Run the release rehearsal.

```bash
./scripts/release-check.sh dry-run
```

Display the release readiness dashboard.

```bash
python3 scripts/release-dashboard.py
```

## Documentation

- [Changelog](CHANGELOG.md)
- [Release notes](docs/releases/v0.3.0.md)
- [Release checklist](docs/releases/release-checklist.md)
- [Performance benchmarks](docs/performance/sprint-3-benchmarks.md)
- [Release policy](config/release/release-policy.json)

## Engineering roadmap

- Browser automation with Playwright
- Page Object Model implementation
- API contract testing
- Service virtualization
- Observability testing
- Resilience testing
- Distributed testing
- Kubernetes integration

## Author

**Ragouguelaba Agoda Koussema**

PhD in Science and Engineering

Software Engineering | Quality Engineering | Cybersecurity

GitHub: [ragouguelaba-ak](https://github.com/ragouguelaba-ak)