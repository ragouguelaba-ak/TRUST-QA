#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(
    cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd
)"

cd "$PROJECT_ROOT"

echo "============================================="
echo "TRUST-QA CONTINUOUS TESTING PIPELINE"
echo "============================================="

echo
echo "Step 1 - Verify environment"

java -version
mvn -version
python3 --version
node --version
npm --version

echo
echo "Step 2 - Execute Maven build"

build_status=0

mvn -B clean verify || build_status=$?

echo
echo "Step 3 - Generate combined test summary"

summary_status=0

python3 scripts/test-summary.py || summary_status=$?

echo
echo "Step 4 - Execute quality gates"

quality_status=0

python3 scripts/quality-gate.py || quality_status=$?

echo
echo "Step 5 - Generate Allure report"

report_status=0

if [ -d target/allure-results ] &&
   find target/allure-results \
        -name '*-result.json' \
        -print -quit | grep -q .
then

    cat > target/allure-results/environment.properties <<EOF
Project=TRUST-QA
Version=0.2.0-SNAPSHOT
Java=21
Spring.Boot=3.5.7
Database=H2
Environment=${CI:-local}
Build.Tool=Maven
EOF

    npx --yes allure-commandline@2.34.1 generate \
        target/allure-results \
        --clean \
        -o target/allure-report \
        || report_status=$?

else

    echo "ERROR - Missing Allure test results"

    report_status=1

fi

echo
echo "============================================="
echo "PIPELINE RESULTS"
echo "============================================="

echo "Maven exit code:    $build_status"
echo "Summary exit code:  $summary_status"
echo "Quality exit code:  $quality_status"
echo "Report exit code:   $report_status"

if [ "$build_status" -ne 0 ] ||
   [ "$summary_status" -ne 0 ] ||
   [ "$quality_status" -ne 0 ] ||
   [ "$report_status" -ne 0 ]
then

    echo
    echo "QUALITY PIPELINE FAILED"

    exit 1

fi

echo
echo "QUALITY PIPELINE PASSED"

echo
echo "Allure report:"
echo "target/allure-report/index.html"

echo
echo "JaCoCo report:"
echo "target/site/jacoco/index.html"