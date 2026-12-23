#!/usr/bin/env python3

import unittest

from release_version import (
    validate_version,
    validate_release_version,
    classify_version,
    is_candidate,
    is_snapshot,
    is_final,
)


class VersionFormatTest(unittest.TestCase):

    def test_valid_snapshot(self):

        self.assertEqual(
            validate_version("0.3.0-SNAPSHOT"),
            "0.3.0-SNAPSHOT",
        )

    def test_valid_candidate(self):

        self.assertEqual(
            validate_version("0.3.0-RC1"),
            "0.3.0-RC1",
        )

    def test_multiple_digit_candidate(self):

        self.assertTrue(
            is_candidate("0.3.0-RC12")
        )

    def test_valid_final(self):

        self.assertTrue(
            is_final("0.3.0")
        )

    def test_snapshot_classification(self):

        self.assertTrue(
            is_snapshot("0.4.0-SNAPSHOT")
        )

    def test_candidate_classification(self):

        self.assertEqual(
            classify_version("0.3.0-RC1"),
            "RELEASE_CANDIDATE",
        )

    def test_final_classification(self):

        self.assertEqual(
            classify_version("1.0.0"),
            "RELEASE",
        )

    def test_invalid_versions(self):

        invalid_versions = [
            "",
            "invalid",
            "0.3",
            "v0.3.0",
            "01.3.0",
            "0.03.0",
            "0.3.00",
            "0.3.0-RC",
            "0.3.0-RC0",
            "0.3.0-RC01",
            "0.3.0-rc1",
            "0.3.0-RC-1",
            "0.3.0-SNAPSHOT-RC1",
            "0.3.0-BETA",
            " 0.3.0",
            "0.3.0 ",
        ]

        for version in invalid_versions:

            with self.subTest(version=version):

                with self.assertRaises(ValueError):
                    validate_version(version)


class ReleasePolicyTest(unittest.TestCase):

    def test_snapshot_dry_run_allowed(self):

        self.assertEqual(
            validate_release_version(
                "0.3.0-SNAPSHOT",
                "dry-run",
            ),
            "0.3.0-SNAPSHOT",
        )

    def test_candidate_dry_run_allowed(self):

        self.assertEqual(
            validate_release_version(
                "0.3.0-RC1",
                "dry-run",
            ),
            "0.3.0-RC1",
        )

    def test_final_dry_run_allowed(self):

        self.assertEqual(
            validate_release_version(
                "0.3.0",
                "dry-run",
            ),
            "0.3.0",
        )

    def test_snapshot_publication_rejected(self):

        with self.assertRaises(ValueError):

            validate_release_version(
                "0.3.0-SNAPSHOT",
                "release",
                "v0.3.0-SNAPSHOT",
            )

    def test_candidate_publication_rejected(self):

        with self.assertRaises(ValueError):

            validate_release_version(
                "0.3.0-RC1",
                "release",
                "v0.3.0-RC1",
            )

    def test_final_publication_allowed(self):

        self.assertEqual(
            validate_release_version(
                "0.3.0",
                "release",
                "v0.3.0",
            ),
            "0.3.0",
        )

    def test_wrong_release_tag_rejected(self):

        with self.assertRaises(ValueError):

            validate_release_version(
                "0.3.0",
                "release",
                "v0.3.1",
            )

    def test_missing_release_tag_rejected(self):

        with self.assertRaises(ValueError):

            validate_release_version(
                "0.3.0",
                "release",
            )

    def test_invalid_mode_rejected(self):

        with self.assertRaises(ValueError):

            validate_release_version(
                "0.3.0",
                "unknown",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)