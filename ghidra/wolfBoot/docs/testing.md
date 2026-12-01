<!--
testing.md

Document regression tests, fixture generation, and Ghidra validation
procedures.

Copyright (C) 2026 gojimmypi

This file is part of ghidra-wolfBoot.

SPDX-License-Identifier: GPL-3.0-or-later

ghidra-wolfBoot is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3 of the License, or
(at your option) any later version.

ghidra-wolfBoot is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
-->

# Testing

## Initial validation

The dependency-free parser regression harness covers different header sizes,
unsigned and signed metadata, SHA variants, unknown and duplicate TLVs, alignment,
end markers, truncation, bad magic, oversized fields and deterministic mutations.
Synthetic digests and signatures are placeholders and are not cryptographically
valid. This is not a cryptographic test suite.

Run the following commands from the extension directory, `ghidra/wolfBoot`,
not the Hazard3-Doom repository root. Use `bash tools/test-parser.sh` in
Linux/WSL Bash or `.\tools\test-parser.ps1` in Windows PowerShell.
Generate a synthetic fixture and its original payload:

```text
java -cp build/parser-classes wolfboot.format.WolfBootParserTest build/fixtures
```

Then inspect and extract (use a new output filename):

```text
java -cp build/parser-classes wolfboot.cli.WolfBootInspect build/fixtures/synthetic-wolfboot.bin --header-size 256 --extract build/fixtures/extracted.bin
```

Compare `extracted.bin` with `synthetic-payload.bin` using `cmp` (Bash) or
`Get-FileHash` (PowerShell).

## Clean rebuild and update (Windows)

From the Hazard3-Doom repository root:

```powershell
$env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
.\ghidra\wolfBoot\tools\rebuild.ps1
```

The helper performs the clean Gradle build, standalone tests, synthetic fixture
inspection and extraction, and compares the original and extracted payloads.
It reports the freshly built extension ZIP and SHA-256 checksum. Follow the
[uninstall and update procedure](../README.md#uninstall-and-update) to remove
and reinstall the extension. Repeat the smoke test using a fresh import, not
an existing Ghidra program. The helper does not run the Ghidra smoke test or
headless analysis automatically.

## Ghidra smoke test

Build and install the extension as described in [README](../README.md). Import the synthetic
fixture with a RISC-V 32-bit little-endian language, a 256-byte header, payload
address `0x10000`, entry address `0x10000`, and executable mapping enabled.
The addresses and architecture apply to this test only. Disable automatic
analysis for the first import. Verify header and payload sizes and permissions
in the Memory Map. Run `CheckWolfBootImport.java` from Script Manager in the
`wolfBoot` category. Ghidra discovers the script bundled with the installed
extension automatically; no source directory registration is required. It
checks the exact payload and manifest layout; it does not check signatures.

## Headless import regression

### Linux / WSL Bash

Build and install the extension before running this test. From the extension
source directory, set `GHIDRA_INSTALL_DIR` to a native Linux Ghidra installation
containing the current extension, then run:

```bash
export GHIDRA_INSTALL_DIR=/opt/ghidra_12.1.3_PUBLIC
bash tools/test-headless.sh
```

The script compiles the standalone parser, generates a fresh synthetic fixture,
and imports it into a temporary Ghidra project using the installed
`WolfBootLoader` with explicit RISC-V language, compiler, header size, load
address, entry address and executable mapping. It runs the installed
`CheckWolfBootImport.java` without automatic analysis. Each invocation uses a
unique directory under `build/headless/`; Ghidra removes the temporary project
on normal completion, and the fixture and `headless.log` are retained.

### Native Windows PowerShell

Use an existing native Windows Ghidra installation with the current extension
installed. No Linux Ghidra installation is required. From the extension
source directory:

```powershell
$env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
.\tools\test-headless.ps1
```

If a downloaded script is blocked by the execution policy, review it and
unblock the individual file where permitted:

```powershell
Unblock-File .\tools\test-parser.ps1
Unblock-File .\tools\test-headless.ps1
```

The Windows helper follows the same regression procedure as the Linux script.
It can also be invoked from the repository root as
`.\ghidra\wolfBoot\tools\test-headless.ps1`. It does not rebuild or install
an extension; use the rebuild and update procedure first to test a new build.

### Result validation

The test requires a successful launcher exit and the script's PASS message.
A missing PASS message or a reported script error fails the test, even when
Ghidra returns exit status zero. No signature verification is performed.

In GitHub Actions, the extension job extracts the freshly built installation
ZIP into the temporary Ghidra distribution's `Ghidra/Extensions` directory
before running the same script. The installation ZIP is uploaded only after
this regression passes. The headless CI run remains pending verification.

## Upstream-generated fixtures (pending)

Use a disposable clone of wolfBoot and test signing keys only. The following
Bash example uses the v2.10.0 tools; confirm the actual header size printed by
signer, particularly for large signature algorithms or custom fields.

```bash
git clone --branch v2.10.0 --recurse-submodules https://github.com/wolfSSL/wolfBoot.git
cd wolfBoot
git rev-parse HEAD
git submodule status --recursive
make -C tools/keytools
./tools/keytools/keygen --ed25519 -g test-private.der
printf '\x13\x00\x00\x00\x6f\x00\x00\x00' > sample.bin
./tools/keytools/sign --ed25519 --sha256 sample.bin test-private.der 1
```

The expected output is `sample_v1_signed.bin`. Inspect it and compare the exact
extracted bytes with `sample.bin`. Do not commit the private key, keystore or
unrelated generated files. Expand to RSA, ECC, ML-DSA, unsigned, and custom TLVs;
record full upstream and submodule revisions, command line, header size, hashes
and expected manifest values. Use upstream `test-lib` with matching configuration
and trust anchor as the verification oracle when adding cryptographic checks.

## Validation status at source creation

- Linux OpenJDK 21: parser/CLI compilation with all javac warnings treated as
  errors; 36 regression checks including 1,000 mutations passed.
- CLI extraction: exact comparison passed on synthetic fixture.
- Ghidra, Gradle, PowerShell and ShellCheck were not installed in the creation
  environment. Ghidra download failed due to DNS/network restrictions. No GUI,
  headless, native Windows, or upstream signer fixture test was executed.
- CI configuration is provided but has not yet run.

## Windows compatibility update

- Windows 11, Microsoft OpenJDK 21 and Gradle 9.1.0 wrapper: parser regression
  harness passed (36 checks including 1,000 mutations).
- Ghidra 12.1.3 compilation initially failed on the Ghidra 12.2 option builder
  methods. The loader now uses the 12.1.3 Option constructor API and retains the
  same headless argument names.
- The Gradle 9.1.0 `test` task initially failed because the standalone harness
  is not a framework-discovered test. The existing exclusion keeps that
  harness under `parserTest`, and `check` still runs it.
- `gradlew.bat --no-daemon clean check buildExtension` succeeded on Windows,
  creating `dist/ghidra_12.1.3_PUBLIC_20261130_ghidra-wolfboot.zip`.
- Ghidra 12.1.3 recognized the synthetic image, imported the 256-byte manifest
  as a read-only, non-executable overlay and mapped the 8-byte executable
  payload at `0x10000`. RISC-V disassembly and decompilation matched the
  synthetic payload. The additional `csr` block (0x4000 bytes) is a Ghidra
  processor-defined register space, not imported firmware.
- The installed extension passed the automated `CheckWolfBootImport.java`
  GUI regression on Windows. On December 1, 2026, native Windows headless
  import also passed with Ghidra 12.1.3: all four loader options were applied,
  the packaged regression script reported PASS, the import succeeded, and
  the launcher returned zero with no reported script errors. A subsequent
  fresh standalone parser compilation and test also passed. The Windows
  headless helper itself still requires execution testing. Actual wolfBoot
  signer fixtures and Linux headless CI remain unverified. See the [repository user guide](../../../docs/user-guide/ghidra-wolfboot.rst).
