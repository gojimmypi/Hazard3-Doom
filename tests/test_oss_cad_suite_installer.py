# SPDX-License-Identifier: Apache-2.0

import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest


INSTALLER = Path(__file__).resolve().parents[1] / "scripts/install-oss-cad-suite.sh"
DEFAULTS = INSTALLER.with_name("oss-cad-suite-defaults.sh")
# A synthetic release is deliberately distinct from the qualified releases.
CUSTOM_VERSION = "1900-01-01"


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux installer")
class OssCadSuiteInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.dest = self.root / "install"
        self.archive = self.root / "fixture.tgz"
        self.script = self.root / INSTALLER.name
        shutil.copyfile(INSTALLER, self.script)
        shutil.copyfile(DEFAULTS, self.root / DEFAULTS.name)
        self.default_version = subprocess.check_output(
            ["bash", "-c", '. "$1"; printf "%s" "$DEFAULT_OSS_CAD_SUITE_VERSION"',
             "bash", str(DEFAULTS)], text=True,
        )
        self.stub("inventory.sh", "exit 0", self.root)
        self.stub("uname", "echo x86_64")
        self.stub("df", "printf 'Filesystem 1024-blocks Used Available Capacity Mounted on\nfixture 99999999 1 99999998 1%% /\n'")
        self.stub("curl", '''
while (($#)); do
    if [[ "$1" == "--output" ]]; then
        cp -- "$FIXTURE_ARCHIVE" "$2"
        exit
    fi
    shift
done
exit 1
''')
        self.stub("sudo", "exit 99")
        self.env = dict(os.environ, HOME=str(self.home),
                        PATH=str(self.bin) + ":/usr/bin:/bin",
                        FIXTURE_ARCHIVE=str(self.archive))
        self.env.pop("OSS_CAD_SUITE_SHA256", None)
        self.env.pop("OSS_CAD_SUITE_VERSION", None)

        # Tiny valid archive: no real network, packages or FPGA tools needed.
        with tarfile.open(self.archive, "w:gz") as archive:
            for tool in ("yosys", "nextpnr-ecp5", "ecppack"):
                data = b"#!/bin/sh\nprintf 'fixture tool\\n'\n"
                info = tarfile.TarInfo("oss-cad-suite/bin/" + tool)
                info.mode = 0o755
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        self.digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def stub(self, name, body, directory=None):
        path = (directory or self.bin) / name
        path.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
        path.chmod(0o755)

    def run_installer(self, *args):
        return subprocess.run(
            ["bash", str(self.script), "--install-root", str(self.dest),
             "--skip-packages", *args],
            env=self.env, capture_output=True, text=True, timeout=30,
        )

    def test_help_uses_configured_default(self):
        result = self.run_installer("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Default: " + self.default_version, result.stdout)

    def test_wrapper_defaults_and_override(self):
        # Replace the delegated installer with an argument-only stub.
        self.stub(self.script.name, 'printf "%s\\n" "$@"', self.root)
        for name in ("install-yosys.sh", "install-nextpnr-ecp5.sh"):
            with self.subTest(wrapper=name):
                wrapper = self.root / name
                shutil.copyfile(INSTALLER.with_name(name), wrapper)
                help_result = subprocess.run(
                    ["bash", str(wrapper), "--help"], env=self.env,
                    capture_output=True, text=True, timeout=30, check=True,
                )
                self.assertIn("Default: " + self.default_version, help_result.stdout)
                for args, version in (([], self.default_version),
                                      (["--oss-cad-suite-version", CUSTOM_VERSION], CUSTOM_VERSION)):
                    result = subprocess.run(
                        ["bash", str(wrapper), "--skip-packages", *args],
                        env=self.env, capture_output=True, text=True,
                        timeout=30, check=True,
                    )
                    self.assertEqual(result.stdout.splitlines(),
                                     ["--version", version, "--skip-packages"])

    def test_unpinned_release_requires_digest(self):
        result = self.run_installer("--version", CUSTOM_VERSION)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("valid SHA-256", result.stderr)
        self.assertFalse(self.dest.exists())

    def test_pinned_digest_cannot_be_overridden(self):
        result = self.run_installer("--sha256", "0" * 64)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("conflicts", result.stderr)
        self.assertFalse(self.dest.exists())

    def test_invalid_archive_preserves_incomplete_install(self):
        previous = self.dest / self.default_version
        previous.mkdir(parents=True)
        marker = previous / "keep"
        marker.write_text("existing installation", encoding="utf-8")
        self.stub("tar", 'touch "$FIXTURE_ARCHIVE.extracted"; exit 99')
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAILED", result.stdout)
        self.assertTrue(marker.exists())
        self.assertFalse(Path(str(self.archive) + ".extracted").exists())
        self.assertFalse((self.dest / "current").exists())

    def test_verified_custom_archive_is_installed(self):
        result = self.run_installer("--version", CUSTOM_VERSION,
                                    "--sha256", self.digest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Verifying SHA-256 checksum", result.stdout)
        self.assertTrue((self.dest / "current/oss-cad-suite/bin/yosys").is_file())
        self.assertFalse((self.home / ".bashrc").exists())
        reused = self.run_installer("--version", CUSTOM_VERSION,
                                    "--sha256", self.digest)
        self.assertEqual(reused.returncode, 0, reused.stdout + reused.stderr)
        self.assertIn("have not been reverified", reused.stdout)


if __name__ == "__main__":
    unittest.main()
