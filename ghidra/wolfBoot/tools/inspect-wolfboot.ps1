# inspect-wolfboot.ps1
#
# Inspect a wolfBoot firmware image using the standalone Java CLI.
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
$cliArgs = @($args)

function Show-Usage {
    Write-Output @'
Usage: inspect-wolfboot.ps1 IMAGE [CLI OPTIONS]

Inspect a wolfBoot firmware image using WolfBootInspect.

Examples:
  .\tools\inspect-wolfboot.ps1 sample_v1_signed.bin
  .\tools\inspect-wolfboot.ps1 sample_v1_signed.bin --header-size 256
  .\tools\inspect-wolfboot.ps1 sample_v1_signed.bin --header-size 256 --extract sample.bin
  .\tools\inspect-wolfboot.ps1 sample_v1_signed.bin --header-size 256 --verify-signature public.bin

Encrypted input (explicit mode, key/IV file, header size, new signed plaintext output):
  IMAGE --header-size 256 --decrypt aes256 --decrypt-key KEY_FILE --decrypted-image NEW_FILE
  Add --verify-signature PUBLIC_KEY to require signature verification before export.
  --decrypt auto selects only a unique supported raw key/IV size.
  --ghidra-config FILE reads the same properties as the 12.2 loader.
  --use-profile-paths explicitly approves file paths in the selected profile.
  With a profile, mode and header may be omitted; explicit path arguments override.

Additional arguments are passed directly to WolfBootInspect.
Explicit relative paths are resolved from the caller's directory. Profile paths
are resolved from the companion file's directory.
If the parser has not been built, tools/test-parser.ps1 is run first.
'@
}

if ($cliArgs.Count -eq 0) {
    Show-Usage
    exit 2
}

if ($cliArgs[0] -in @('-h', '--help')) {
    Show-Usage
    exit 0
}

foreach ($arg in $cliArgs) {
    if ([string]::IsNullOrEmpty($arg)) {
        throw 'Empty argument. Check that all filename variables are initialized.'
    }
}

if (-not (Test-Path -LiteralPath $cliArgs[0] -PathType Leaf)) {
    throw "Cannot find image: $($cliArgs[0])"
}

if (-not (Get-Command java -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Java is not available on PATH. Install JDK 21 or newer.'
}

$root = Split-Path -Parent $PSScriptRoot
$parserClasses = Join-Path $root 'build/parser-classes'
$mainClass = Join-Path $parserClasses 'wolfboot/cli/WolfBootInspect.class'

if (-not (Test-Path -LiteralPath $mainClass -PathType Leaf)) {
    if (-not (Get-Command javac -CommandType Application -ErrorAction SilentlyContinue)) {
        throw 'javac is not available on PATH. Install JDK 21 or newer.'
    }

    Write-Host 'Building and testing the wolfBoot parser...'
    & (Join-Path $PSScriptRoot 'test-parser.ps1')

    if (-not (Test-Path -LiteralPath $mainClass -PathType Leaf)) {
        throw "Parser class was not generated: $mainClass"
    }
}

& java -cp $parserClasses wolfboot.cli.WolfBootInspect @cliArgs
exit $LASTEXITCODE
