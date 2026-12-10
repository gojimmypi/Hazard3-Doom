# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Verify clean-output isolation without installing packages or building HTML."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


RUNNER = Path(__file__).resolve().parents[2] / "scripts/test-readthedocs.sh"
OUTPUT_DIRS = ("html", "doctrees", "linkcheck")


class ReadTheDocsRunnerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        scripts = self.root / "scripts"
        scripts.mkdir()
        self.runner = scripts / RUNNER.name
        shutil.copyfile(RUNNER, self.runner)
        self.executable(scripts / "inventory.sh", "#!/bin/bash\nexit 0\n")
        docs = self.root / "docs"
        docs.mkdir()
        (docs / "conf.py").touch()
        (docs / "requirements.txt").touch()
        (self.root / ".readthedocs.yaml").write_text('build:\n  tools:\n    python: "3.12"\n', encoding="utf-8")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        # Select a known Python version without depending on the host interpreter.
        # Reject venv creation so a cleanup regression cannot install anything.
        self.executable(bin_dir / "python3.12", "#!/bin/bash\nif [[ $1 == -c ]]; then echo 3.12; else exit 74; fi\n")
        self.env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"])
        self.build = self.root / "build/readthedocs"
        self.venv = self.build / ".venv-python3.12"
        (self.venv / "bin").mkdir(parents=True)
        # The first existing-venv invocation is after the cleanup step. Stop
        # there deliberately: these tests need no Sphinx or network access.
        self.executable(self.venv / "bin/python", "#!/bin/bash\nexit 73\n")
        self.marker = self.venv / "playwright-installed"
        self.marker.write_text("preserve me", encoding="utf-8")
        self.stamp = self.build / ".requirements-python3.12.sha256"
        self.stamp.write_text("existing requirements stamp", encoding="utf-8")
        for root in (self.build, self.build / "preview"):
            for directory in OUTPUT_DIRS:
                path = root / directory
                path.mkdir(parents=True)
                (path / "old-output").touch()

    @staticmethod
    def executable(path, content):
        path.write_text(content, encoding="utf-8")
        path.chmod(0o755)

    def run_runner(self, *args):
        return subprocess.run(["bash", str(self.runner), *args], cwd=self.root,
                              env=self.env, capture_output=True, text=True, timeout=15)

    def check_clean(self, quick):
        args = ["--clean"] + (["--quick"] if quick else [])
        result = self.run_runner(*args)
        self.assertEqual(result.returncode, 73, result.stdout + result.stderr)
        self.assertEqual(self.marker.read_text(encoding="utf-8"), "preserve me")
        self.assertEqual(self.stamp.read_text(encoding="utf-8"), "existing requirements stamp")
        cleaned = self.build / "preview" if quick else self.build
        preserved = self.build if quick else self.build / "preview"
        for directory in OUTPUT_DIRS:
            self.assertFalse((cleaned / directory).exists(), directory)
            self.assertTrue((preserved / directory / "old-output").is_file(), directory)

    def test_clean_preserves_venv_and_preview(self):
        self.check_clean(quick=False)

    def test_quick_clean_preserves_venv_and_full_build(self):
        self.check_clean(quick=True)

    def test_recreate_venv_is_explicit_and_preserves_output(self):
        result = self.run_runner("--recreate-venv", "--setup-only")
        # The fake host interpreter rejects the requested venv creation.
        self.assertIn("Could not create the virtual environment", result.stderr)
        self.assertFalse(self.venv.exists())
        self.assertFalse(self.stamp.exists())
        for root in (self.build, self.build / "preview"):
            for directory in OUTPUT_DIRS:
                self.assertTrue((root / directory / "old-output").is_file(), directory)
