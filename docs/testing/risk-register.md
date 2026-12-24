# TRUST-QA Quality Risk Register

## 1. Purpose

This register identifies potential product failures,
estimates their impact and prioritizes testing activities.

The assessments are project-specific planning estimates.

## 2. Risk assessment methodology

Risk score = Likelihood × Impact

### Likelihood

| Value | Classification |
|---:|---|
| 1 | Rare |
| 2 | Unlikely |
| 3 | Possible |
| 4 | Likely |
| 5 | Frequent |

### Impact

| Value | Classification |
|---:|---|
| 1 | Negligible |
| 2 | Minor |
| 3 | Moderate |
| 4 | Major |
| 5 | Severe |

### Risk classification

| Score | Classification |
|---:|---|
| 20–25 | Critical |
| 12–19 | High |
| 6–11 | Medium |
| 1–5 | Low |

## 3. Risk matrix

| Likelihood / Impact | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| 5 | 5 | 10 | 15 | 20 | 25 |
| 4 | 4 | 8 | 12 | 16 | 20 |
| 3 | 3 | 6 | 9 | 12 | 15 |
| 2 | 2 | 4 | 6 | 8 | 10 |
| 1 | 1 | 2 | 3 | 4 | 5 |

## 4. Product risk inventory

| Risk ID | Potential failure | L | I | Score | Level | Verification approach |
|---|---|---:|---:|---:|---|---|
| RSK-001 | Duplicate course persistence | 4 | 4 | 16 | High | Database constraint tests |
| RSK-002 | Lost concurrent updates | 4 | 5 | 20 | Critical | Optimistic locking tests |
| RSK-003 | Invalid request accepted | 4 | 3 | 12 | High | Validation tests |
| RSK-004 | Incorrect HTTP status | 3 | 3 | 9 | Medium | Controller tests |
| RSK-005 | Partial transaction committed | 3 | 5 | 15 | High | Rollback tests |
| RSK-006 | Database migration failure | 3 | 5 | 15 | High | Flyway integration tests |
| RSK-007 | Incorrect business status transition | 3 | 4 | 12 | High | State transition tests |
| RSK-008 | Application degradation under load | 4 | 4 | 16 | High | Load and stress tests |
| RSK-009 | Resource exhaustion during sustained execution | 3 | 4 | 12 | High | Soak testing |
| RSK-010 | Dependency security exposure | 4 | 5 | 20 | Critical | Dependency analysis |
| RSK-011 | Modified release artifact accepted | 3 | 5 | 15 | High | Signature and checksum verification |
| RSK-012 | Incorrect release source | 3 | 5 | 15 | High | Provenance verification |
| RSK-013 | Missing test execution | 3 | 4 | 12 | High | Test inventory validation |
| RSK-014 | Incomplete test reporting | 2 | 3 | 6 | Medium | Report completeness checks |
| RSK-015 | Documentation reference broken | 2 | 2 | 4 | Low | Documentation validation |

## 5. Risk distribution

| Classification | Risks |
|---|---:|
| Critical | 2 |
| High | 10 |
| Medium | 2 |
| Low | 1 |
| Total | 15 |

## 6. Risk treatment

### Critical risks

Critical risks receive the highest testing priority.

Recommended treatment:

- Define explicit acceptance criteria.
- Implement repeatable regression tests.
- Investigate unexpected outcomes immediately.
- Review residual exposure before publication.

### High risks

Recommended treatment:

- Prioritize automated verification.
- Exercise positive and negative scenarios.
- Include relevant integration coverage.
- Review significant changes before release.

### Medium risks

Recommended treatment:

- Include planned regression coverage.
- Monitor failure trends.
- Review when affected components change.

### Low risks

Recommended treatment:

- Include lightweight validation.
- Address during routine maintenance.

## 7. Risk review triggers

Review this register when:

- A production defect is identified.
- A new API operation is introduced.
- Database constraints change.
- Dependencies are upgraded.
- Infrastructure changes.
- Performance expectations change.
- New release controls are introduced.

## 8. Residual risk

Initial risk scores describe the estimated exposure
before considering the effectiveness of controls.

Residual risk requires separate assessment using
test outcomes, known limitations and accepted defects.

The presence of a verification approach does not
establish that every related failure has been prevented.

## 9. Related documentation

- [Test strategy](test-strategy.md)
- [Test design techniques](test-design-techniques.md)
- [Defect management](defect-management.md)
