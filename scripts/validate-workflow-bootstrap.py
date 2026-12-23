#!/usr/bin/env python3

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required.")
    print("Install it with: python3 -m pip install PyYAML")
    sys.exit(1)


ROOT = Path(__file__).resolve().parents[1]

WORKFLOWS = ROOT / ".github" / "workflows"

EXPECTED = (
    "tests.yml",
    "security.yml",
    "sbom.yml",
    "concurrency.yml",
    "release.yml",
)

BOOTSTRAP = "bash scripts/bootstrap-docker-transport.sh"

MAVEN_COMMANDS = (
    "mvn ",
    "./mvnw ",
    "scripts/run-security-checks.sh",
    "scripts/release-check.sh",
    "scripts/run-quality-checks.sh",
    "scripts/run-concurrency",
    "scripts/run-postgres",
)


def contains_build_command(command):

    for line in command.splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("bash -n "):
            continue

        if line in (
            "mvn -version",
            "mvn --version",
            "mvn -v",
        ):
            continue

        if any(token in line for token in MAVEN_COMMANDS):
            return True

    return False


def validate_workflow(filename):

    path = WORKFLOWS / filename

    errors = []

    if not path.is_file():
        return ["Workflow file missing"]

    try:
        data = yaml.safe_load(
            path.read_text(encoding="utf-8")
        )
    except (OSError, yaml.YAMLError) as error:
        return [f"Cannot parse workflow: {error}"]

    if not isinstance(data, dict):
        return ["Invalid workflow structure"]

    jobs = data.get("jobs", {})

    if not isinstance(jobs, dict) or not jobs:
        return ["No workflow jobs found"]

    checked_jobs = 0

    for job_name, job in jobs.items():

        if not isinstance(job, dict):
            errors.append(f"{job_name}: Invalid job")
            continue

        steps = job.get("steps", [])

        if not isinstance(steps, list):
            errors.append(f"{job_name}: Invalid steps")
            continue

        java_steps = []
        python_steps = []
        bootstrap_steps = []
        build_steps = []

        for index, step in enumerate(steps):

            if not isinstance(step, dict):
                continue

            uses = str(step.get("uses", ""))
            command = str(step.get("run", ""))

            if uses.startswith("actions/setup-java@"):
                java_steps.append(index)

            if uses.startswith("actions/setup-python@"):
                python_steps.append(index)

            if command.strip() == BOOTSTRAP:

                bootstrap_steps.append(index)

                if step.get("continue-on-error", False) is not False:
                    errors.append(
                        f"{job_name}: Bootstrap allows failure"
                    )

                if "if" in step:
                    errors.append(
                        f"{job_name}: Bootstrap is conditional"
                    )

            elif contains_build_command(command):
                build_steps.append(index)

        if not java_steps and not build_steps:
            continue

        checked_jobs += 1

        if not java_steps:
            errors.append(
                f"{job_name}: Missing Java setup"
            )

        if not python_steps:
            errors.append(
                f"{job_name}: Missing Python setup"
            )

        if len(bootstrap_steps) != 1:
            errors.append(
                f"{job_name}: Expected exactly one bootstrap "
                f"step, found {len(bootstrap_steps)}"
            )
            continue

        bootstrap = bootstrap_steps[0]

        if java_steps and bootstrap <= min(java_steps):
            errors.append(
                f"{job_name}: Bootstrap precedes Java setup"
            )

        if python_steps and bootstrap <= min(python_steps):
            errors.append(
                f"{job_name}: Bootstrap precedes Python setup"
            )

        if build_steps and bootstrap >= min(build_steps):
            errors.append(
                f"{job_name}: Build executes before bootstrap"
            )

    if checked_jobs == 0:
        errors.append("No Maven or Java job was detected")

    return errors


def main():

    print("=" * 75)
    print("TRUST-QA WORKFLOW BOOTSTRAP VALIDATION")
    print("=" * 75)

    failed = 0

    for filename in EXPECTED:

        errors = validate_workflow(filename)

        status = "FAIL" if errors else "PASS"

        print(f"{filename:<35} {status}")

        if errors:
            failed += 1

            for error in errors:
                print(f"    - {error}")

    print("-" * 75)
    print(f"Workflows checked : {len(EXPECTED)}")
    print(f"Passed            : {len(EXPECTED) - failed}")
    print(f"Failed            : {failed}")
    print("=" * 75)

    if failed:
        print("WORKFLOW BOOTSTRAP VALIDATION FAILED")
        return 1

    print("WORKFLOW BOOTSTRAP VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())