# Sprint 3 Performance Benchmarks

## Overview

The TRUST-QA performance suite uses Grafana k6 against an
isolated Spring Boot and PostgreSQL environment.

## Recorded benchmark results

| Scenario | Requests | RPS | Average ms | P95 ms | P99 ms | HTTP errors |
|---|---:|---:|---:|---:|---:|---:|
| Smoke | 15 | 2.71 | 34.84 | 79.25 | 128.23 | 0.00% |
| Load | 3,339 | 27.58 | 26.71 | 50.70 | 69.75 | 0.00% |
| Stress | 11,595 | 64.07 | 24.92 | 44.61 | 70.53 | 0.00% |
| Spike | 7,728 | 151.91 | 34.81 | 100.25 | 183.37 | 0.00% |
| Soak | 12,603 | 13.99 | 23.05 | 41.53 | 63.43 | 0.00% |

## Performance acceptance criteria

- HTTP failure rate below 1%.
- Functional check success rate of 100%.
- P95 latency below 500 milliseconds.
- P99 latency below 1,000 milliseconds.
- Database consistency verification.
- Completed workflow verification.

## Reproduction

Run each scenario from the repository root.

    ./scripts/run-performance.sh smoke
    ./scripts/run-performance.sh load
    ./scripts/run-performance.sh stress
    ./scripts/run-performance.sh spike
    ./scripts/run-performance.sh soak

Generate the consolidated summary.

    python3 scripts/performance-summary.py

## Interpretation

These measurements are historical results from the
development environment.

Performance depends on hardware, resource availability,
database configuration and workload characteristics.

The measurements do not establish production capacity.