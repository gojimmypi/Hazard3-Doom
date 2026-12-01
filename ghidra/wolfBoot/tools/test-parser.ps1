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

[CmdletBinding()]
param([string]$FixtureDir)

$ErrorActionPreference = 'Stop'
foreach ($command in @('java', 'javac')) {
    if (-not (Get-Command $command -CommandType Application -ErrorAction SilentlyContinue)) {
        throw "Missing $command. Install JDK 21 and add its bin directory to PATH."
    }
}
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    New-Item -ItemType Directory -Force build/parser-classes | Out-Null
    $sources = Get-ChildItem -Recurse -Filter *.java -Path @('src/main/java/wolfboot/format', 'src/main/java/wolfboot/io', 'src/main/java/wolfboot/cli', 'src/test/java')
    & javac --release 21 -Xlint:all -Werror -d build/parser-classes @($sources.FullName)
    if ($LASTEXITCODE -ne 0) { throw "javac failed (exit $LASTEXITCODE); JDK 21 or later is required." }
    $arguments = @('-cp', 'build/parser-classes', 'wolfboot.format.WolfBootParserTest')
    if ($FixtureDir) { $arguments += $FixtureDir }
    & java @arguments
    if ($LASTEXITCODE -ne 0) { throw "Parser regression failed (exit $LASTEXITCODE)." }
} finally {
    Pop-Location
}
