# test-headless.ps1
#
# Run synthetic and signed firmware import regressions in native Windows Ghidra.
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
    [string]$SignedFixtureDir,
    [string]$ExtensionDir,
    [string]$ExtensionArchive,
    [switch]$ShowOutput,
    [string]$JavaHome
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'ghidra-environment.ps1')
$resolved = Resolve-GhidraEnvironment $GhidraInstallDir $JavaHome
$GhidraInstallDir = $resolved.InstallDir
$JavaHome = $resolved.JavaHome
$version = $resolved.Version
$analyzer = Join-Path $GhidraInstallDir 'support/analyzeHeadless.bat'

if ($SignedFixtureDir) {
    $SignedFixtureDir = (Resolve-Path -LiteralPath $SignedFixtureDir).ProviderPath
    foreach ($name in @('arm-cortex', 'x86-64', 'powerpc-be')) {
        $requiredFixture = Join-Path $SignedFixtureDir "$name-payload_v1_signed.bin"
        if (-not (Test-Path -LiteralPath $requiredFixture -PathType Leaf)) { throw "Missing signed fixture: $requiredFixture" }
    }
}

& (Join-Path $PSScriptRoot 'extension-status.ps1') -GhidraInstallDir $GhidraInstallDir -ExtensionDir $ExtensionDir -Archive $ExtensionArchive -RequireInstalled

function Invoke-HeadlessCheck {
    param([string]$Name, [string[]]$HeadlessArguments, [string]$Log, [string]$PassPattern)
    Write-Host "Running: $Name"
    Write-Host "Log: $Log"
    # In Windows PowerShell 5.1, native stderr is represented as ErrorRecord
    # objects. Convert it to text and check the actual native exit code.
    $previousPreference = $ErrorActionPreference
    $writer = [System.IO.StreamWriter]::new($Log, $false, [System.Text.UTF8Encoding]::new($false))
    try {
        $ErrorActionPreference = 'Continue'
        # PowerShell 7.3+ may promote native nonzero exits to PowerShell errors.
        $PSNativeCommandUseErrorActionPreference = $false
        & $analyzer @HeadlessArguments 2>&1 | ForEach-Object {
            $line = $_.ToString()
            try { $writer.WriteLine($line) } catch { throw }
            if ($ShowOutput) { Write-Host $line }
        }
        $exitCode = $LASTEXITCODE
    } finally {
        $writer.Dispose()
        $ErrorActionPreference = $previousPreference
    }
    $reason = $null
    if (Select-String -LiteralPath $Log -SimpleMatch 'Invalid loader name specified: WolfBootLoader' -Quiet) {
        $reason = 'Ghidra cannot discover WolfBootLoader. Install/enable the current ZIP and restart Ghidra; check the actual Settings Directory and class-loading diagnostics.'
    } elseif ($exitCode -ne 0) {
        $reason = "Ghidra headless exited with code $exitCode."
    } elseif (Select-String -LiteralPath $Log -SimpleMatch 'REPORT SCRIPT ERROR:' -Quiet) {
        $reason = 'Ghidra reported a script error.'
    } elseif (-not (Select-String -LiteralPath $Log -Pattern $PassPattern -CaseSensitive -Quiet)) {
        $reason = 'Expected regression PASS message missing.'
    }
    if (-not $reason -and $HeadlessArguments -ccontains 'CheckWolfBootInspector.java') {
        $inspectorPattern = 'CheckWolfBootInspector\.java> PASS: wolfBoot inspector snapshot, security metadata and address mappings(\s+\(GhidraScript\))?\s*$'
        if (-not (Select-String -LiteralPath $Log -Pattern $inspectorPattern -CaseSensitive -Quiet)) {
            $reason = 'Expected inspector regression PASS message missing.'
        } else {
            Write-Host "PASS: wolfBoot inspector snapshot ($Name)"
        }
    }
    if ($reason) {
        if (-not $ShowOutput) { Get-Content -LiteralPath $Log -Tail 20 | ForEach-Object { Write-Host $_ } }
        throw "FAIL: $Name. $reason Log: $Log"
    }
}

$previousInstallDir = $env:GHIDRA_INSTALL_DIR
$previousJavaHome = $env:JAVA_HOME
$previousPath = $env:Path
Push-Location -LiteralPath $root
try {
    $env:GHIDRA_INSTALL_DIR = $GhidraInstallDir
    $env:JAVA_HOME = $JavaHome
    $env:Path = "$(Join-Path $JavaHome 'bin');$previousPath"
    Write-Host "Ghidra installation: $GhidraInstallDir ($version)"
    Write-Host "JAVA_HOME: $JavaHome"
    # Compile the parser afresh and generate a separate fixture for this run.
    $run = Join-Path $root ('build/headless/run-{0}-{1}' -f (Get-Date -Format 'yyyyMMdd-HHmmss'), [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $run | Out-Null
    Write-Host "Headless run directory: $run"
    & .\tools\test-parser.ps1 -FixtureDir $run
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
        '-postScript', 'CheckWolfBootImport.java',
        '-postScript', 'CheckWolfBootInspector.java', 'MISMATCH', 'NOT CHECKED', 'plaintext'
    )
    $passPattern = 'CheckWolfBootImport\.java> PASS: wolfBoot synthetic fixture layout and payload(\s+\(GhidraScript\))?\s*$'
    Invoke-HeadlessCheck -Name 'synthetic RISC-V smoke test' -HeadlessArguments $headlessArgs -Log $log -PassPattern $passPattern
    Write-Host 'PASS: headless wolfBoot import regression'

    $unsupportedArgs = @(
        $run, 'wolfboot-unsupported',
        '-import', (Join-Path $run 'unsupported-sha384.bin'),
        '-loader', 'WolfBootLoader',
        '-processor', 'RISCV:LE:32:default',
        '-cspec', 'gcc',
        '-loader-headerSize', '256',
        '-loader-payloadAddress', '0x10000',
        '-loader-entryAddress', '0x10000',
        '-loader-executable', 'true',
        '-noanalysis', '-deleteProject',
        '-postScript', 'CheckWolfBootImport.java', 'unsupported',
        '-postScript', 'CheckWolfBootInspector.java', 'UNSUPPORTED', 'NOT CHECKED', 'plaintext'
    )
    $passPattern = 'CheckWolfBootImport\.java> PASS: wolfBoot unsupported digest has no coverage colors(\s+\(GhidraScript\))?\s*$'
    Invoke-HeadlessCheck -Name 'unsupported SHA-384' -HeadlessArguments $unsupportedArgs -Log (Join-Path $run 'unsupported-sha384.log') -PassPattern $passPattern
    Write-Host 'PASS: wolfBoot unsupported digest has no coverage colors'

    function Invoke-ArchitectureImport {
        param([string]$Name, [string]$Fixture, [string]$Language,
              [string]$Compiler, [string]$Base, [string]$Payload, [string]$FirstLength,
              [string]$PublicKey, [string]$Authenticity, [string]$Fingerprint)
        if (-not (Test-Path -LiteralPath $Fixture -PathType Leaf)) {
            throw "Missing fixture: $Fixture"
        }
        $archLog = Join-Path $run "$Name.log"
        $loaderOptions = @()
        $scriptOptions = @()
        if ($PublicKey) {
            $loaderOptions = @('-loader-publicKey', $PublicKey)
            $scriptOptions = @($Authenticity, $Fingerprint)
        }
        $integrity = 'MATCH'
        $expectedAuthenticity = 'NOT CHECKED'
        if ($Fixture.EndsWith('-synthetic.bin', [StringComparison]::Ordinal)) { $integrity = 'MISMATCH' }
        if ($PublicKey) {
            $expectedAuthenticity = $Authenticity
            if ($Authenticity -eq 'INTEGRITY_FAILED') { $integrity = 'MISMATCH' }
        }
        $arguments = @(
            $run, "wolfboot-$Name", '-import', $Fixture,
            '-loader', 'WolfBootLoader', '-processor', $Language, '-cspec', $Compiler,
            '-loader-headerSize', '256', '-loader-payloadAddress', $Base,
            '-loader-entryAddress', $Base, '-loader-executable', 'true'
        ) + $loaderOptions + @(
            '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java',
            $Fixture, $Language, $Base, $Payload, $FirstLength
        ) + $scriptOptions + @(
            '-postScript', 'CheckWolfBootInspector.java', $integrity, $expectedAuthenticity, 'plaintext'
        )
        $passPattern = 'CheckWolfBootArchitecture\.java> PASS: wolfBoot architecture import ' + [regex]::Escape($Language) + '(\s+\(GhidraScript\))?\s*$'
        if ($PublicKey) {
            $passPattern = 'CheckWolfBootArchitecture\.java> PASS: wolfBoot signature import ' + [regex]::Escape($Authenticity) + '(\s+\(GhidraScript\))?\s*$'
        }
        Invoke-HeadlessCheck -Name $Name -HeadlessArguments $arguments -Log $archLog -PassPattern $passPattern
        if ($PublicKey) {
            Write-Host "PASS: wolfBoot signature import $Authenticity"
        } else {
            Write-Host "PASS: wolfBoot architecture import $Language"
        }
    }

    function Get-ArchitectureFixture([string]$Name) {
        if ($SignedFixtureDir) {
            return Join-Path $SignedFixtureDir "$Name-payload_v1_signed.bin"
        }
        return Join-Path $run "$Name-synthetic.bin"
    }

    Invoke-ArchitectureImport 'riscv32-signed' (Join-Path $root 'src/test/fixtures/riscv32-signed.bin') `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4'
    Invoke-ArchitectureImport 'arm-cortex' (Get-ArchitectureFixture 'arm-cortex') `
        'ARM:LE:32:Cortex' 'default' '0x10000' '00bffee7' '2'
    Invoke-ArchitectureImport 'x86-64' (Get-ArchitectureFixture 'x86-64') `
        'x86:LE:64:default' 'gcc' '0x100010000' '90ebfe' '1'
    Invoke-ArchitectureImport 'powerpc-be' (Get-ArchitectureFixture 'powerpc-be') `
        'PowerPC:BE:32:default' 'default' '0x10000' '6000000048000000' '4'
    Write-Host 'PASS: all wolfBoot architecture import regressions'

    $signatureImage = Join-Path $root 'src/test/fixtures/ed25519-openssl-signed.bin'
    $publicKey = Join-Path $root 'src/test/fixtures/ed25519-test-public.bin'
    $keyHash = 'f090a40cb2fe1937d1d9e7d479d9520a39937c5a0098abef04f858dd7fe67d0e'
    $wrongHash = '21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9'
    Invoke-ArchitectureImport 'ed25519-verified' $signatureImage `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4' $publicKey 'VERIFIED' $keyHash
    Invoke-ArchitectureImport 'ed25519-wrong-key' $signatureImage `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4' `
        (Join-Path $run 'ed25519-wrong-public.bin') 'KEY_MISMATCH' $wrongHash
    Invoke-ArchitectureImport 'ed25519-corrupt-signature' (Join-Path $run 'ed25519-corrupt-signature.bin') `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4' $publicKey 'INVALID_SIGNATURE' $keyHash
    Invoke-ArchitectureImport 'ed25519-tampered-payload' (Join-Path $run 'ed25519-tampered-payload.bin') `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130010006f000000' '4' $publicKey 'INTEGRITY_FAILED' 'none'
    Invoke-ArchitectureImport 'riscv32-upstream-verified' (Join-Path $root 'src/test/fixtures/riscv32-signed.bin') `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4' `
        (Join-Path $root 'src/test/fixtures/riscv32-signed-public.bin') 'VERIFIED' `
        '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e'
    Write-Host 'PASS: all wolfBoot signature import regressions'
    # AES-256 vector exercises encrypted header, payload and final FF padding.
    $fixtureDir = Join-Path $root 'src/test/fixtures'
    $decrypted = Join-Path $run 'riscv32-decrypted.bin'
    $upstreamPublic = Join-Path $fixtureDir 'riscv32-signed-public.bin'
    & java -cp build/parser-classes wolfboot.cli.WolfBootInspect `
        (Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin') --header-size 256 `
        --decrypt aes256 --decrypt-key (Join-Path $fixtureDir 'aes256-test-key.bin') `
        --decrypted-image $decrypted --verify-signature $upstreamPublic
    if ($LASTEXITCODE -ne 0) { throw 'Encrypted firmware decryption failed.' }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $decrypted).Hash -ne `
        (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $fixtureDir 'riscv32-signed.bin')).Hash) {
        throw 'Decrypted signed image does not match the original fixture.'
    }
    Invoke-ArchitectureImport 'riscv32-decrypted' $decrypted `
        'RISCV:LE:32:default' 'gcc' '0x10000' '130000006f000000' '4' $upstreamPublic 'VERIFIED' `
        '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e'
    Write-Host 'PASS: encrypted firmware decryption and Ghidra import'
    # Manual and negative tests use an unconfigured copy.
    $manualAes = Join-Path $run 'manual-aes256.bin'
    Copy-Item -LiteralPath (Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin') -Destination $manualAes
    # Import ciphertext directly, exercising the installed native loader.
    function Invoke-NativeEncryptedImport {
        param([string]$Name, [string]$Mode, [string]$Authenticity, [string]$ExportPath)
        $ciphertext = Join-Path $fixtureDir "riscv32-$Mode-encrypted.bin"
        if ($Mode -eq 'aes256') { $ciphertext = $manualAes }
        $fingerprint = 'none'
        $loaderOptions = @()
        if ($Authenticity -eq 'VERIFIED') {
            $loaderOptions += @('-loader-publicKey', $upstreamPublic)
            $fingerprint = '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e'
        }
        if ($ExportPath) { $loaderOptions += @('-loader-decryptedImage', $ExportPath) }
        $arguments = @(
            $run, "wolfboot-$Name", '-import', $ciphertext,
            '-loader', 'WolfBootEncryptedLoader', '-processor', 'RISCV:LE:32:default', '-cspec', 'gcc',
            '-loader-headerSize', '256', '-loader-payloadAddress', '0x10000',
            '-loader-entryAddress', '0x10000', '-loader-executable', 'true',
            '-loader-decryptMode', $Mode, '-loader-decryptKey', (Join-Path $fixtureDir "$Mode-test-key.bin")
        ) + $loaderOptions + @(
            '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java',
            (Join-Path $fixtureDir 'riscv32-signed.bin'), 'RISCV:LE:32:default', '0x10000',
            '130000006f000000', '4', $Authenticity, $fingerprint, $Mode, $ciphertext,
            '-postScript', 'CheckWolfBootInspector.java', 'MATCH', $Authenticity, 'encrypted'
        )
        $pattern = 'CheckWolfBootArchitecture\.java> PASS: wolfBoot native encrypted import ' +
            [regex]::Escape("$Mode $Authenticity") + '(\s+\(GhidraScript\))?\s*$'
        Invoke-HeadlessCheck -Name $Name -HeadlessArguments $arguments -Log (Join-Path $run "$Name.log") -PassPattern $pattern
        if ($ExportPath -and ((Get-FileHash -Algorithm SHA256 -LiteralPath $ExportPath).Hash -ne
            (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $fixtureDir 'riscv32-signed.bin')).Hash)) {
            throw 'Native plaintext export differs from original signed fixture.'
        }
        Write-Host "PASS: wolfBoot native encrypted import $Mode $Authenticity"
    }
    Invoke-NativeEncryptedImport 'native-chacha20' 'chacha20' 'VERIFIED' ''
    Invoke-NativeEncryptedImport 'native-aes128' 'aes128' 'VERIFIED' ''
    Invoke-NativeEncryptedImport 'native-aes256' 'aes256' 'VERIFIED' (Join-Path $run 'native-export.bin')
    Invoke-NativeEncryptedImport 'native-digest-only' 'aes256' 'NOT CHECKED' ''

    # Only Ghidra 12.2 enables companion defaults, auto cipher and remembered profiles.
    if ($version -match '^12\.2(\.|$)') {
        function Invoke-ProfileImport {
            param([string]$Name, [string]$Mode, [string]$Ciphertext, [string[]]$LoaderOptions = @())
            $selection = @('-loader', 'WolfBootEncryptedLoader', '-processor', 'RISCV:LE:32:default', '-cspec', 'gcc')
            $expectedCompiler = @()
            if ($Name -in @('profile-save', 'profile-recall', 'profile-paths')) {
                $selection = @()
                $expectedCompiler = @('gcc')
            }
            $keys = @('-loader-decryptKey', (Join-Path $fixtureDir "$Mode-test-key.bin"), '-loader-publicKey', $upstreamPublic)
            if ($Name -eq 'profile-paths') { $keys = @() }
            $arguments = @($run, "wolfboot-$Name", '-import', $Ciphertext) + $selection + $keys + $LoaderOptions + @(
                '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java',
                (Join-Path $fixtureDir 'riscv32-signed.bin'), 'RISCV:LE:32:default', '0x10000',
                '130000006f000000', '4', 'VERIFIED',
                '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e', $Mode, $Ciphertext
            ) + $expectedCompiler
            $pattern = 'CheckWolfBootArchitecture\.java> PASS: wolfBoot native encrypted import ' +
                [regex]::Escape("$Mode VERIFIED") + '(\s+\(GhidraScript\))?\s*$'
            Invoke-HeadlessCheck -Name $Name -HeadlessArguments $arguments -Log (Join-Path $run "$Name.log") -PassPattern $pattern
        }
        foreach ($mode in @('chacha20', 'aes128', 'aes256')) {
            $autoImage = Join-Path $fixtureDir "riscv32-$mode-encrypted.bin"
            if ($mode -eq 'aes256') { $autoImage = $manualAes }
            Invoke-ProfileImport -Name "auto-$mode" -Mode $mode -Ciphertext $autoImage -LoaderOptions @(
                '-loader-decryptMode', 'auto', '-loader-payloadAddress', '0x10000', '-loader-entryAddress', '0x10000', '-loader-executable', 'true')
        }
        $profileImage = Join-Path $run 'profile-aes256.bin'
        Copy-Item -LiteralPath (Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin') -Destination $profileImage
        Copy-Item -LiteralPath (Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties') -Destination "$profileImage.ghidra-wolfboot.properties"
        Copy-Item -LiteralPath (Join-Path $fixtureDir 'aes256-test-key.bin'), $upstreamPublic -Destination $run
        Add-Content -LiteralPath "$profileImage.ghidra-wolfboot.properties" -Value 'exportDecryptedImage=profile-export.bin' -Encoding ASCII
        $profileExport = Join-Path $run 'profile-export.bin'
        Invoke-ProfileImport -Name 'profile-paths' -Mode 'aes256' -Ciphertext $profileImage
        if ((Get-FileHash -LiteralPath $profileExport).Hash -ne (Get-FileHash -LiteralPath (Join-Path $fixtureDir 'riscv32-signed.bin')).Hash) {
            throw 'Companion plaintext export differs from original signed fixture.'
        }
        # Existing output must not be overwritten, even by identical plaintext.
        Set-Content -LiteralPath $profileExport -Value 'existing export sentinel' -Encoding ASCII
        $sentinelHash = (Get-FileHash -LiteralPath $profileExport).Hash
        $rejectedLog = Join-Path $run 'profile-existing-export.log'
        $previousPreference = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Continue'
            $PSNativeCommandUseErrorActionPreference = $false
            & $analyzer $run wolfboot-profile-existing-export -import $profileImage -noanalysis -deleteProject 2>&1 | ForEach-Object { $_.ToString() } | Set-Content -LiteralPath $rejectedLog -Encoding UTF8
        } finally { $ErrorActionPreference = $previousPreference }
        if (-not (Select-String -LiteralPath $rejectedLog -SimpleMatch 'Plaintext export requires a new file in an existing directory' -Quiet) -or
            (Select-String -LiteralPath $rejectedLog -Pattern 'REPORT: (Import succeeded|Save succeeded)' -Quiet) -or
            (-not (Test-Path -LiteralPath $profileExport -PathType Leaf)) -or
            ((Get-FileHash -LiteralPath $profileExport).Hash -ne $sentinelHash)) {
            throw 'Existing companion export destination was not safely rejected.'
        }
        Write-Host 'PASS: Ghidra 12.2 companion key and export paths (no approval; no overwrite)'
        $profileText = Get-Content -LiteralPath "$profileImage.ghidra-wolfboot.properties" | Where-Object { $_ -notmatch '^(trustedPublicKeyFile|symmetricKeyFile|exportDecryptedImage)=' }
        $profileText | Set-Content -LiteralPath "$profileImage.ghidra-wolfboot.properties" -Encoding ASCII
        Invoke-ProfileImport -Name 'profile-save' -Mode 'aes256' -Ciphertext $profileImage -LoaderOptions @('-loader-remember', 'true')
        Remove-Item -LiteralPath "$profileImage.ghidra-wolfboot.properties"
        Invoke-ProfileImport -Name 'profile-recall' -Mode 'aes256' -Ciphertext $profileImage -LoaderOptions @('-loader-remember', 'false')
        $plain = Join-Path $fixtureDir 'riscv32-signed.bin'
        $arguments = @($run, 'wolfboot-profile-plaintext', '-import', $plain,
            '-loader-publicKey', $upstreamPublic, '-noanalysis', '-deleteProject',
            '-postScript', 'CheckWolfBootArchitecture.java', $plain, 'RISCV:LE:32:default', '0x10000',
            '130000006f000000', '4', 'VERIFIED', '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e',
            '-postScript', 'CheckWolfBootArchitecture.java', 'discovery',
            (Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin'), $profileImage)
        Invoke-HeadlessCheck -Name 'profile-plaintext' -HeadlessArguments $arguments -Log (Join-Path $run 'profile-plaintext.log') -PassPattern 'CheckWolfBootArchitecture\.java> PASS: wolfBoot signature import VERIFIED(\s+\(GhidraScript\))?\s*$'
        if (-not (Select-String -LiteralPath (Join-Path $run 'profile-plaintext.log') -SimpleMatch 'PASS: wolfBoot configured loader discovery, fallback and manual override' -Quiet)) {
            throw 'Configured loader discovery regression failed.'
        }
        Write-Host 'PASS: Ghidra 12.2 auto cipher, companion and remembered import settings'
        if (-not (Select-String -LiteralPath (Join-Path $run 'profile-plaintext.log') -SimpleMatch 'PASS: wolfBoot companion key defaults survive Options editor' -Quiet)) {
            throw 'Companion editor key regression failed.'
        }
        Write-Host 'PASS: Ghidra 12.2 automatic format and language selection'
        $compiled = Join-Path $fixtureDir 'compiled-riscv'
        $compiledCipher = Join-Path $compiled 'telemetry-aes256-encrypted.bin'
        $arguments = @($run, 'wolfboot-compiled-riscv', '-import', $compiledCipher,
            '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java', 'compiled',
            (Join-Path $compiled 'telemetry-signed.bin'), (Join-Path $compiled 'telemetry-payload.bin'),
            $compiledCipher, (Join-Path $compiled 'telemetry-public.bin'), 'true', 'false')
        Invoke-HeadlessCheck -Name 'compiled-riscv' -HeadlessArguments $arguments -Log (Join-Path $run 'compiled-riscv.log') -PassPattern 'CheckWolfBootArchitecture\.java> PASS: wolfBoot compiled RISC-V encrypted firmware(\s+\(GhidraScript\))?\s*$'
        $arguments = @($run, 'wolfboot-compiled-riscv-label-override', '-import', $compiledCipher,
            '-loader-applyLabels', 'false', '-loader-anchorLabels', 'true',
            '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java', 'compiled',
            (Join-Path $compiled 'telemetry-signed.bin'), (Join-Path $compiled 'telemetry-payload.bin'),
            $compiledCipher, (Join-Path $compiled 'telemetry-public.bin'), 'false', 'true')
        Invoke-HeadlessCheck -Name 'compiled-riscv-label-override' -HeadlessArguments $arguments -Log (Join-Path $run 'compiled-riscv-label-override.log') -PassPattern 'CheckWolfBootArchitecture\.java> PASS: wolfBoot compiled RISC-V encrypted firmware(\s+\(GhidraScript\))?\s*$'
        Write-Host 'PASS: wolfBoot compiled RISC-V encrypted firmware'
    }

    function Reject-NativeEncryptedImport {
        param([string]$Name, [string]$Ciphertext, [string]$Key, [string]$SigningKey, [string]$Reason)
        $output = Join-Path $run "$Name-export.bin"
        $log = Join-Path $run "$Name.log"
        $arguments = @(
            $run, "wolfboot-$Name", '-import', $Ciphertext,
            '-loader', 'WolfBootEncryptedLoader', '-processor', 'RISCV:LE:32:default', '-cspec', 'gcc',
            '-loader-headerSize', '256', '-loader-payloadAddress', '0x10000',
            '-loader-entryAddress', '0x10000', '-loader-executable', 'true',
            '-loader-decryptMode', 'aes256', '-loader-decryptKey', $Key,
            '-loader-publicKey', $SigningKey, '-loader-decryptedImage', $output,
            '-noanalysis', '-deleteProject'
        )
        # A rejected import can exit zero; require the explicit loader failure.
        $previousPreference = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Continue'
            $PSNativeCommandUseErrorActionPreference = $false
            & $analyzer @arguments 2>&1 | ForEach-Object { $_.ToString() } | Set-Content -LiteralPath $log -Encoding UTF8
            $exitCode = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = $previousPreference
        }
        if (-not (Select-String -LiteralPath $log -SimpleMatch 'REPORT: Import failed for file:' -Quiet) -or
            -not (Select-String -LiteralPath $log -SimpleMatch $Reason -Quiet) -or
            (Select-String -LiteralPath $log -Pattern 'REPORT: (Import succeeded|Save succeeded)' -Quiet) -or
            (Test-Path -LiteralPath $output)) {
            Get-Content -LiteralPath $log -Tail 30 | ForEach-Object { Write-Host $_ }
            throw "FAIL: $Name (exit $exitCode). Log: $log"
        }
        Write-Host "PASS: wolfBoot native encrypted rejection $Name (log: $log)"
    }
    $aesImage = $manualAes
    $aesKey = Join-Path $fixtureDir 'aes256-test-key.bin'
    Reject-NativeEncryptedImport 'native-wrong-key' $aesImage `
        (Join-Path $run 'aes256-wrong-test-key.bin') $upstreamPublic 'Decrypted WOLF magic missing'
    Reject-NativeEncryptedImport 'native-wrong-public' $aesImage `
        $aesKey (Join-Path $fixtureDir 'ed25519-test-public.bin') 'Authenticity: KEY_MISMATCH'
    Reject-NativeEncryptedImport 'native-corrupt-signature' (Join-Path $run 'aes256-corrupt-signature.bin') `
        $aesKey $upstreamPublic 'Authenticity: INVALID_SIGNATURE'
    Reject-NativeEncryptedImport 'native-tampered-payload' (Join-Path $run 'aes256-tampered-payload.bin') `
        $aesKey $upstreamPublic 'Integrity: MISMATCH'
    Write-Host 'PASS: all native wolfBoot encrypted import regressions'
    Write-Host "Logs: $run"
} finally {
    Pop-Location
    $env:GHIDRA_INSTALL_DIR = $previousInstallDir
    $env:JAVA_HOME = $previousJavaHome
    $env:Path = $previousPath
}
