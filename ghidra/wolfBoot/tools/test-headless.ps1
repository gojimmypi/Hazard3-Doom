# test-headless.ps1
#
# Run the synthetic firmware import regression in native Windows Ghidra.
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
param(
    [string]$GhidraInstallDir = $env:GHIDRA_INSTALL_DIR
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($GhidraInstallDir)) {
    throw 'Set GHIDRA_INSTALL_DIR or specify -GhidraInstallDir.'
}
$GhidraInstallDir = (Resolve-Path -LiteralPath $GhidraInstallDir).ProviderPath
$analyzer = Join-Path $GhidraInstallDir 'support/analyzeHeadless.bat'
if (-not (Test-Path -LiteralPath $analyzer -PathType Leaf)) {
    throw "Ghidra headless launcher not found: $analyzer"
}
Get-Command java, javac -CommandType Application -ErrorAction Stop | Out-Null

Push-Location -LiteralPath $root
try {
    # Compile the parser afresh and generate a separate fixture for this run.
    & .\tools\test-parser.ps1
    $run = Join-Path $root ('build/headless/run-{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $run | Out-Null
    & java -cp build/parser-classes wolfboot.format.WolfBootParserTest $run
    if ($LASTEXITCODE -ne 0) { throw "Fixture generation failed (exit $LASTEXITCODE)" }
    $fixture = Join-Path $run 'synthetic-wolfboot.bin'
    $log = Join-Path $run 'headless.log'
    if (-not (Test-Path -LiteralPath $fixture -PathType Leaf)) {
        throw "Fixture not found: $fixture"
    }

    # Exercise the installed loader and its bundled script, not source files.
    $headlessArgs = @(
        $run, 'wolfboot-smoke',
        '-import', $fixture,
        '-loader', 'WolfBootLoader',
        '-processor', 'RISCV:LE:32:default',
        '-cspec', 'gcc',
        '-loader-headerSize', '256',
        '-loader-payloadAddress', '0x10000',
        '-loader-entryAddress', '0x10000',
        '-loader-executable', 'true',
        '-noanalysis', '-deleteProject',
        '-postScript', 'CheckWolfBootImport.java'
    )
    # Windows PowerShell may wrap native stderr as ErrorRecord objects.
    # Capture diagnostics without treating ordinary stderr as a script failure.
    try {
        $ErrorActionPreference = 'Continue'
        & $analyzer @headlessArgs 2>&1 | Tee-Object -FilePath $log -ErrorAction Stop
        $headlessExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = 'Stop'
    }
    if ($headlessExit -ne 0) {
        throw "Ghidra headless failed (exit $headlessExit); see $log"
    }
    if (Select-String -LiteralPath $log -SimpleMatch 'REPORT SCRIPT ERROR:' -Quiet) {
        throw "Ghidra reported a script error; see $log"
    }
    $passPattern = 'CheckWolfBootImport\.java> PASS: wolfBoot synthetic fixture layout and payload(\s+\(GhidraScript\))?\s*$'
    if (-not (Select-String -LiteralPath $log -Pattern $passPattern -CaseSensitive -Quiet)) {
        throw "wolfBoot regression PASS message missing; see $log"
    }
    Write-Host 'PASS: headless wolfBoot import regression'
    Write-Host "Log: $log"
} finally {
    Pop-Location
}
