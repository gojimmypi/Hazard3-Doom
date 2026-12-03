# test-gradle-native-access.ps1
#
# Regression-test scoped Gradle native-access authorization.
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
. (Join-Path $PSScriptRoot 'ghidra-environment.ps1')
$previousGradleOpts = $env:GRADLE_OPTS
$previousExitCode = $global:LASTEXITCODE
$previousDefaultsFile = $script:GhidraDefaultsFile
$temporaryConfig = [System.IO.Path]::GetTempFileName()
$flag = '--enable-native-access=ALL-UNNAMED'

# Stub the launcher, not Java. Record its actual arguments and environment.
function Invoke-MockGradle {
    $script:observed = $env:GRADLE_OPTS
    if (($args -join ' ') -cne 'clean check') { throw 'Incorrect Gradle arguments' }
    $global:LASTEXITCODE = $script:mockExitCode
}
function Test-GradleOptions([int]$Major, [string]$Expected) {
    $before = $env:GRADLE_OPTS
    $script:mockExitCode = 0
    Invoke-GhidraGradle -JavaMajor $Major -Wrapper 'Invoke-MockGradle' -GradleArguments @('clean', 'check')
    if ([string]$script:observed -cne $Expected) { throw "Unexpected launcher options: $script:observed" }
    if ([string]$env:GRADLE_OPTS -cne [string]$before) { throw 'GRADLE_OPTS leaked' }
}
try {
    $env:GRADLE_OPTS = $null
    Test-GradleOptions 21 ''
    Test-GradleOptions 23 ''
    Test-GradleOptions 24 $flag
    Test-GradleOptions 25 $flag
    $env:GRADLE_OPTS = '-Xmx512m -Dexample=value'
    Test-GradleOptions 25 "$env:GRADLE_OPTS $flag"
    foreach ($options in @($flag, '--enable-native-access ALL-UNNAMED', ('"' + $flag + '" -Xmx512m'))) {
        $env:GRADLE_OPTS = $options
        Test-GradleOptions 25 $options
    }
    $env:GRADLE_OPTS = '-Xmx512m'
    $script:mockExitCode = 7
    $failed = $false
    try {
        Invoke-GhidraGradle -JavaMajor 25 -Wrapper 'Invoke-MockGradle' -GradleArguments @('clean', 'check')
    } catch {
        if ($_.Exception.Message -notmatch 'Gradle build failed \(exit 7\)') { throw }
        $failed = $true
    }
    if (-not $failed -or $env:GRADLE_OPTS -cne '-Xmx512m') { throw 'Failure handling or restoration failed' }
    $originalConfig = Get-Content -LiteralPath $previousDefaultsFile -Raw
    $script:GhidraDefaultsFile = $temporaryConfig
    Set-Content -LiteralPath $temporaryConfig -Value ($originalConfig.Replace('gradle.nativeaccess.modules=ALL-UNNAMED', 'gradle.nativeaccess.modules=none')) -Encoding Ascii
    Test-GradleOptions 25 $env:GRADLE_OPTS
    Set-Content -LiteralPath $temporaryConfig -Value ($originalConfig.Replace('gradle.nativeaccess.minimumjdk=24', 'gradle.nativeaccess.minimumjdk=26')) -Encoding Ascii
    Test-GradleOptions 25 $env:GRADLE_OPTS
    Test-GradleOptions 26 "$env:GRADLE_OPTS $flag"
    foreach ($invalid in @($originalConfig.Replace('gradle.nativeaccess.minimumjdk=24', 'gradle.nativeaccess.minimumjdk=bad'), $originalConfig.Replace('gradle.nativeaccess.modules=ALL-UNNAMED', 'gradle.nativeaccess.modules=invalid option'))) {
        Set-Content -LiteralPath $temporaryConfig -Value $invalid -Encoding Ascii
        $failed = $false
        try {
            Test-GradleOptions 25 $env:GRADLE_OPTS
        } catch {
            if ($_.Exception.Message -notmatch '^gradle\.nativeaccess\.') { throw }
            $failed = $true
        }
        if (-not $failed) { throw 'Invalid policy accepted' }
    }
    Write-Host 'PASS: Gradle native-access policy, existing options, scope and failure handling (mock launcher).'
} finally {
    $script:GhidraDefaultsFile = $previousDefaultsFile
    Remove-Item -LiteralPath $temporaryConfig -Force
    $env:GRADLE_OPTS = $previousGradleOpts
    $global:LASTEXITCODE = $previousExitCode
}
