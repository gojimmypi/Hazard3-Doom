#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Install optional development tools without replacing tools already on PATH.

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if [[ -x "${SCRIPT_DIR}/inventory.sh" ]]; then
    "${SCRIPT_DIR}/inventory.sh" --check-file "${BASH_SOURCE[0]}" || true
fi

development=0
simulation=0
hardware=0
docs=0
dry_run=0

usage()
{
    cat <<'USAGE'
Usage: install-optional-tools.sh [options]

  --development   Host compilers, Ninja, Clang, clang-tidy and ShellCheck.
  --simulation    Icarus Verilog and Verilator if not already on PATH.
  --hardware      Native programming/debug tools if not already on PATH.
  --docs          Prepare the project's documentation virtual environment.
  --all           All four groups (default if no group is selected).
  --dry-run       Print the planned work without installing anything.
  -h, --help      Show this help.

For Ubuntu (native or WSL), run as the normal development user, not root.
Install required tools with full-install.sh first. Hardware permissions,
Renode and Ghidra setup are separate documented procedures.
USAGE
}

while (($#)); do
    case "$1" in
        --development) development=1 ;;
        --simulation) simulation=1 ;;
        --hardware) hardware=1 ;;
        --docs) docs=1 ;;
        --all) development=1; simulation=1; hardware=1; docs=1 ;;
        --dry-run) dry_run=1 ;;
        -h|--help) usage; exit 0 ;;
        *) printf 'ERROR: Unknown option: %s\n' "$1" >&2; exit 2 ;;
    esac
    shift
done
if ((development + simulation + hardware + docs == 0)); then
    development=1; simulation=1; hardware=1; docs=1
fi

if ((dry_run == 0)); then
    if ((EUID == 0)); then
        printf 'ERROR: Run as the normal development user, not root.\n' >&2
        exit 1
    fi
    # shellcheck disable=SC1091
    . /etc/os-release
    if [[ "${ID:-}" != ubuntu ]]; then
        printf 'ERROR: This installer supports Ubuntu/WSL only.\n' >&2
        exit 1
    fi
fi

packages=()
missing_tool()
{
    local tool="$1" package="$2" existing
    if command -v "$tool" >/dev/null 2>&1; then
        printf 'Reuse: %s\n' "$tool"
        return 0
    fi
    # Multiple executables may share one distribution package.
    for existing in "${packages[@]}"; do
        [[ "$existing" != "$package" ]] || return 0
    done
    packages+=("$package")
}

if ((development)); then
    missing_tool gcc build-essential
    missing_tool g++ build-essential
    missing_tool ninja ninja-build
    missing_tool clang clang
    missing_tool clang-tidy clang-tidy
    missing_tool shellcheck shellcheck
fi
if ((simulation)); then
    missing_tool iverilog iverilog
    missing_tool verilator verilator
fi
if ((hardware)); then
    missing_tool openocd openocd
    missing_tool dfu-util dfu-util
    missing_tool openFPGALoader openfpgaloader
    missing_tool lsusb usbutils
    if ! command -v fujprog >/dev/null 2>&1; then
        printf '%s\n' 'NOTE: fujprog is supplied by the pinned OSS CAD Suite; use install-oss-cad-suite.sh if needed.'
    fi
    printf '%s\n' 'NOTE: USB udev rules and dialout membership require separate hardware-access setup.'
fi

failed=0
if ((${#packages[@]})); then
    printf 'APT packages: %s\n' "${packages[*]}"
    if ((dry_run == 0)); then
        if ! sudo apt-get -o Dpkg::Use-Pty=0 update ||
           ! sudo apt-get -o Dpkg::Use-Pty=0 install -y "${packages[@]}"; then
            printf 'ERROR: Optional APT package installation failed.\n' >&2
            failed=1
        fi
    fi
else
    printf '%s\n' 'No optional APT packages needed for the selected groups.'
fi
if ((docs)); then
    printf '%s\n' 'Documentation: test-readthedocs.sh --setup-only'
    if ((dry_run == 0)); then
        if ! "${SCRIPT_DIR}/test-readthedocs.sh" --setup-only; then
            printf 'ERROR: Documentation environment setup failed.\n' >&2
            failed=1
        fi
    fi
fi
if ((dry_run)); then
    printf '%s\n' 'Dry run: no packages or configuration changed.'
elif ((failed == 0)); then
    printf '%s\n' 'Optional tool installation complete. Run requirements-check.sh to verify.'
fi
exit "$failed"
