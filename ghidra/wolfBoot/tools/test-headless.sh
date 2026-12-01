#!/usr/bin/env bash
# test-headless.sh
#
# Run the synthetic firmware import regression in headless Ghidra.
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

set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"

# Use an existing Ghidra installation with the extension already installed.
: "${GHIDRA_INSTALL_DIR:?Set GHIDRA_INSTALL_DIR to the Ghidra installation directory}"
analyzer="$GHIDRA_INSTALL_DIR/support/analyzeHeadless"
if [[ ! -x "$analyzer" ]]; then
    echo "Ghidra headless launcher not found or not executable: $analyzer" >&2
    exit 1
fi

# Generate a fresh fixture and use a unique project and log for every run.
bash tools/test-parser.sh
mkdir -p build/headless
run_dir=$(mktemp -d "$root/build/headless/run.XXXXXX")
java -cp build/parser-classes wolfboot.format.WolfBootParserTest "$run_dir"
log="$run_dir/headless.log"

# Exercise the installed loader and its packaged post-import script.
# Auto-analysis is disabled to isolate the loader regression.
"$analyzer" "$run_dir" wolfboot-smoke \
    -import "$run_dir/synthetic-wolfboot.bin" \
    -loader WolfBootLoader -processor RISCV:LE:32:default -cspec gcc \
    -loader-headerSize 256 -loader-payloadAddress 0x10000 \
    -loader-entryAddress 0x10000 -loader-executable true \
    -noanalysis -deleteProject -postScript CheckWolfBootImport.java \
    2>&1 | tee "$log"

# Ghidra can catch a script exception and still exit successfully. Require the
# actual script's decorated PASS message, not just the launcher exit status.
if grep -Fq 'REPORT SCRIPT ERROR:' "$log"; then
    echo "FAIL: Ghidra reported a script error; see $log" >&2
    exit 1
fi
if ! grep -Eq 'CheckWolfBootImport\.java> PASS: wolfBoot synthetic fixture layout and payload([[:space:]]+\(GhidraScript\))?[[:space:]]*$' "$log"; then
    echo "FAIL: wolfBoot regression PASS message missing; see $log" >&2
    exit 1
fi
printf 'PASS: headless wolfBoot import regression\nLog: %s\n' "$log"
