# rebuild.ps1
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

# Examples:
#
# From any working directory:
#   C:\workspace\Hazard3-Doom\ghidra\wolfBoot\tools\rebuild.ps1
#
# Explicitly specify the the installation paths:
#   .\tools\rebuild.ps1 `
#       -GhidraInstallDir 'C:\tools\ghidra_12.2_PUBLIC' `
#       -JavaHome 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
#

# Rebuild, test and package the extension. Do not modify installed extensions.
[CmdletBinding()]
param(
    [string]$GhidraInstallDir,
    [string]$ExtensionDir,
    [string]$JavaHome
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'ghidra-environment.ps1')
$resolved = Resolve-GhidraEnvironment $GhidraInstallDir $JavaHome
$GhidraInstallDir = $resolved.InstallDir
$JavaHome = $resolved.JavaHome
$version = $resolved.Version

$previousInstallDir = $env:GHIDRA_INSTALL_DIR
$previousJavaHome = $env:JAVA_HOME
$previousPath = $env:Path
Push-Location -LiteralPath $root
try {
    $env:GHIDRA_INSTALL_DIR = $GhidraInstallDir
    $env:JAVA_HOME = $JavaHome
    $env:Path = "$(Join-Path $JavaHome 'bin');$previousPath"
    Write-Host "JAVA_HOME: $JavaHome"
    Write-Host "Extension source: $root"
    Write-Host "Ghidra installation: $GhidraInstallDir"
    Write-Host 'Running clean build, parser regression tests and extension packaging.'
    Write-Host 'Gradle clean removes generated build outputs; installed extensions and projects are not modified.'
    $buildStartedUtc = [DateTime]::UtcNow
    # The distribution ZIP can survive clean; force packaging for the freshness check.
    Invoke-GhidraGradle -JavaMajor $resolved.JavaMajor -Wrapper '.\gradlew.bat' `
        -GradleArguments @('--no-daemon', 'clean', 'check', 'buildExtension', '--rerun')

    # Select only an archive produced by this build, not an older distribution.
    $archives = @(Get-ChildItem -LiteralPath dist -File -Filter "ghidra_${version}_*_ghidra-wolfboot.zip" |
        Where-Object { $_.LastWriteTimeUtc -ge $buildStartedUtc })
    if ($archives.Count -ne 1) {
        throw "Expected one freshly built extension ZIP; found $($archives.Count). Review dist and the Gradle output."
    }
    $archive = $archives[0]

    Write-Host 'Compiling the standalone inspector and generating the synthetic test fixture.'
    & .\tools\test-parser.ps1 -FixtureDir build/fixtures

    $fixture = 'build/fixtures/synthetic-wolfboot.bin'
    $payload = 'build/fixtures/synthetic-payload.bin'
    $extracted = 'build/fixtures/extracted.bin'
    & java -cp build/parser-classes wolfboot.cli.WolfBootInspect $fixture --header-size 256 --extract $extracted
    if ($LASTEXITCODE -ne 0) { throw "Fixture inspection or extraction failed (exit $LASTEXITCODE)" }
    $originalHash = (Get-FileHash -LiteralPath $payload -Algorithm SHA256).Hash
    $extractedHash = (Get-FileHash -LiteralPath $extracted -Algorithm SHA256).Hash
    if ($originalHash -ne $extractedHash -or (Get-Item -LiteralPath $payload).Length -ne (Get-Item -LiteralPath $extracted).Length) {
        throw 'Extracted payload does not match the original fixture payload.'
    }

    Write-Host 'PASS: extracted payload matches the original (SHA-256 and size).'
    Write-Host "Installable ZIP: $($archive.FullName)"
    Write-Host "ZIP SHA-256: $((Get-FileHash -LiteralPath $archive.FullName -Algorithm SHA256).Hash)"
    Write-Host "Synthetic fixture: $(Join-Path $root $fixture)"
    Write-Host 'PASS: build and standalone tests. No installed extensions were modified.'
    & .\tools\extension-status.ps1 -GhidraInstallDir $GhidraInstallDir -ExtensionDir $ExtensionDir -Archive $archive.FullName
    Write-Host 'Next: install the ZIP if necessary, restart Ghidra, and run tools/test-headless.ps1.'
} finally {
    Pop-Location
    $env:GHIDRA_INSTALL_DIR = $previousInstallDir
    $env:JAVA_HOME = $previousJavaHome
    $env:Path = $previousPath
}
