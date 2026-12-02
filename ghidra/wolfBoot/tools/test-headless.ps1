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
    [string]$GhidraInstallDir = $env:GHIDRA_INSTALL_DIR,
    [string]$SignedFixtureDir,
    [string]$ExtensionDir,
    [string]$ExtensionArchive,
    [switch]$ShowOutput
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
    if ($reason) {
        if (-not $ShowOutput) { Get-Content -LiteralPath $Log -Tail 20 | ForEach-Object { Write-Host $_ } }
        throw "FAIL: $Name. $reason Log: $Log"
    }
}

Push-Location -LiteralPath $root
try {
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
        '-postScript', 'CheckWolfBootImport.java'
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
        '-postScript', 'CheckWolfBootImport.java', 'unsupported'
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
        $arguments = @(
            $run, "wolfboot-$Name", '-import', $Fixture,
            '-loader', 'WolfBootLoader', '-processor', $Language, '-cspec', $Compiler,
            '-loader-headerSize', '256', '-loader-payloadAddress', $Base,
            '-loader-entryAddress', $Base, '-loader-executable', 'true'
        ) + $loaderOptions + @(
            '-noanalysis', '-deleteProject', '-postScript', 'CheckWolfBootArchitecture.java',
            $Fixture, $Language, $Base, $Payload, $FirstLength
        ) + $scriptOptions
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
    # Import ciphertext directly, exercising the installed native loader.
    function Invoke-NativeEncryptedImport {
        param([string]$Name, [string]$Mode, [string]$Authenticity, [string]$ExportPath)
        $ciphertext = Join-Path $fixtureDir "riscv32-$Mode-encrypted.bin"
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
            '130000006f000000', '4', $Authenticity, $fingerprint, $Mode, $ciphertext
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
    $aesImage = Join-Path $fixtureDir 'riscv32-aes256-encrypted.bin'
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
}
