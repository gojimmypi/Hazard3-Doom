"""Qualified openFPGALoader identities for Hazard3-Doom ULX5M workflows."""

import hashlib
from pathlib import Path
import subprocess

UPSTREAM_VERSION = "v1.2.0"

LINUX_VERSION = UPSTREAM_VERSION
WINDOWS_VERSION = UPSTREAM_VERSION + "-gojimmypi.1+6396a74"

WINDOWS_SHA256 = (
    "563ec775697d5cfb02bc8ab51ac5ed7db33"
    "e21487c0e231691c4fe62dd6a82c1"
)

WINDOWS_FILENAME = "openFPGALoader.exe"
REFERENCE_WINDOWS_FILENAME = "openFPGALoader-" + UPSTREAM_VERSION + ".exe"
REFERENCE_WINDOWS_SHA256 = (
    "9be9dcdb6e00e6d473f1031a459658561c"
    "95630584b1a5739aa2b8788237adea"
)


def verify_programmer(path, *, windows, reference=False):
    """Fail closed before JTAG; stock reference is separate from the default."""
    path = Path(path)
    if not path.is_file():
        raise ValueError("openFPGALoader missing: " + str(path))
    if windows:
        expected_hash = REFERENCE_WINDOWS_SHA256 if reference else WINDOWS_SHA256
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
            raise ValueError("openFPGALoader SHA256 does not match qualified executable: " + str(path))
    version = UPSTREAM_VERSION if reference else (WINDOWS_VERSION if windows else LINUX_VERSION)
    expected = "openFPGALoader " + version
    actual = subprocess.check_output(
        [str(path), "--version"], stderr=subprocess.STDOUT, text=True
    ).strip()
    if actual != expected:
        raise ValueError("Unsupported openFPGALoader version: expected %r, got %r" % (expected, actual))
    return actual
