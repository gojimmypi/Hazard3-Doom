#!/usr/bin/env bash
# rebuild.sh
#
# Rebuild and test the extension, regenerate fixtures, and report the
# installation archive.
#
# Copyright (C) 2026 gojimmypi
#
# This file is part of ghidra-wolfBoot.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#
# ghidra-wolfBoot is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# ghidra-wolfBoot is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

# Rebuild, test and package the extension. Do not modify installed extensions.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
usage() {
    cat <<'EOF'
Usage: bash tools/rebuild.sh [--ghidra-install-dir DIR] [--java-home DIR]
Defaults: tools/ghidra-defaults.conf; GHIDRA_INSTALL_DIR and compatible
          JAVA_HOME override configured defaults and discovery.
Builds and tests locally; does not install or uninstall the extension.
EOF
}
fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
install_dir=''
explicit_java=''
while (( $# )); do
    case "$1" in
        --ghidra-install-dir) (( $# >= 2 )) || fail "Missing value for $1"; install_dir=$2; shift 2 ;;
        --java-home) (( $# >= 2 )) || fail "Missing value for $1"; explicit_java=$2; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; fail "Unknown argument: $1" ;;
    esac
done
# shellcheck source=ghidra-environment.sh
source "$root/tools/ghidra-environment.sh"
ghidra_resolve_environment "$install_dir" "$explicit_java"
version=$ghidra_version
cd "$root"
printf 'Extension source: %s\nGhidra installation: %s (%s)\nJAVA_HOME: %s\n' "$root" "$GHIDRA_INSTALL_DIR" "$version" "$JAVA_HOME"
java -version
javac -version
# Run via Bash so a ZIP extraction or Windows checkout need not preserve +x.
# A timestamp marker excludes stale archives, including other Ghidra versions.
marker=$(mktemp)
trap 'rm -f -- "$marker"' EXIT
ghidra_run_gradle "$ghidra_java_major" bash ./gradlew --no-daemon clean check buildExtension --rerun
archives=()
while IFS= read -r -d '' archive; do archives+=("$archive"); done < <(
    find dist -maxdepth 1 -type f -name "ghidra_${version}_*_ghidra-wolfboot.zip" -newer "$marker" -print0
)
(( ${#archives[@]} == 1 )) || fail "Expected one freshly built extension ZIP; found ${#archives[@]}. Review dist and Gradle output."
archive="$root/${archives[0]}"
bash tools/test-parser.sh build/fixtures
fixture=build/fixtures/synthetic-wolfboot.bin
payload=build/fixtures/synthetic-payload.bin
extracted=build/fixtures/extracted.bin
java -cp build/parser-classes wolfboot.cli.WolfBootInspect "$fixture" --header-size 256 --extract "$extracted"
cmp -s -- "$payload" "$extracted" || fail 'Extracted payload does not match the original fixture payload.'
printf 'PASS: extracted payload matches the original (byte-for-byte).\nInstallable ZIP: %s\n' "$archive"
printf 'ZIP SHA-256: '
sha256sum -- "$archive"
printf 'Synthetic fixture: %s/%s\n' "$root" "$fixture"
printf '%s\n' 'PASS: build and standalone tests. No installed extensions were modified.' \
    'Next: install the ZIP if necessary, restart Ghidra, and run bash tools/test-headless.sh.'
