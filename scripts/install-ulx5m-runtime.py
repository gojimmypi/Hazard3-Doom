#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compatibility entry point; existing image commands still use local builds."""

from pathlib import Path
import runpy
import sys


if __name__ == '__main__':
    # The canonical entry point owns all hardware and qualification logic.
    workflow = runpy.run_path(str(Path(__file__).with_name('factory-install-ulx5m-bootloader.py')))
    sys.exit(workflow['main'](legacy=True))
