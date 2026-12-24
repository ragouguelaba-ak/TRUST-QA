# TRUST-QA Requirements Traceability Matrix

## 1. Purpose

Requirements traceability connects documented product
behavior to test design and automated execution evidence.

## 2. Traceability model

```mermaid
flowchart LR
    A[Product Risk] --> B[Requirement]
    B --> C[Test Case]
    C --> D[Reviewed Automation Mapping]
    D --> E[Execution Evidence]
    E --> F[Quality Report]
```

## 3. Identifier conventions

| Prefix | Meaning |
|---|---|
| API | REST API requirement |
| VAL | Request validation requirement |
| BUS | Business rule |
| ERR | Error handling requirement |
| NFR | Non-functional requirement |
| TC | Designed test case |
| RSK | Product risk |

## 4. Source documents

- [Requirements inventory](data/requirements.csv)
- [Test case catalog](data/test-cases.csv)
- [Automation mapping](data/automation-mapping.csv)
- [Test plan](test-plan.md)
- [Risk register](risk-register.md)

## 5. Design baseline

| Category | Requirements |
|---|---:|
| Functional | 7 |
| Validation | 7 |
| Business rules | 6 |
| Error handling | 6 |
| Non-functional | 4 |
| Total | 30 |

The initial catalog contains 50 designed test cases.

## 6. Measurement definitions

### Requirements design coverage

Number of requirements with at least one designed test
case divided by the total number of requirements.

### Reviewed Java mapping evidence

Number of designed cases with reviewed Java mappings
and matching execution records divided by the total
number of designed cases.

### Execution pass rate

Number of passing execution records divided by the
number of collected execution records.

These measurements answer different quality questions.

## 7. Mapping workflow

1. Execute the application regression suite.
2. Generate the execution inventory.
3. Review the corresponding automated test implementation.
4. Confirm that its assertions satisfy the designed case.
5. Record the exact execution reference.
6. Mark the mapping as VERIFIED.
7. Regenerate the traceability matrix.

Method names alone are insufficient evidence of
requirement verification.

## 8. Mapping statuses

| Status | Meaning |
|---|---|
| UNMAPPED | Reviewed mapping is unavailable |
| NO_EXECUTION_EVIDENCE | Reviewed Java reference was not found |
| PASSED | Matching Java execution records passed |
| FAILED | Matching execution contains a failure |
| ERROR | Matching execution contains an error |
| SKIPPED | Matching execution was skipped |
| EXTERNAL_EVIDENCE_REQUIRED | Separate evidence must be reviewed |

## 9. Generate reports

```bash
mvn -B -ntp clean verify

python3 scripts/generate-traceability.py
```

## 10. Validate traceability

```bash
python3 scripts/validate-traceability.py
```

Complete mapping enforcement can be enabled after
the initial mapping review is completed.

```bash
python3 scripts/validate-traceability.py --strict-mapping
```

## 11. Generated reports

| File | Purpose |
|---|---|
| executed-tests.csv | Java execution inventory |
| requirements-traceability.csv | Traceability matrix |
| requirements-traceability.md | Human-readable matrix |
| traceability-summary.json | Machine-readable metrics |
| unmapped-test-cases.csv | Mapping review backlog |

Reports are generated under `target/traceability/`.

## 12. Limitations

The initial implementation supports one primary automation
reference per designed test case.

External performance and release verification evidence
requires separate review.

A reviewed mapping establishes a documented relationship.
Test execution remains subject to the quality and
completeness of the assertions.
