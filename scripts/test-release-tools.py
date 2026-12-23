#!/usr/bin/env python3

import importlib.util
import json
import shutil
import tempfile
import unittest

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SCRIPTS = ROOT / "scripts"


def load_module(name, filename):

    spec = importlib.util.spec_from_file_location(
        name,
        SCRIPTS / filename
    )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    return module


version_tool = load_module(
    "version_tool",
    "validate-version.py"
)

release_tool = load_module(
    "release_tool",
    "verify-release.py"
)


class VersionValidationTest(unittest.TestCase):

    def test_snapshot_allowed_in_dry_run(self):

        self.assertFalse(
            version_tool.validate(
                "0.3.0-SNAPSHOT",
                "dry-run",
                ""
            )
        )

    def test_snapshot_rejected_for_release(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0-SNAPSHOT",
                "release",
                "v0.3.0"
            )

    def test_valid_release(self):

        self.assertTrue(
            version_tool.validate(
                "0.3.0",
                "release",
                "v0.3.0"
            )
        )

    def test_incorrect_tag(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0",
                "release",
                "v0.4.0"
            )

    def test_invalid_version(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "invalid",
                "dry-run",
                ""
            )

    def test_leading_zero_rejected(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "01.3.0",
                "dry-run",
                ""
            )

    def test_candidate_allowed_in_dry_run(self):

        self.assertFalse(
            version_tool.validate(
                "0.3.0-RC1",
                "dry-run",
                ""
            )
        )

    def test_candidate_rejected_for_release(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0-RC1",
                "release",
                "v0.3.0-RC1"
            )

    def test_second_candidate_allowed(self):

        self.assertFalse(
            version_tool.validate(
                "0.3.0-RC2",
                "dry-run",
                ""
            )
        )

    def test_candidate_zero_rejected(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0-RC0",
                "dry-run",
                ""
            )

    def test_candidate_leading_zero_rejected(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0-RC01",
                "dry-run",
                ""
            )

    def test_final_version_stable_in_dry_run(self):

        self.assertTrue(
            version_tool.validate(
                "0.3.0",
                "dry-run",
                ""
            )
        )

    def test_custom_tag_prefix(self):

        self.assertTrue(
            version_tool.validate(
                "0.3.0",
                "release",
                "release-0.3.0",
                "release-"
            )
        )

    def test_invalid_release_mode(self):

        with self.assertRaises(ValueError):

            version_tool.validate(
                "0.3.0",
                "unknown",
                ""
            )


class ArtifactVerificationTest(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.directory = (
            Path(self.temp.name) / "release"
        )

        shutil.copytree(
            ROOT / "target" / "release",
            self.directory
        )

    def tearDown(self):

        self.temp.cleanup()

    def test_valid_release_candidate(self):

        release_tool.verify(self.directory)

    def test_modified_jar_detected(self):

        jar = next(
            self.directory.glob("*.jar")
        )

        with jar.open("ab") as stream:
            stream.write(b"TEST-MODIFICATION")

        with self.assertRaises(ValueError):

            release_tool.verify(self.directory)

    def test_missing_sbom_detected(self):

        (
            self.directory / "trust-qa-sbom.json"
        ).unlink()

        with self.assertRaises(ValueError):

            release_tool.verify(self.directory)

    def test_modified_metadata_detected(self):

        file = (
            self.directory / "release-metadata.json"
        )

        data = json.loads(file.read_text())

        data["version"] = "9.9.9"

        file.write_text(json.dumps(data))

        with self.assertRaises(ValueError):

            release_tool.verify(self.directory)

    def test_wrong_commit_detected(self):

        with self.assertRaises(ValueError):

            release_tool.verify(
                self.directory,
                "incorrect-commit"
            )

    def test_missing_checksum_detected(self):

        (
            self.directory / "SHA256SUMS"
        ).unlink()

        with self.assertRaises(ValueError):

            release_tool.verify(self.directory)


if __name__ == "__main__":

    unittest.main(verbosity=2)