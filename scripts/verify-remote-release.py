#!/usr/bin/env python3

import json
import subprocess
import sys


REQUIRED_WORKFLOWS = {
    "TRUST-QA Continuous Integration",
    "TRUST-QA Security Verification",
    "TRUST-QA Software Bill of Materials",
    "TRUST-QA Release Automation",
}


def execute(command):

    return subprocess.check_output(
        command,
        text=True,
    ).strip()


def current_commit():

    return execute(
        ["git", "rev-parse", "HEAD"]
    )


def workflow_runs(commit):

    output = execute([
        "gh",
        "run",
        "list",
        "--commit",
        commit,
        "--event",
        "push",
        "--limit",
        "100",
        "--json",
        "databaseId,workflowName,status,conclusion,createdAt,headSha",
    ])

    return json.loads(output)


def workflow_jobs(run_id):

    output = execute([
        "gh",
        "run",
        "view",
        str(run_id),
        "--json",
        "jobs",
    ])

    return json.loads(output)["jobs"]


def main():

    commit = current_commit()

    runs = workflow_runs(commit)

    print("=" * 90)
    print("TRUST-QA REMOTE RELEASE VERIFICATION")
    print("=" * 90)

    print(f"Commit: {commit}")

    print("-" * 90)

    selected = {}

    for run in sorted(
        runs,
        key=lambda item: item["createdAt"],
        reverse=True,
    ):

        name = run["workflowName"]

        if name not in REQUIRED_WORKFLOWS:
            continue

        if run["headSha"] != commit:
            continue

        selected.setdefault(name, run)

    failed = 0
    passed = 0
    pending = 0

    for name in sorted(REQUIRED_WORKFLOWS):

        run = selected.get(name)

        if run is None:

            print(f"{name:<50} MISSING")
            failed += 1
            continue

        run_id = run["databaseId"]

        if run["status"] != "completed":

            print(f"{name:<50} PENDING")
            pending += 1
            continue

        if run["conclusion"] != "success":

            print(f"{name:<50} FAIL")
            print(f"  Run ID: {run_id}")

            failed += 1
            continue

        if name == "TRUST-QA Release Automation":

            jobs = workflow_jobs(run_id)

            results = {
                job["name"]: job["conclusion"]
                for job in jobs
            }

            if results.get(
                "Build and Verify Release Candidate"
            ) != "success":

                print(f"{name:<50} FAIL")
                print("  Candidate verification unsuccessful")

                failed += 1
                continue

            if results.get(
                "Sign, Attest and Publish Release"
            ) != "skipped":

                print(f"{name:<50} FAIL")
                print("  Unexpected publication job status")

                failed += 1
                continue

        print(f"{name:<50} PASS")
        print(f"  Run ID: {run_id}")

        passed += 1

    print("-" * 90)

    print(f"Required workflows : {len(REQUIRED_WORKFLOWS)}")
    print(f"Passed             : {passed}")
    print(f"Pending            : {pending}")
    print(f"Failed             : {failed}")

    print("=" * 90)

    if failed:
        print("REMOTE RELEASE VERIFICATION FAILED")
        return 1

    if pending:
        print("REMOTE RELEASE VERIFICATION PENDING")
        return 2

    print("REMOTE RELEASE VERIFICATION PASSED")
    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        subprocess.CalledProcessError,
        OSError,
        ValueError,
        KeyError,
    ) as error:

        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)