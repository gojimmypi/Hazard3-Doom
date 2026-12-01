#!/usr/bin/env bash
# test-parser.sh
#
# Compile and run standalone parser regression tests using Bash.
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
if (( $# > 1 )); then
    echo "Usage: $0 [fixture-directory]" >&2
    exit 1
fi
for command in java javac; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Missing $command. Install JDK 21 and add its bin directory to PATH." >&2
        exit 1
    fi
done
cd "$root"
mkdir -p build/parser-classes
mapfile -t sources < <(find src/main/java/wolfboot/{format,io,cli} src/test/java -name '*.java' -print | sort)
javac --release 21 -Xlint:all -Werror -d build/parser-classes "${sources[@]}"
java -cp build/parser-classes wolfboot.format.WolfBootParserTest "$@"
