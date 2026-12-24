#!/usr/bin/env python3

import csv
import importlib.util
import subprocess
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SCRIPTS = ROOT / "scripts"

REPORTS = ROOT / "target" / "traceability"

DATA = ROOT / "docs" / "testing" / "data"

ENGINE = SCRIPTS / "map-business-rules.py"

PG = "PostgreSQL End-to-End Course API Tests#"


FUNCTIONAL_PLAN = {

    "TC-003": (
        "API-002",
        PG + "returnsEmptyCourseCollection",
    ),

    "TC-004": (
        "API-002",
        PG + "listsCoursesAcrossAllStatuses",
    ),

    "TC-006": (
        "API-004",
        PG + "updatesDraft",
    ),

    "TC-007": (
        "API-004",
        PG + "updatesPublishedCourse",
    ),

    "TC-008": (
        "API-005",
        PG + "transition(String, String, String)[1]",
    ),

    "TC-009": (
        "API-006",
        PG + "transition(String, String, String)[2]",
    ),

    "TC-010": (
        "API-006",
        PG + "transition(String, String, String)[3]",
    ),

    "TC-011": (
        "API-007",
        PG + "listsOnlyPublished",
    ),

    "TC-012": (
        "API-007",
        PG + "returnsEmptyPublishedCollection",
    ),
}


def load_engine():

    if not ENGINE.is_file():

        raise ValueError(
            f"Mapping engine missing: {ENGINE}"
        )

    spec = importlib.util.spec_from_file_location(
        "trustqa_mapping_engine",
        ENGINE
    )

    if spec is None or spec.loader is None:

        raise ValueError(
            "Cannot load mapping engine"
        )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    return module


def validate_inventory():

    inventory = REPORTS / "executed-tests.csv"

    with inventory.open(
        encoding="utf-8-sig",
        newline=""
    ) as stream:

        rows = list(csv.DictReader(stream))

    references = {
        row["reference"]: row
        for row in rows
    }

    if len(references) != len(rows):

        raise ValueError(
            "Duplicate execution references found"
        )

    passed = sum(
        row["status"].upper() == "PASSED"
        for row in rows
    )

    if len(rows) < 223:

        raise ValueError(
            f"Expected at least 223 executions, "
            f"found {len(rows)}"
        )

    if passed != len(rows):

        raise ValueError(
            "Some automated executions did not pass"
        )

    for case_id, (_, reference) in FUNCTIONAL_PLAN.items():

        if reference not in references:

            raise ValueError(
                f"{case_id}: Missing execution {reference}"
            )

        execution = references[reference]

        if execution["engine"].lower() != "failsafe":

            raise ValueError(
                f"{case_id}: Expected Failsafe execution"
            )

        print(f"[PASS] {case_id} -> {reference}")


def validate_transition_order():

    path = (
        ROOT
        / "src/test/java/qa/course/integration"
        / "CoursePostgresApiIT.java"
    )

    source = path.read_text(encoding="utf-8")

    import re

    method = re.search(
        r"\bvoid\s+transition\s*\(",
        source
    )

    if method is None:

        raise ValueError(
            "Transition method missing"
        )

    previous = source[:method.start()]

    start = previous.rfind("@CsvSource")

    if start < 0:

        raise ValueError(
            "Transition parameter source missing"
        )

    block = previous[start:]

    values = re.findall(
        r'"([^"]+)"',
        block
    )

    expected = [
        "draft,publish,PUBLISHED",
        "draft,archive,ARCHIVED",
        "published,archive,ARCHIVED",
    ]

    if values != expected:

        raise ValueError(
            "Transition parameter order has changed. "
            "Review mappings before proceeding."
        )

    print("[PASS] Transition parameter ordering")


def main():

    print("=" * 80)
    print("TRUST-QA REST API FUNCTIONAL MAPPING")
    print("=" * 80)

    validate_inventory()

    validate_transition_order()

    engine = load_engine()

    engine.PRIMARY_PLAN = FUNCTIONAL_PLAN

    engine.SUPPORTING_PLAN = []

    print()
    print("Executing shared mapping engine")
    print("-" * 80)

    return engine.main()


if __name__ == "__main__":

    try:

        sys.exit(main())

    except (
        OSError,
        ValueError,
        KeyError,
        csv.Error,
        subprocess.CalledProcessError
    ) as error:

        print(f"FUNCTIONAL MAPPING FAILED: {error}")

        sys.exit(1)
