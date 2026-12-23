# Changelog

All significant changes to TRUST-QA are documented here.

## [Unreleased]

### Added

- Automated repository auditing.
- Centralized Maven project version management.
- Release candidate validation.
- Repository governance configuration.

## [0.3.0] - Release prepared

### Added

#### Database integration

- PostgreSQL 17 development infrastructure.
- Docker Compose database configuration.
- Flyway database migrations.
- Testcontainers integration.
- PostgreSQL repository integration testing.
- Database persistence and transaction verification.

#### API quality engineering

- End-to-end REST Assured integration tests.
- Concurrent API request verification.
- Optimistic locking tests.
- Transaction rollback verification.
- Database consistency assertions.

#### Performance engineering

- Grafana k6 performance testing.
- Isolated performance database infrastructure.
- Smoke, load, stress, spike and soak scenarios.
- Automated performance reports.
- Response latency quality gates.
- Functional workflow verification.

#### Continuous testing

- PIT mutation testing.
- Automated test inventory comparison.
- Allure completeness validation.
- Release readiness dashboard.
- Automated workflow configuration validation.

#### Security engineering

- OWASP Dependency-Check integration.
- Runtime and full dependency security analysis.
- Security regression monitoring.
- Suppression policy validation.
- Reproducible Docker transport patch bootstrap.

#### Software supply chain

- CycloneDX Software Bill of Materials generation.
- SBOM validation.
- Release artifact checksum verification.
- Release metadata validation.
- Sigstore signing workflow configuration.
- GitHub artifact provenance workflow configuration.

#### Repository governance

- Main branch protection.
- Required continuous integration checks.
- Pull request template.
- CODEOWNERS configuration.
- Branch ancestry verification.

### Changed

- Migrated application to Spring Boot 4.
- Migrated JSON processing to Jackson 3.
- Migrated database testing to Testcontainers 2.
- Updated Allure integration to Allure Jupiter 3.2.0.
- Updated OWASP Dependency-Check to 13.1.0.
- Extended CI triggers to remediation branches.

### Fixed

- Dependency security findings in the Docker transport.
- Allure reporting completeness failures.
- Missing GitHub Actions branch triggers.
- Divergent Sprint 3 repository history.

### Verification

- 218 passing application tests.
- 97.56% line coverage.
- 88.46% branch coverage.
- 100% targeted mutation kill rate.
- Zero reported blocking findings in the verified security scans.
- 14 successful local release readiness checks.

## [0.2.0] - Sprint 2

### Added

- Spring Boot application infrastructure.
- Course management REST API.
- JUnit 5 automated tests.
- Mockito service testing.
- MockMvc controller testing.
- H2 database integration.
- REST Assured integration testing.
- JaCoCo code coverage.
- Allure test reporting.
- GitHub Actions continuous integration.

## [0.1.0] - Sprint 1

### Added

- Initial Java testing project.
- Maven project configuration.
- Quiz domain implementation.
- Local HTTP quiz server.
- Unit and API tests.