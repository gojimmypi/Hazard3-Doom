# extension-status.ps1
#
# Inspect an installed extension without modifying Ghidra.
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
    [string]$GhidraInstallDir,
    [string]$ExtensionDir,
    [string]$Archive,
    [switch]$RequireInstalled
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'ghidra-environment.ps1')
$GhidraInstallDir = Resolve-GhidraInstallDir $GhidraInstallDir

function Report-InstallProblem([string]$Message) {
    $guidance = 'Use File > Install Extensions to install/enable the current ZIP, then exit Ghidra completely and restart. For a custom settings directory, pass -ExtensionDir with the actual ghidra-wolfboot directory (Help > Runtime Information > Application Layout > Settings Directory).'
    if ($RequireInstalled) {
        throw "$Message`n$guidance"
    }
    Write-Warning "$Message`n$guidance"
}

# Check only the selected Ghidra release, not arbitrary older installations.
# Ghidra supports custom settings locations; -ExtensionDir handles those.
$version = $null
$release = $null
$properties = Join-Path $GhidraInstallDir 'Ghidra/application.properties'
if (Test-Path -LiteralPath $properties -PathType Leaf) {
    foreach ($line in (Get-Content -LiteralPath $properties)) {
        if ($line -match '^application\.version\s*=\s*(\S+)\s*$') { $version = $Matches[1] }
        if ($line -match '^application\.release\.name\s*=\s*(\S+)\s*$') { $release = $Matches[1].ToUpperInvariant() }
    }
}
$candidates = @()
if ($ExtensionDir) {
    $candidates += $ExtensionDir
} else {
    $candidates += Join-Path $GhidraInstallDir 'Ghidra/Extensions/ghidra-wolfboot'
    if ($version -and $release) {
        foreach ($settingsRoot in @($env:APPDATA, $env:XDG_CONFIG_HOME)) {
            if ($settingsRoot) {
                $candidates += Join-Path $settingsRoot "ghidra/ghidra_${version}_${release}/Extensions/ghidra-wolfboot"
            }
        }
    }
}
$candidates = @($candidates | Select-Object -Unique)
Write-Host 'Checking extension installation (read-only):'
foreach ($candidate in $candidates) { Write-Host "  $candidate" }
$installed = @($candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Container })
if ($installed.Count -ne 1) {
    Report-InstallProblem "Expected one extension directory; found $($installed.Count). If multiple copies exist, remove the unwanted copy using the documented uninstall procedure."
    return
}
$installedDir = (Resolve-Path -LiteralPath $installed[0]).ProviderPath
$required = @('Module.manifest', 'extension.properties', 'lib/ghidra-wolfboot.jar',
              'ghidra_scripts/CheckWolfBootImport.java', 'ghidra_scripts/CheckWolfBootArchitecture.java',
              'ghidra_scripts/CheckWolfBootInspector.java')
foreach ($file in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $installedDir $file) -PathType Leaf)) {
        Report-InstallProblem "Incomplete, disabled or outdated extension: missing $file in $installedDir."
        return
    }
}

# Prefer an explicitly selected archive; otherwise choose the latest dated
# archive for the exact Ghidra version/release. The installed hashes must match.
if (-not $Archive) {
    $dist = Join-Path $root 'dist'
    if ($version -and $release -and (Test-Path -LiteralPath $dist -PathType Container)) {
        $pattern = '^ghidra_' + [regex]::Escape("${version}_${release}_") + '[0-9]{8}_ghidra-wolfboot\.zip$'
        $archives = @(Get-ChildItem -LiteralPath $dist -File |
            Where-Object { $_.Name -match $pattern } | Sort-Object Name -Descending)
        if ($archives.Count -gt 0) {
            $Archive = $archives[0].FullName
            Write-Host "Selected latest dated local archive for Ghidra ${version}_${release}: $($archives[0].Name)"
        }
    }
}
if ($Archive) {
    if (-not (Test-Path -LiteralPath $Archive -PathType Leaf)) { throw "Extension ZIP not found: $Archive" }
    $Archive = (Resolve-Path -LiteralPath $Archive).ProviderPath
    Write-Host "Comparing installed files with: $Archive"
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($Archive)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        foreach ($file in $required) {
            $entry = $zip.GetEntry("ghidra-wolfboot/$file")
            if ($null -eq $entry) { throw "Invalid extension ZIP: missing ghidra-wolfboot/$file" }
            $stream = $entry.Open()
            try {
                $expected = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '')
            } finally { $stream.Dispose() }
            $actual = (Get-FileHash -LiteralPath (Join-Path $installedDir $file) -Algorithm SHA256).Hash
            if ($actual -ne $expected) {
                Report-InstallProblem "Installed file differs from the selected ZIP: $file."
                return
            }
        }
    } finally {
        $sha.Dispose()
        $zip.Dispose()
    }
    Write-Host 'PASS: installed loader JAR, manifest, properties and regression scripts match the selected ZIP.'
} else {
    Write-Warning 'No local extension ZIP for the selected Ghidra version/release. Comparing regression scripts with source only; the installed JAR build is not verified. Specify -Archive (or -ExtensionArchive for test-headless.ps1) to verify the build.'
    foreach ($file in ($required | Where-Object { $_ -like 'ghidra_scripts/*' })) {
        $source = Join-Path $root $file
        if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing source script: $source" }
        if ((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath (Join-Path $installedDir $file)).Hash) {
            Report-InstallProblem "Installed regression script differs from source: $file."
            return
        }
    }
    Write-Host 'PASS: required extension files are present and regression scripts match source.'
}
Write-Host "Extension directory: $installedDir"
Write-Host 'File checks do not prove Ghidra has loaded the extension; run the headless regression next.'
