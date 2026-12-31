"""Offline pin mapping and build isolation regression."""
import os
from pathlib import Path
import re
import subprocess
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class StartupDiagnostic(unittest.TestCase):
    def run_make(self, *args, flags=("-s",)):
        # These subprocesses inspect independent build profiles, not sub-makes
        # of the current profile. GNU make exports command-line assignments
        # both directly and through MAKEFLAGS/MAKEOVERRIDES.
        env = os.environ.copy()
        for name in (
            "MAKEFLAGS", "MFLAGS", "GNUMAKEFLAGS", "MAKEOVERRIDES",
            "MAKELEVEL", "MAKEFILES", "STARTUP_DIAG", "DFU_FULL_IMAGE",
            "RUNTIME_WINDOW", "SEED",
        ):
            env.pop(name, None)
        return subprocess.run(
            ["make", *flags, "-f", "Makefile.ulx5m-gs", "show-settings", *args],
            cwd=ROOT, env=env, text=True, capture_output=True,
        )

    def settings(self, *args):
        return self.run_make(*args)

    def test_pin_overlay(self):
        pattern = r'Loc\s*=\s*"([^"]+)"'
        main = (ROOT / "data/ulx5m-gs.ccf").read_text()
        overlay = (ROOT / "data/ulx5m-gs-startup-diagnostic.ccf").read_text()
        pins = re.findall(pattern, overlay)
        self.assertEqual(pins, [
            "IO_NA_A6", "IO_NA_A8", "IO_NA_B8",
            "IO_NA_B7", "IO_NB_B0", "IO_NB_A0",
        ])
        self.assertFalse(set(pins) & set(re.findall(pattern, main)))
        self.assertEqual(re.findall(r'Pin_out "startup_diag\[(\d)\]"', overlay),
                         list("012345"))

    def test_production_default(self):
        result = self.settings()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("STARTUP_DIAG=0", result.stdout)
        self.assertIn("DFU_FULL_IMAGE=0 (FWTN)", result.stdout)
        self.assertIn("/bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit", result.stdout)

    def test_diagnostic_profile(self):
        result = self.settings("STARTUP_DIAG=1", "DFU_FULL_IMAGE=1", "RUNTIME_WINDOW=1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(FWTF-RUNTIME-STARTUP-DIAG)", result.stdout)
        self.assertIn("/startup-diagnostic/top_ulx5m_gs_bootloader-STARTUP-DIAGNOSTIC.bit", result.stdout)
        top = (ROOT / "rtl/top_ulx5m_gs_bootloader.v").read_text()
        self.assertIn("startup-diagnostic/ulx5m_bootloader.hex", top)
        self.assertIn("startup-diagnostic/cmd.hex", top)

    def test_build_prerequisites(self):
        for args, expected, forbidden in (
            ([], "test", "startup-diagnostic-test"),
            (["STARTUP_DIAG=1", "DFU_FULL_IMAGE=1", "RUNTIME_WINDOW=1"],
             "startup-diagnostic-test", "test"),
        ):
            result = self.run_make(*args, flags=("-pn",))
            self.assertEqual(result.returncode, 0, result.stderr)
            rule = next(line for line in result.stdout.splitlines()
                        if line.startswith("build:"))
            prerequisites = rule.split()[1:]
            self.assertIn(expected, prerequisites)
            self.assertIn("verify-serv", prerequisites)
            self.assertNotIn(forbidden, prerequisites)

    def test_parent_make_environment(self):
        with mock.patch.dict(os.environ, {
            "MAKEFLAGS": " -- STARTUP_DIAG=1 DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1 SEED=160",
            "STARTUP_DIAG": "1", "DFU_FULL_IMAGE": "1", "RUNTIME_WINDOW": "1",
            "SEED": "160",
        }):
            self.test_production_default()
            self.test_build_prerequisites()
            self.test_reject_wrong_profile()

    def test_reject_wrong_profile(self):
        self.assertNotEqual(self.settings("STARTUP_DIAG=1").returncode, 0)
        self.assertNotEqual(self.settings("STARTUP_DIAG=2").returncode, 0)


if __name__ == "__main__":
    unittest.main()
