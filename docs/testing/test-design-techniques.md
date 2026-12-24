# TRUST-QA Test Design Techniques

## 1. Purpose

This document illustrates how systematic test design
techniques can be applied to the course management API.

The examples are proposed test designs. Their expected
results must be checked against the implemented requirements
before they are classified as executed regression cases.

## 2. Equivalence partitioning

Equivalence partitioning divides input conditions into
groups expected to produce similar behavior.

### Example A — Course code

| Partition | Input example | Expected classification |
|---|---|---|
| EP-001 | DRV-001 | Valid candidate |
| EP-002 | Empty string | Invalid candidate |
| EP-003 | Whitespace only | Invalid candidate |
| EP-004 | Null | Invalid candidate |
| EP-005 | Existing course code | Business conflict candidate |
| EP-006 | Value exceeding configured length | Invalid candidate |

### Example B — Course duration

| Partition | Input example | Expected classification |
|---|---|---|
| EP-007 | Valid positive integer | Valid candidate |
| EP-008 | Zero | Boundary candidate |
| EP-009 | Negative integer | Invalid candidate |
| EP-010 | Decimal number | Invalid candidate |
| EP-011 | Text value | Invalid candidate |
| EP-012 | Null | Required-field candidate |

The exact treatment of each partition depends on
the request validation contract.

## 3. Boundary value analysis

Boundary value analysis targets values around the limits
of ordered input domains.

Let MIN represent the configured minimum duration.

Let MAX represent the configured maximum duration.

| Test ID | Value | Expected classification |
|---|---|---|
| BVA-001 | MIN - 1 | Outside lower boundary |
| BVA-002 | MIN | Lower boundary |
| BVA-003 | MIN + 1 | Inside lower boundary |
| BVA-004 | MAX - 1 | Inside upper boundary |
| BVA-005 | MAX | Upper boundary |
| BVA-006 | MAX + 1 | Outside upper boundary |

The table assumes inclusive limits and an integer domain
with sufficient distance between boundaries.

### Example execution design

1. Retrieve the current duration constraints.
2. Identify inclusive and exclusive boundaries.
3. Construct boundary inputs.
4. Submit requests through the API.
5. Verify status codes and error responses.
6. Verify database state after rejected requests.

## 4. Decision table testing

Decision tables support the evaluation of combinations
of conditions and expected actions.

### Course creation decision table

| Conditions and actions | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
|---|---|---|---|---|
| Request fields valid | Yes | No | Yes | Yes |
| Course code available | Yes | - | No | Yes |
| Persistence succeeds | Yes | - | - | No |
| Accept creation | Yes | No | No | No |
| Return validation error | No | Yes | No | No |
| Return duplicate conflict | No | No | Yes | No |
| Handle persistence failure | No | No | No | Yes |

A dash indicates a condition that is irrelevant to
the selected rule.

### Test coverage objective

Exercise every feasible decision rule and verify
both the HTTP response and resulting database state.

The fourth rule represents a proposed failure-injection
scenario. Its expected error mapping requires confirmation.

## 5. State transition testing

State transition testing evaluates behavior that depends
on the current state and requested operation.

The following conceptual model uses a draft course
and a published course.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Published : Publish
    Published --> Published : Repeated publish request
```

The repeated publication transition illustrates a test
condition. Its acceptance, rejection or idempotent behavior
must be established from the actual business contract.

### Proposed transition scenarios

| Test ID | Initial condition | Operation | Verification objective |
|---|---|---|---|
| ST-001 | New course | Create | Verify initial status |
| ST-002 | Draft course | Publish | Verify resulting status |
| ST-003 | Published course | Publish again | Verify repeated operation behavior |
| ST-004 | Unknown identifier | Publish | Verify missing resource behavior |
| ST-005 | Concurrent modification | Update | Verify conflict handling |

The authoritative application state definitions are
maintained in the course status enumeration.

## 6. Positive testing

Positive testing evaluates valid user operations.

Examples include:

- Create a course with valid information.
- Retrieve an existing course.
- Persist a valid course.
- Execute a permitted status transition.
- Retrieve stored application data.

## 7. Negative testing

Negative testing evaluates invalid or unexpected conditions.

| Test ID | Condition | Verification objective |
|---|---|---|
| NEG-001 | Missing title | Input rejection |
| NEG-002 | Duplicate course code | Conflict handling |
| NEG-003 | Unknown identifier | Missing resource handling |
| NEG-004 | Malformed request body | Request parsing behavior |
| NEG-005 | Invalid duration | Validation behavior |
| NEG-006 | Unsupported status operation | Business rule enforcement |
| NEG-007 | Outdated entity version | Concurrent modification detection |

For rejected write operations, database state should
also be examined where appropriate.

## 8. Error guessing

Experience-based test design can supplement systematic
test techniques.

Potential investigation areas include:

- Leading and trailing whitespace.
- Empty request bodies.
- Very long text values.
- Duplicate submissions.
- Unexpected data types.
- Unicode input.
- Repeated operations.
- Concurrent submissions.
- Timestamp consistency.
- Database constraint failures.

## 9. Exploratory testing

### Charter EXP-001

Explore course creation and retrieval using unusual
but permitted input combinations.

Investigate response consistency and stored values.

### Charter EXP-002

Explore repeated submissions and competing requests.

Investigate duplicate persistence, conflict responses
and final database state.

### Charter EXP-003

Explore validation behavior across application layers.

Compare HTTP validation, service behavior and database
constraints.

## 10. Structural testing

Structural coverage is evaluated through:

- JaCoCo line coverage.
- JaCoCo branch coverage.
- PIT mutation testing.

Coverage measurements identify execution gaps.

Mutation testing evaluates whether selected tests
detect artificial behavioral changes.

## 11. Technique selection

| Quality concern | Recommended technique |
|---|---|
| Input categories | Equivalence partitioning |
| Numeric constraints | Boundary value analysis |
| Conditional business logic | Decision table testing |
| Course lifecycle | State transition testing |
| Unexpected behavior | Error guessing |
| Unspecified interactions | Exploratory testing |
| Conditional execution paths | Branch coverage |
| Assertion effectiveness | Mutation testing |

## 12. Implementation references

- [CourseRequest.java](../../src/main/java/qa/course/dto/CourseRequest.java)
- [StrictMinutes.java](../../src/main/java/qa/course/dto/StrictMinutes.java)
- [CourseStatus.java](../../src/main/java/qa/course/enums/CourseStatus.java)
- [CourseService.java](../../src/main/java/qa/course/service/CourseService.java)
- [CourseValidationTest.java](../../src/test/java/qa/course/controller/CourseValidationTest.java)
- [CourseServiceTest.java](../../src/test/java/qa/course/service/CourseServiceTest.java)
