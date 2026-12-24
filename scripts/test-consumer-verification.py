#!/usr/bin/env python3

import hashlib
import shutil
import subprocess
import tempfile
import unittest

from pathlib import Path


class Consumer(unittest.TestCase):

    def setUp(self):

        tmp = tempfile.TemporaryDirectory()

        self.addCleanup(tmp.cleanup)

        root = Path(tmp.name)

        self.d = root / "assets"

        self.d.mkdir()

        self.script = (
            root / "verify-downloaded-release.sh"
        )

        shutil.copy(
            Path(__file__).with_name(
                self.script.name
            ),
            self.script
        )

        self.stubs = [
            "verify-signatures.sh",
            "verify-release.py",
            "verify-provenance.sh"
        ]

        for name in self.stubs:

            (root / name).write_text(
                "exit(0)"
                if name.endswith(".py")
                else "exit 0"
            )

        self.manifest = self.d / "SHA256SUMS"

        names = [
            "trust-qa-0.3.0.jar",
            "release-metadata.json",
            "trust-qa-sbom.json",
            "trust-qa-sbom.xml"
        ]

        for name in names + [
            "SHA256SUMS.sigstore.json"
        ]:

            (self.d / name).write_bytes(b"x")

        self.line = (
            hashlib.sha256(b"x").hexdigest()
            + "  "
        )

        self.manifest.write_text(
            "".join(
                self.line + n + "\n"
                for n in names
            )
        )

    def run_check(self, ok=False):

        result = subprocess.run(
            [
                "bash",
                self.script,
                "v0.3.0",
                "a" * 40,
                self.d
            ],
            capture_output=True,
            text=True
        )

        self.assertEqual(
            result.returncode == 0,
            ok,
            result.stderr
        )

    def test_valid(self):

        self.run_check(True)

    def test_changed(self):

        (
            self.d / "trust-qa-0.3.0.jar"
        ).write_bytes(b"changed")

        self.run_check()

    def test_missing(self):

        (
            self.d / "SHA256SUMS.sigstore.json"
        ).unlink()

        self.run_check()

    def test_manifest(self):

        original = self.manifest.read_text()

        for text in [
            original.splitlines()[0],
            original * 2,
            original + self.line + "../x\n"
        ]:

            self.manifest.write_text(text)

            self.run_check()

    def test_gate_failures(self):

        for name in self.stubs:

            p = self.script.parent / name

            original = p.read_text()

            p.write_text(
                "exit(1)"
                if name.endswith(".py")
                else "exit 1"
            )

            self.run_check()

            p.write_text(original)


if __name__ == "__main__":

    unittest.main(verbosity=2)
