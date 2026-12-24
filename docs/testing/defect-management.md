# TRUST-QA Defect Management

## 1. Purpose

The defect management process provides a consistent
method for reporting, prioritizing, investigating,
correcting and verifying software defects.

## 2. Defect lifecycle

```mermaid
flowchart TD
    A[New] --> B[Triaged]
    B --> C[Assigned]
    C --> D[In Progress]
    D --> E[Resolved]
    E --> F[Verification]

    F -->|Passed| G[Closed]
    F -->|Failed| H[Reopened]
    H --> C

    B --> I[Deferred]
    B --> J[Duplicate]
    B --> K[Rejected]
    I --> B
```

## 3. Defect severity

Severity describes the impact of a defect.

| Level | Classification | Description |
|---|---|---|
| S1 | Critical | Severe integrity failure, data loss or critical service interruption |
| S2 | Major | Important business operation fails |
| S3 | Moderate | Incorrect behavior with limited impact |
| S4 | Minor | Cosmetic or documentation issue |

## 4. Defect priority

Priority describes the urgency of correction.

| Level | Classification | Expected treatment |
|---|---|---|
| P0 | Immediate | Investigate immediately |
| P1 | High | Address before applicable release |
| P2 | Normal | Schedule within planned development |
| P3 | Low | Address during maintenance |

Severity and priority are assessed independently.

## 5. Defect reporting template

### Identification

- Defect ID
- Title
- Reporter
- Date identified
- Application version
- Source commit
- Environment

### Classification

- Severity
- Priority
- Component
- Defect type
- Related requirement
- Related test case

### Reproduction

- Preconditions
- Test data
- Reproduction steps
- Expected result
- Actual result
- Reproduction frequency

### Supporting evidence

- Sanitized application logs
- HTTP responses
- Test reports
- Database observations
- Screenshots where appropriate
- Workflow execution references

### Resolution

- Root cause
- Corrective action
- Regression test
- Verification result
- Closing date

## 6. Illustrative defect report

The following example is hypothetical and does not
represent a confirmed TRUST-QA production incident.

| Field | Example |
|---|---|
| Defect ID | EXAMPLE-001 |
| Title | Duplicate course accepted during concurrent creation |
| Severity | S1 |
| Priority | P1 |
| Component | Course persistence |
| Environment | PostgreSQL integration environment |

### Preconditions

No course exists with the selected test code.

### Reproduction steps

1. Prepare two valid requests with the same course code.
2. Submit both requests concurrently.
3. Capture both HTTP responses.
4. Query the resulting database records.

### Expected result

At most one course with the specified code is persisted.

The competing operation receives the documented
conflict response.

### Hypothetical actual result

Two records are persisted with the same course code.

### Proposed regression verification

- Repeat concurrent creation.
- Verify the successful creation count.
- Verify the conflict response.
- Confirm database uniqueness.
- Confirm consistency after transaction completion.

## 7. Defect triage

Triage evaluates:

- Reproducibility.
- Business impact.
- Data integrity impact.
- Security implications.
- Frequency.
- Available workarounds.
- Release impact.
- Regression risk.

## 8. Root cause analysis

The investigation process considers:

- Requirements ambiguity.
- Implementation errors.
- Missing validation.
- Database configuration.
- Transaction boundaries.
- Test data assumptions.
- Environment differences.
- Dependency behavior.
- Inadequate automated assertions.

## 9. Confirmation testing

Confirmation testing verifies the correction of a
specific reported defect.

The original reproduction steps should be repeated
against the corrected application version.

## 10. Regression testing

Regression testing evaluates whether the correction
introduced unintended changes in related functionality.

Regression scope depends on the affected components
and associated product risks.

## 11. Closure criteria

A defect can be closed when:

- The resolution is documented.
- Applicable confirmation testing succeeds.
- Required regression testing succeeds.
- Supporting evidence is available.
- Residual limitations are documented.

## 12. Intermittent test failures

Intermittent failures require investigation of:

- Shared test data.
- Test execution order.
- Timing assumptions.
- Asynchronous behavior.
- Concurrent access.
- Container initialization.
- Environment resource contention.

Retries should not conceal unresolved defects.

## 13. Defect metrics

| Metric | Purpose |
|---|---|
| Open defects | Outstanding quality issues |
| Defects by severity | Distribution of business impact |
| Reopened defects | Correction effectiveness |
| Defect resolution time | Investigation and correction duration |
| Escaped defects | Defects discovered after release |
| Intermittent failures | Test stability |

Metrics require a maintained defect history.
This document does not claim historical defect statistics.

## 14. Related documentation

- [Test strategy](test-strategy.md)
- [Risk register](risk-register.md)
- [Test design techniques](test-design-techniques.md)
