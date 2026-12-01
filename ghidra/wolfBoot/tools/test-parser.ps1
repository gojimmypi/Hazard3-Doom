# test-parser.ps1
#
# Compile and run standalone parser regression tests on Windows.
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

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    New-Item -ItemType Directory -Force build/parser-classes | Out-Null
    $sources = Get-ChildItem -Recurse -Filter *.java -Path @('src/main/java/wolfboot/format', 'src/main/java/wolfboot/io', 'src/main/java/wolfboot/cli', 'src/test/java')
    & javac --release 21 -Xlint:all -Werror -d build/parser-classes @($sources.FullName)
    if ($LASTEXITCODE -ne 0) { throw 'javac failed' }
    & java -cp build/parser-classes wolfboot.format.WolfBootParserTest
    if ($LASTEXITCODE -ne 0) { throw 'Parser tests failed' }
} finally {
    Pop-Location
}
