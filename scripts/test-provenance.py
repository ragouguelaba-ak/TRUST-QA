#!/usr/bin/env python3

import os
import subprocess
import tempfile
import unittest

from pathlib import Path


SCRIPT = Path(__file__).resolve().with_name(
    "verify-provenance.sh"
)

TAG = "v0.3.0"

SHA = "a" * 40

REPO = "ragouguelaba-ak/TRUST-QA"

FILES = [
    "trust-qa-0.3.0.jar",
    "trust-qa-sbom.json",
    "trust-qa-sbom.xml",
    "release-metadata.json",
    "SHA256SUMS"
]


class ProvenanceTest(unittest.TestCase):

    def setUp(self):

        temp = tempfile.TemporaryDirectory()

        self.addCleanup(temp.cleanup)

        self.root = Path(temp.name)

        self.log = self.root / "calls"

        for name in FILES:

            (self.root / name).write_text(
                "fixture"
            )

        gh = self.root / "gh"

        gh.write_text(
            """#!/bin/bash
echo "$*" >> "$LOG"
[[ "$3" != "./$REJECT" ]]
"""
        )

        gh.chmod(0o755)

    def check_run(
        self,
        tag=TAG,
        sha=SHA,
        reject="",
        success=False
    ):

        self.log.unlink(missing_ok=True)

        env = dict(
            os.environ,
            PATH=f"{self.root}:/usr/bin:/bin",
            LOG=str(self.log),
            REJECT=reject
        )

        result = subprocess.run(
            [
                "bash",
                SCRIPT,
                tag,
                sha,
                self.root
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=10
        )

        self.assertEqual(
            result.returncode == 0,
            success,
            result.stderr
        )

        return (
            self.log.read_text().splitlines()
            if self.log.exists()
            else []
        )

    def test_exact_commands(self):

        self.assertEqual(
            self.check_run(success=True),
            [
                f"attestation verify ./{name} --repo {REPO} "
                f"--signer-workflow {REPO}/.github/workflows/release.yml "
                f"--source-digest {SHA} --source-ref refs/tags/{TAG}"
                for name in FILES
            ]
        )

    def test_each_failure_stops_verification(self):

        for index, name in enumerate(FILES):

            with self.subTest(name=name):

                calls = self.check_run(
                    reject=name
                )

                self.assertEqual(
                    len(calls),
                    index + 1
                )

                self.assertIn(
                    f"./{name} ",
                    calls[-1]
                )

    def test_bad_tags(self):

        for tag in [
            "",
            "latest",
            "v00.3.0",
            "v0.3.0-RC1",
            "v0.3.0-SNAPSHOT"
        ]:

            with self.subTest(tag=tag):

                self.assertEqual(
                    self.check_run(tag=tag),
                    []
                )

    def test_bad_commit(self):

        self.assertEqual(
            self.check_run(
                sha="abc123"
            ),
            []
        )

    def test_invalid_files(self):

        path = self.root / "SHA256SUMS"

        path.unlink()

        self.assertEqual(
            self.check_run(),
            []
        )

        path.touch()

        self.assertEqual(
            self.check_run(),
            []
        )

        path.unlink()

        path.symlink_to(
            self.root / FILES[0]
        )

        self.assertEqual(
            self.check_run(),
            []
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
