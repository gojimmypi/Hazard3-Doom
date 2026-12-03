# ghidra-environment.ps1
#
# Shared native Ghidra and JDK discovery for PowerShell tools.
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

# Dot-source this file from a PowerShell entry point. Never execute config values.
$script:GhidraDefaultsFile = Join-Path $PSScriptRoot 'ghidra-defaults.conf'

function Get-GhidraDefaults {
    $defaults = @{}
    foreach ($line in (Get-Content -LiteralPath $script:GhidraDefaultsFile)) {
        if ($line -match '^\s*(#|$)') { continue }
        if ($line -cnotmatch '^([a-z][a-z0-9.]+)=(.+)$') { throw "Invalid defaults line: $line" }
        $key = $Matches[1]; $value = $Matches[2]
        if ($key -notin @('default.version', 'release', 'windows.root', 'linux.root',
            'gradle.nativeaccess.minimumjdk', 'gradle.nativeaccess.modules') -and $key -notlike 'jdk.*') {
            throw "Unknown defaults key: $key"
        }
        if ($defaults.ContainsKey($key)) { throw "Duplicate defaults key: $key" }
        $defaults[$key] = $value
    }
    foreach ($key in @('default.version', 'release', 'windows.root', 'linux.root')) {
        if (-not $defaults[$key]) { throw "Missing defaults key: $key" }
    }
    return $defaults
}

function Resolve-GhidraInstallDir([string]$InstallDir) {
    if ([string]::IsNullOrWhiteSpace($InstallDir)) { $InstallDir = $env:GHIDRA_INSTALL_DIR }
    if ([string]::IsNullOrWhiteSpace($InstallDir)) {
        $defaults = Get-GhidraDefaults
        $InstallDir = Join-Path $defaults['windows.root'] ('ghidra_{0}_{1}' -f $defaults['default.version'], $defaults['release'])
    }
    if (-not (Test-Path -LiteralPath $InstallDir -PathType Container)) {
        throw "Ghidra installation directory not found: $InstallDir (use -GhidraInstallDir or GHIDRA_INSTALL_DIR)"
    }
    return (Resolve-Path -LiteralPath $InstallDir).ProviderPath
}

function Test-MatchingJdk([string]$HomeDir, [int]$Major) {
    if ([string]::IsNullOrWhiteSpace($HomeDir)) { return $false }
    $javaExe = Join-Path $HomeDir 'bin/java.exe'
    $javacExe = Join-Path $HomeDir 'bin/javac.exe'
    if (-not (Test-Path -LiteralPath $javaExe -PathType Leaf) -or
        -not (Test-Path -LiteralPath $javacExe -PathType Leaf)) { return $false }
    # Windows PowerShell may treat native stderr as an error record.
    $ErrorActionPreference = 'Continue'
    $javaVersion = (& $javaExe -version 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0) { return $false }
    $javacVersion = (& $javacExe -version 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0) { return $false }
    return ($javaVersion -match ('version "' + $major + '[.+"-]') -and
        $javacVersion -match ('(?m)^javac ' + $major + '([.+-]|\s|$)'))
}

function Resolve-GhidraEnvironment([string]$InstallDir, [string]$JavaHome) {
    $defaults = Get-GhidraDefaults
    $InstallDir = Resolve-GhidraInstallDir $InstallDir
    $properties = Join-Path $InstallDir 'Ghidra/application.properties'
    if (-not (Test-Path -LiteralPath (Join-Path $InstallDir 'support/buildExtension.gradle') -PathType Leaf) -or
        -not (Test-Path -LiteralPath $properties -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $InstallDir 'support/analyzeHeadless.bat') -PathType Leaf)) {
        throw 'Use an extracted native Windows Ghidra installation.'
    }
    $version = $null
    foreach ($line in (Get-Content -LiteralPath $properties)) {
        if ($line -match '^application\.version\s*=\s*(\S+)\s*$') { $version = $Matches[1] }
    }
    if ($version -notmatch '^([0-9]+\.[0-9]+)(\.[0-9]+)*$') { throw "Invalid Ghidra version: $version" }
    $family = $Matches[1]
    $major = $defaults["jdk.$family"]
    if ($major -notmatch '^[0-9]+$') { throw "Unsupported Ghidra version: $version (no JDK mapping in $script:GhidraDefaultsFile)" }

    if (-not [string]::IsNullOrWhiteSpace($JavaHome)) {
        if (-not (Test-MatchingJdk $JavaHome $major)) { throw "-JavaHome must point to a Windows JDK $major`: $JavaHome" }
    } else {
        $candidates = @($env:JAVA_HOME)
        $pathJavac = Get-Command javac.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($pathJavac) { $candidates += Split-Path -Parent (Split-Path -Parent $pathJavac.Source) }
        foreach ($vendor in @('Microsoft', 'Eclipse Adoptium', 'Java')) {
            $vendorDir = Join-Path $env:ProgramFiles $vendor
            if (Test-Path -LiteralPath $vendorDir -PathType Container) {
                $candidates += @(Get-ChildItem -LiteralPath $vendorDir -Directory -Filter "jdk-$major*" |
                    Sort-Object Name -Descending | ForEach-Object { $_.FullName })
            }
        }
        foreach ($candidate in $candidates) {
            if (Test-MatchingJdk $candidate $major) { $JavaHome = $candidate; break }
        }
        if (-not $JavaHome) { throw "No Windows JDK $major found. Specify -JavaHome or install the matching JDK." }
        if ($env:JAVA_HOME -and $JavaHome -ne $env:JAVA_HOME) {
            Write-Warning "Using matching JDK instead of JAVA_HOME=$env:JAVA_HOME"
        }
    }
    return [PSCustomObject]@{
        InstallDir = $InstallDir
        Version = $version
        JavaMajor = [int]$major
        JavaHome = (Resolve-Path -LiteralPath $JavaHome).ProviderPath
    }
}

# Scope native access to the Gradle launcher. Restore even when Gradle fails.
function Invoke-GhidraGradle {
    param(
        [Parameter(Mandatory=$true)][int]$JavaMajor,
        [Parameter(Mandatory=$true)][string]$Wrapper,
        [Parameter(Mandatory=$true)][string[]]$GradleArguments
    )
    $defaults = Get-GhidraDefaults
    $minimum = $defaults['gradle.nativeaccess.minimumjdk']
    $modules = $defaults['gradle.nativeaccess.modules']
    if ($minimum -notmatch '^[1-9][0-9]{1,2}$' -or [int]$minimum -lt 24) {
        throw 'gradle.nativeaccess.minimumjdk must be an integer >= 24'
    }
    if ($modules -cnotin @('ALL-UNNAMED', 'none')) {
        throw 'gradle.nativeaccess.modules must be ALL-UNNAMED or none'
    }
    if ($JavaMajor -lt 10 -or $JavaMajor -gt 999) { throw 'Invalid Gradle JDK major' }
    $previousGradleOpts = $env:GRADLE_OPTS
    try {
        if ($JavaMajor -ge [int]$minimum -and $modules -ne 'none') {
            $flag = "--enable-native-access=$modules"
            if (" $previousGradleOpts " -cnotmatch '\s"?--enable-native-access(=|\s+)"?ALL-UNNAMED"?\s') {
                if ($previousGradleOpts) { $env:GRADLE_OPTS = "$previousGradleOpts $flag" }
                else { $env:GRADLE_OPTS = $flag }
            }
            Write-Host "Gradle native access: $modules (JDK $JavaMajor; build launcher only)"
        }
        & $Wrapper @GradleArguments
        if ($LASTEXITCODE -ne 0) { throw "Gradle build failed (exit $LASTEXITCODE)" }
    } finally {
        $env:GRADLE_OPTS = $previousGradleOpts
    }
}
