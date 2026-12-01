# SPDX-License-Identifier: Apache-2.0
"""Test CMake tool discovery without requiring a RISC-V compiler (Linux/WSL)."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CMAKE = shutil.which("cmake")
TOOLCHAIN = Path(__file__).resolve().parents[1] / "cmake" / "riscv32-gcc.cmake"


@unittest.skipUnless(os.name == "posix" and CMAKE, "Requires POSIX and CMake")
class ToolchainDiscovery(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.first = self.root / "first"
        self.second = self.root / "second with spaces"
        self.first.mkdir()
        self.second.mkdir()
        self.env = os.environ.copy()
        self.env.pop("TOOLCHAIN_PREFIX", None)
        self.env["PATH"] = os.pathsep.join(map(str, (self.first, self.second)))

    def tools(self, directory, prefix, names=("gcc", "objcopy")):
        for name in names:
            path = directory / (prefix + name)
            path.write_text("#!/bin/sh\nexit 99\n", encoding="ascii")
            path.chmod(0o755)
        return str(directory / prefix)

    def discover(self, prefix=None):
        args = [CMAKE]
        if prefix is not None:
            args.append("-DRISCV_PREFIX=" + prefix)
        args.extend(["-P", str(TOOLCHAIN)])
        return subprocess.run(args, env=self.env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def assert_selected(self, result, prefix):
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Hazard3 RISC-V toolchain prefix: " + prefix, result.stdout)

    def test_path_prefix_order(self):
        self.tools(self.first, "riscv-none-elf-")
        expected = self.tools(self.second, "riscv32-unknown-elf-")
        self.assert_selected(self.discover(), expected)

    def test_path_directory_order(self):
        expected = self.tools(self.first, "riscv-none-elf-")
        self.tools(self.second, "riscv-none-elf-")
        self.assert_selected(self.discover(), expected)

    def test_skip_incomplete_installation(self):
        self.tools(self.first, "riscv32-unknown-elf-", ("gcc",))
        expected = self.tools(self.second, "riscv32-unknown-elf-")
        self.assert_selected(self.discover(), expected)

    def test_no_mixed_installations(self):
        self.tools(self.first, "riscv32-unknown-elf-", ("gcc",))
        self.tools(self.second, "riscv32-unknown-elf-", ("objcopy",))
        result = self.discover("riscv32-unknown-elf-")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("Incomplete RISC-V toolchain", result.stdout)

    def test_environment_override(self):
        self.tools(self.first, "riscv32-unknown-elf-")
        expected = self.tools(self.second, "riscv-none-elf-")
        self.env["TOOLCHAIN_PREFIX"] = expected
        self.assert_selected(self.discover(), expected)

    def test_cmake_override(self):
        self.env["TOOLCHAIN_PREFIX"] = self.tools(self.first, "riscv-none-elf-")
        expected = self.tools(self.second, "riscv64-unknown-elf-")
        self.assert_selected(self.discover(expected), expected)

    def test_bare_explicit_prefix(self):
        self.tools(self.first, "riscv32-unknown-elf-")
        expected = self.tools(self.second, "riscv64-unknown-elf-")
        self.assert_selected(self.discover("riscv64-unknown-elf-"), expected)

    def test_missing_explicit_no_fallback(self):
        self.tools(self.first, "riscv32-unknown-elf-")
        self.env["TOOLCHAIN_PREFIX"] = str(self.second / "missing-")
        result = self.discover()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("Incomplete RISC-V toolchain", result.stdout)

    def test_riscv64_auto_discovery(self):
        expected = self.tools(self.second, "riscv64-unknown-elf-")
        self.assert_selected(self.discover(), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
