
#!/usr/bin/env python3

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "target" / "performance"


def load_results():

    results = []

    files = sorted(
        REPORTS.glob("*/result.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    for file in files:

        try:
            data = json.loads(
                file.read_text(encoding="utf-8")
            )

            data["directory"] = file.parent.name
            results.append(data)

        except (OSError, ValueError) as error:
            print(f"Cannot read {file}: {error}")

    return results


def evaluate(result):

    problems = []

    latency = result.get("latency_ms") or {}
    completed = result.get("completed", 0)

    if completed <= 0:
        problems.append("No completed workflows")

    if result.get("failed", 1) >= 0.01:
        problems.append("HTTP failure threshold exceeded")

    if result.get("checks", 0) != 1:
        problems.append("Functional checks failed")

    if latency.get("p(95)", float("inf")) >= 500:
        problems.append("P95 threshold exceeded")

    if latency.get("p(99)", float("inf")) >= 1000:
        problems.append("P99 threshold exceeded")

    if result.get("requests", 0) != completed * 3:
        problems.append("Incorrect HTTP request count")

    if result.get("mode") == "smoke" and completed != 5:
        problems.append("Expected five smoke workflows")

    database_file = (
        REPORTS / result["directory"] / "database.txt"
    )

    try:

        total, published = map(
            int,
            database_file.read_text().strip().split("|")
        )

        if total != completed or published != completed:
            problems.append("Database consistency failed")

    except (OSError, ValueError):
        problems.append("Missing or invalid database report")

    return problems


def main():

    results = load_results()

    if not results:
        print("No performance reports found.")
        print("Run ./scripts/run-performance.sh smoke")
        return 1

    print("=" * 110)
    print("TRUST-QA PERFORMANCE TEST SUMMARY")
    print("=" * 110)

    print(
        f"{'Scenario':<12}"
        f"{'Requests':>12}"
        f"{'RPS':>12}"
        f"{'Average':>12}"
        f"{'P95':>12}"
        f"{'P99':>12}"
        f"{'Errors':>12}"
        f"{'Status':>12}"
    )

    print("-" * 110)

    passed = 0
    failed = 0

    for result in results:

        latency = result.get("latency_ms") or {}

        problems = evaluate(result)

        status = "FAIL" if problems else "PASS"

        if problems:
            failed += 1
        else:
            passed += 1

        print(
            f"{result.get('mode', '?'):<12}"
            f"{result.get('requests', 0):>12}"
            f"{result.get('rps', 0):>12.2f}"
            f"{latency.get('avg', 0):>12.2f}"
            f"{latency.get('p(95)', 0):>12.2f}"
            f"{latency.get('p(99)', 0):>12.2f}"
            f"{result.get('failed', 1) * 100:>11.2f}%"
            f"{status:>12}"
        )

        if problems:
            print(f"  {result['directory']}")

            for problem in problems:
                print(f"    - {problem}")

    print("=" * 110)
    print(f"Total executions : {len(results)}")
    print(f"Passed           : {passed}")
    print(f"Failed           : {failed}")
    print(f"Pass rate        : {passed / len(results) * 100:.2f}%")
    print("Latency unit     : milliseconds")
    print("=" * 110)

    return 0


if __name__ == "__main__":
    sys.exit(main())