#!/usr/bin/env python3

import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]

WORKFLOW = (
    ROOT
    / ".github"
    / "workflows"
    / "signing-rehearsal.yml"
)

SCRIPT = ROOT / "scripts" / "signing-rehearsal.sh"


def main():

    checks = []

    def check(name, condition):
        checks.append((name, bool(condition)))

    print("=" * 75)
    print("TRUST-QA SIGNING WORKFLOW VALIDATION")
    print("=" * 75)

    if not WORKFLOW.is_file():
        print("[FAIL] Signing workflow missing")
        return 1

    if not SCRIPT.is_file():
        print("[FAIL] Signing script missing")
        return 1

    config = yaml.load(
        WORKFLOW.read_text(encoding="utf-8"),
        Loader=yaml.BaseLoader,
    )

    triggers = config.get("on", {})

    check(
        "Manual execution only",
        set(triggers) == {"workflow_dispatch"},
    )

    check(
        "Read-only workflow permissions",
        config.get("permissions") == {
            "contents": "read",
        },
    )

    jobs = config.get("jobs", {})

    check(
        "Single rehearsal job",
        set(jobs) == {"signing-rehearsal"},
    )

    job = jobs.get("signing-rehearsal", {})

    check(
        "Restricted job permissions",
        job.get("permissions") == {
            "contents": "read",
            "id-token": "write",
        },
    )

    condition = " ".join(
        job.get("if", "").split()
    )

    expected = (
        "github.ref == 'refs/heads/main' && "
        "github.repository == 'ragouguelaba-ak/TRUST-QA' && "
        "vars.RELEASE_PUBLISH_ENABLED == 'false'"
    )

    check(
        "Exact execution conditions",
        condition == expected,
    )

    steps = job.get("steps", [])

    actions = [
        step.get("uses", "")
        for step in steps
    ]

    commands = [
        step.get("run", "").strip()
        for step in steps
    ]

    check(
        "Cosign installation configured",
        any(
            action.startswith("sigstore/cosign-installer@")
            for action in actions
        ),
    )

    check(
        "Signing rehearsal execution",
        commands.count(
            "bash scripts/signing-rehearsal.sh"
        ) == 1,
    )

    check(
        "Evidence upload configured",
        any(
            action.startswith("actions/upload-artifact@")
            for action in actions
        ),
    )

    check(
        "No failure bypass",
        all(
            step.get("continue-on-error", "false") == "false"
            for step in steps
        ),
    )

    content = SCRIPT.read_text(encoding="utf-8")

    check(
        "Signing command present",
        "cosign sign-blob" in content,
    )

    check(
        "Signature verification present",
        "cosign verify-blob" in content,
    )

    check(
        "Certificate identity configured",
        "--certificate-identity" in content,
    )

    check(
        "OIDC issuer configured",
        "https://token.actions.githubusercontent.com" in content,
    )

    check(
        "Modified document test present",
        "modified-document.log" in content,
    )

    check(
        "Incorrect identity test present",
        "incorrect-identity.log" in content,
    )

    combined = "\n".join(commands) + "\n" + content

    prohibited = [
        r"\bgh\s+release\s+create\b",
        r"\bgit\s+push\b",
        r"\bgh\s+variable\s+set\b",
    ]

    check(
        "No direct publication commands",
        not any(
            re.search(pattern, combined)
            for pattern in prohibited
        ),
    )

    passed = 0

    for name, successful in checks:

        status = "PASS" if successful else "FAIL"

        print(f"{name:<55} {status}")

        if successful:
            passed += 1

    failed = len(checks) - passed

    print("-" * 75)
    print(f"Total checks : {len(checks)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")
    print("=" * 75)

    if failed:
        print("SIGNING WORKFLOW VALIDATION FAILED")
        return 1

    print("SIGNING WORKFLOW VALIDATION PASSED")
    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except (
        OSError,
        ValueError,
        AttributeError,
        TypeError,
        yaml.YAMLError,
    ) as error:

        print(f"VALIDATION ERROR: {error}")
        sys.exit(1)
