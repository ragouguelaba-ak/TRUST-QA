from pathlib import Path
import xml.etree.ElementTree as ET
import sys


# ======================================================
# Minimum required test executions per class
# ======================================================

expected = {

    "surefire": {

        "qa.DatabaseIntegrationTest": 1,

        "qa.TrustQaApplicationTest": 1,

        "qa.MockitoIntegrationTest": 1,

        "qa.MockMvcIntegrationTest": 1,

        "qa.QuizApiTest": 9,

        "qa.QuizTest": 7,

        "qa.course.entity.CourseTest": 5,

        "qa.course.repository.CourseRepositoryTest": 15,

        "qa.course.service.CourseServiceTest": 26,

        "qa.course.controller.CourseControllerTest": 21,

        "qa.course.controller.CourseValidationTest": 27,
    },

    "failsafe": {
        "qa.course.integration.CourseApiIT": 28,
        "qa.course.integration.PostgresContainerIT": 15,
        "qa.course.integration.CourseRepositoryPostgresIT": 25,
        "qa.course.integration.CoursePostgresApiIT": 30,
        "qa.course.integration.CourseConcurrencyIT": 6,
    }

}


issues = []


# ======================================================
# Verify Surefire and Failsafe reports
# ======================================================

for group, minimums in expected.items():

    counts = {}

    directory = Path(f"target/{group}-reports")

    for path in directory.glob("TEST-*.xml"):

        suite = ET.parse(path).getroot()

        name = suite.attrib["name"]

        counts[name] = int(
            suite.attrib["tests"]
        )

        for key in (
                "failures",
                "errors",
                "skipped"
        ):

            if int(suite.attrib[key]):

                issues.append(
                    f"{name} {key}={suite.attrib[key]}"
                )

    print(
        group,
        sum(counts.values()),
        "tests"
    )

    # Verify required test classes

    for name, minimum in minimums.items():

        if counts.get(name, 0) < minimum:

            issues.append(
                f"{name} below {minimum} tests"
            )


# ======================================================
# Verify JaCoCo coverage
# ======================================================

report = Path(
    "target/site/jacoco/jacoco.xml"
)


if not report.exists():

    issues.append(
        "Missing JaCoCo XML"
    )

else:

    root = ET.parse(report).getroot()

    for metric, limit in (
            ("LINE", 80),
            ("BRANCH", 75)
    ):

        counter = root.find(
            f"./counter[@type='{metric}']"
        )

        if counter is None:

            issues.append(
                f"Missing {metric} counter"
            )

            continue

        covered = int(
            counter.attrib["covered"]
        )

        missed = int(
            counter.attrib["missed"]
        )

        total = covered + missed

        if not total or covered * 100 < limit * total:

            issues.append(
                f"{metric} below {limit}% or empty"
            )

        if total:

            print(
                f"{metric} {100 * covered / total:.2f}%"
            )


# ======================================================
# Final gate result
# ======================================================

if issues:

    sys.exit(
        "\n".join(issues)
    )


print("Quality checks passed")