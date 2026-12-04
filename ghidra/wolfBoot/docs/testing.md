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
valid. Separate digest and signature regression cases use fixed signed
fixtures; see the verification documents for their coverage.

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

## Clean rebuild and update (Windows and Linux/WSL)

From the Hazard3-Doom repository root, run the appropriate helper:

Ubuntu / Linux / WSL Bash:

```bash
bash ghidra/wolfBoot/tools/rebuild.sh
```

Windows PowerShell:

```powershell
.\ghidra\wolfBoot\tools\rebuild.ps1
```

The rebuild and headless helpers share `tools/ghidra-defaults.conf`.
It defines the default Ghidra version (12.2), Windows/Linux installation
roots, release name and JDK version mapping. Change this one file to adjust
both scripts. Explicit path arguments override the environment and defaults.
See the [build and installation instructions](../README.md#uninstall-and-update).
An explicitly selected 12.1 installation uses JDK 21 instead.

### Gradle native access (JDK 24+)

The rebuild helpers use the common native-access defaults to authorize the
Gradle launcher for its existing JNI operations (`GRADLE_OPTS`,
`--enable-native-access=ALL-UNNAMED`). This addresses the JDK 24+ warning
from Gradle's native-platform library described in [JEP 472](https://openjdk.org/jeps/472).
The setting is scoped to the build invocation and restored on completion or
failure; no option is added for JDK 21. Existing user options remain intact.
Confirm that the rebuild prints `Gradle native access: ALL-UNNAMED` on JDK 25,
that the reported launcher warning no longer appears, and that packaging and
all regression checks still succeed. Other JVM warnings remain visible.
CI steps invoking the Gradle wrapper directly must set the launcher option
for the JDK 25 build step only; see the direct build examples in the README.
Do not set global `JAVA_TOOL_OPTIONS` or change the Ghidra runtime launcher.



The helpers perform the clean Gradle build, standalone tests, synthetic fixture
inspection and extraction, and compare the original and extracted payloads.
They report the freshly built extension ZIP and SHA-256 checksum. The Windows
helper also checks whether the selected Ghidra installation contains matching
extension files. A missing or stale extension produces a warning, not a build
failure. Follow the [uninstall and update procedure](../README.md#uninstall-and-update)
to remove and reinstall the extension. Repeat the smoke test using a fresh
import, not an existing Ghidra program. The helpers do not run the Ghidra smoke
test or headless analysis automatically. Installation remains an explicit
operation.

To check the installation without rebuilding or modifying any files, run from
the extension source directory:

```powershell
.\tools\extension-status.ps1
.\tools\extension-status.ps1 -Archive 'dist\ghidra_12.1.3_PUBLIC_20261201_ghidra-wolfboot.zip'
```

Substitute the actual ZIP name. The helper checks the manifest, properties,
loader JAR and packaged regression scripts. If no archive is specified, it
selects the latest dated local archive for the exact installation version and
release, ignoring older versions. The selection is printed and the installed
files must match it by SHA-256; a date does not establish provenance or a
match to the current source. To test an older build, select its archive
explicitly. If there is no matching version/release archive, only required
files and script contents are checked.
If Ghidra uses a custom settings directory, find it in Help > Runtime
Information > Application Layout > Settings Directory, and pass the full
`Extensions/ghidra-wolfboot` path using `-ExtensionDir`. This option locates
files for inspection; it does not change Ghidra's extension search path.
A file match is not a substitute for a successful headless import.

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
source directory, run with the common defaults:

```bash
bash tools/test-headless.sh
```

To test an explicitly selected installation instead:

```bash
bash tools/test-headless.sh --ghidra-install-dir /opt/ghidra_12.1.3_PUBLIC
```

Use `--java-home` if automatic native JDK discovery needs an override.

The script compiles the standalone parser, generates a fresh synthetic fixture,
and imports it into a temporary Ghidra project using the installed
`WolfBootLoader` with explicit RISC-V language, compiler, header size, load
address, entry address and executable mapping. It runs the installed
`CheckWolfBootImport.java` without automatic analysis. Each invocation uses a
unique directory under `build/headless/`; Ghidra removes the temporary project
on normal completion, and the fixtures and per-case logs are retained.
Use `bash tools/test-headless.sh --show-output` to stream the full output
while retaining logs. Linux checks distribution-installed files if present;
otherwise the actual headless import checks user extension discovery.

### Native Windows PowerShell

Use an existing native Windows Ghidra installation with the current extension
installed. No Linux Ghidra installation is required. From the extension
source directory:

```powershell
.\tools\test-headless.ps1
```

To select a different installation, use:

```powershell
.\tools\test-headless.ps1 -GhidraInstallDir 'C:\tools\ghidra_12.1.3_PUBLIC'
```

If a downloaded script is blocked by the execution policy, review it and
unblock the individual file where permitted:

```powershell
Unblock-File .\tools\ghidra-environment.ps1
Unblock-File .\tools\test-parser.ps1
Unblock-File .\tools\test-headless.ps1
Unblock-File .\tools\extension-status.ps1
```

The Windows helper follows the same regression procedure as the Linux script.
Use `-JavaHome` for an explicit JDK override if needed. The script restores
its temporary environment changes on exit, including after failures.
It can also be invoked from the repository root as
`.\ghidra\wolfBoot\tools\test-headless.ps1`. It does not rebuild or install
an extension; use the rebuild and update procedure first to test a new build.
The Windows helper checks the installed files before compiling fixtures or
launching Ghidra. To select a particular build archive or a custom extension
location, use `-ExtensionArchive` or `-ExtensionDir` respectively. The
`-ShowOutput` switch streams full Ghidra output as well as saving it.

Both headless helpers report the case name, a concise result and log location
by default. On failure they display the last 20 log lines and a specific
error message. `Invalid loader name specified: WolfBootLoader` indicates
loader discovery failed before import. Install or enable the current ZIP,
close Ghidra completely, restart it, and repeat the test. A reported script
error, nonzero launcher exit or missing exact script PASS marker remains a
failure. Ghidra processor compiler warnings do not by themselves fail tests.

The parser helpers require JDK 21 or later (both `java` and `javac` on PATH).
They accept an optional fixture output directory (`-FixtureDir` in PowerShell,
first positional argument in Bash) relative to the extension source directory
or an absolute path. This avoids running the regression twice to generate
fixtures. Do not run clean builds and regression helpers concurrently in the
same working tree because they share generated build output.

### Result validation

The test requires a successful launcher exit and the script's PASS message.
A missing PASS message or a reported script error fails the test, even when
Ghidra returns exit status zero. Default imports have no public key selected.
The same wrappers also exercise explicitly keyed signature verification.
The standalone harness adds 9 upstream interoperability checks after the
43 existing signature checks; both use committed public-only vectors.

In GitHub Actions, the extension job extracts the freshly built installation
ZIP into the temporary Ghidra distribution's `Ghidra/Extensions` directory
before running the same script. The installation ZIP is uploaded only after
this regression passes. Linux headless CI passed in run 46729866211 at
commit `37cb4b52942bdba578a8a8af37815653e075c39d` on December 1, 2026.

## Upstream-generated fixtures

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
extracted bytes with `sample.bin`. This procedure passed on December 1, 2026,
including native Windows Ghidra import and RISC-V disassembly. The recorded
fixture and provenance are in [src/test/fixtures](../src/test/fixtures/README.md).
Do not commit the private key, keystore or unrelated generated files. Future
tests should expand to RSA, ECC, ML-DSA, unsigned, and custom TLVs;
record full upstream and submodule revisions, command line, header size, hashes
and expected manifest values. Use upstream `test-lib` with matching configuration
and trust anchor as the verification oracle when adding cryptographic checks.

## Multi-architecture regression

Both headless helpers now retain the original synthetic RISC-V smoke test
and run the following additional imports using the installed extension:

| Fixture | Ghidra language | Compiler | Payload/entry address |
| --- | --- | --- | --- |
| Recorded upstream-signed RISC-V | `RISCV:LE:32:default` | `gcc` | `0x10000` |
| Synthetic ARM Thumb | `ARM:LE:32:Cortex` | `default` | `0x10000` |
| Synthetic x86-64 | `x86:LE:64:default` | `gcc` | `0x100010000` |
| Synthetic big-endian PowerPC | `PowerPC:BE:32:default` | `default` | `0x10000` |

The tests check exact header and payload bytes, overlay and runtime addresses,
permissions, entry points, little-endian manifest annotations, and disassembly
of a NOP followed by a self-branch. The x86-64 address exercises a mapping
above 4 GiB. The PowerPC case checks a little-endian header with big-endian code.
All fixtures have a 256-byte manifest. The import checks now require a SHA-256
MATCH for the genuine images and MISMATCH for the synthetic placeholders. The
fixed RISC-V fixture also checks the known digest and exact ranges. Signature
authenticity and boot authorization remain NOT CHECKED for these default imports.
The updated scripts also check the complete persistent Listing color address
set against independent fixture offsets, including uncolored TLV framing,
excluded padding, the matching digest value and the payload above 4 GiB.
Each case produces a separate log. Successful runs report
`PASS: all wolfBoot architecture import regressions`. The wrappers then
run five additional Ed25519 signature import regressions (independent
OpenSSL VERIFIED, KEY_MISMATCH, INVALID_SIGNATURE, INTEGRITY_FAILED,
and genuine upstream VERIFIED). They check verification statuses,
key fingerprint, unchanged digest coverage colors, exact value-only field colors
and payload mapping. Wrong key and unkeyed imports must not color the signature.
An additional unsupported SHA-384 import checks that no colors are applied.
The milestone 7 wrappers additionally decrypt the AES-256 reference, compare
the signed plaintext with the original fixture and import it with its matching
public key. The original milestone 7 wrappers run twelve successful imports. Require
`PASS: encrypted firmware decryption and Ghidra import`.
Require `PASS: all wolfBoot signature import regressions` as well. See
[signature verification](signature-verification.md).

### Optional genuine signed fixtures for the additional architectures

Use the disposable wolfBoot checkout and test signing key described above.
From that checkout, in Linux / WSL Bash:

```bash
printf '\x00\xbf\xfe\xe7' > arm-cortex-payload.bin
printf '\x90\xeb\xfe' > x86-64-payload.bin
printf '\x60\x00\x00\x00\x48\x00\x00\x00' > powerpc-be-payload.bin
for name in arm-cortex x86-64 powerpc-be; do
    ./tools/keytools/sign --ed25519 --sha256 "$name-payload.bin" test-private.der 1 || break
done
```

Confirm all three signer invocations succeed with 256-byte headers. From the
extension directory, run the Linux helper with the absolute path to the
checkout containing the three `*-payload_v1_signed.bin` files:

```bash
bash tools/test-headless.sh /path/to/disposable/wolfBoot
```

Or, using native Windows PowerShell and a Windows path to that checkout:

```powershell
.\tools\test-headless.ps1 -SignedFixtureDir 'C:\path\to\disposable\wolfBoot'
```

These options substitute genuine signed images for the three additional
synthetic cases. The fixed RISC-V fixture is still tested. Ordinary CI uses
synthetic additional-architecture fixtures so it does not need a wolfBoot
checkout, a signing tool or a private key. On December 1, 2026, all four
architecture cases passed in native Windows Ghidra 12.1.3. Linux CI
also passed for the digest update at commit
`a9c3119c2b8e081a221540e3fe9125b7946abe81`. Coverage coloring and genuine
signature interoperability subsequently passed on both platforms at
`0a03ddc6e345273b6c9c55d007060419f73f513e` and
`b05be1b3d9d6354090acbe83908dbe4fdc228c10`, respectively. Re-run the expanded
cases for the field-color update.

## Digest verification regression

The existing standalone parser entry point also executes the digest regression
suite on Windows, Linux and Gradle check. See [digest verification](digest-verification.md)
for the required output and acceptance procedure. No change to the existing CI
workflow is required. Both headless helper scripts now also test the
unsupported-algorithm case. The standalone fixture generator produces `unsupported-sha384.bin` for the additional coverage
acceptance test. See [digest coverage](digest-coverage.md) for that headless
check and GUI acceptance.

## Historical validation status at initial source creation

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
  fresh standalone parser compilation and test also passed. The upstream-signed
  RISC-V fixture and Linux headless CI subsequently passed. The expanded
  Windows headless helper also passed RISC-V, ARM Cortex-M, x86-64 and
  big-endian PowerPC after the new extension was installed. See the
  [repository user guide](../../../docs/user-guide/ghidra-wolfboot.rst).

## Encrypted firmware tests

The standalone suite includes 71 encryption checks (205 before the import defaults update, plus the existing deterministic
mutations). These include independent OpenSSL ciphertext hashes, all three
modes, exact plaintext recovery, upstream signature verification, wrong symmetric
key/IV and signing key, wrong lengths, truncated or appended ciphertext, corrupted
payload/signature/padding, output overwrite protection, multi-chunk processing,
CLI failure handling and staging cleanup. The fixed encrypted vectors use public
test-only material; the standard CI path needs no OpenSSL executable or private
signing key. See [encrypted firmware inspection](encrypted-firmware.md) for the
optional genuine upstream sign-tool interoperability procedure and GUI exercise.
The milestone 7 standalone suite and twelve Windows headless imports passed,
including exact AES-256 recovery and GUI import of the decrypted image. Genuine
upstream encryption-tool interoperability and updated Linux CI remain pending.

## Native encrypted import tests (milestone 7.1)

The six added standalone source-adapter checks cover the three modes, interrupted
reads, interrupted verification and short reads without plaintext publication.
The existing Bash and PowerShell headless wrappers retain twelve successful
imports and add four native encrypted imports and four expected rejections.
Each successful native import checks original ciphertext identity, exact
plaintext FileBytes, manifest/payload mapping, disassembly, digest and signature
metadata and the complete persistent color map. The AES-256 case additionally
checks optional exported plaintext byte-for-byte (SHA-256 on Windows); the
digest-only case has no signing key and requires NOT CHECKED authenticity.
Wrong symmetric key, wrong signing key, corrupt signature and modified payload
must produce the specific failure and no successful import or exported file.
Require `PASS: all native wolfBoot encrypted import regressions`.

For GUI acceptance follow [native encrypted import](encrypted-firmware.md#native-ghidra-import-milestone-71).
Check that Raw Binary remains the default for ciphertext without a configured
profile, the manual encrypted
format and key Browse buttons are available, and the imported program's
verification and colors match the plaintext reference. Repeat with an unused
optional export path and with the generated wrong-key fixture. No private key
or upstream checkout is needed. Native Ghidra acceptance passed on both tested versions; the earlier Linux
CI baseline passed. The new two-version matrix is pending execution.


## Ghidra 12.2 loader option API regression

Build against Ghidra 12.2 using JDK 25 and the Gradle 9.1.0 wrapper. Build
against 12.1.3 with JDK 21 for the existing compatibility baseline. Install the
ZIP built for the selected distribution before running the existing headless
helper. The synthetic smoke test now constructs the real `OptionsEditorPanel`
for both loaders on the Swing event dispatch thread, using copied default
options. It checks editable text, checkbox and encryption selector values,
Browse controls, copy isolation and command-line argument conversion. The
existing smoke-test PASS marker is printed only after this check succeeds.
Look for `PASS: wolfBoot plaintext and encrypted import option editors and arguments`.

For GUI acceptance in 12.2, import `src/test/fixtures/ed25519-openssl-signed.bin`,
select `wolfBoot Firmware Image`, and click Options. Confirm the header size,
payload address, entry address, executable checkbox and public key field appear.
Cancel or import with the documented signed fixture settings. Repeat with an
encrypted fixture, manually select `wolfBoot Encrypted Firmware Image`, and
confirm the encryption algorithm selector and all three Browse buttons work.
Use only the public test keys in `src/test/fixtures` for this exercise. Run the
full existing headless suite after installation. Runtime validation on both versions passed on Windows on 2026-12-02:
clean builds (37 seconds for 12.1.3 and 43 seconds for 12.2), installed
JAR/archive checks, all 205 standalone checks including 1,000 mutations,
the complete headless suite, and fresh AES-256 GUI import and analysis.
The option editor marker was explicitly observed in the 12.2 smoke log;
the 12.1.3 smoke test also passed. Ghidra 12.1.3 rejected a program database
created in 12.2 but successfully imported the original firmware. Keep
separate projects for each version and back up projects before upgrading.
Reimporting the firmware does not retain earlier analysis or annotations.

The updated `.github/workflows/ghidra-wolfboot.yml` is configured to test
standalone parsing on Windows and Linux with JDK 21 and two separate Linux
extension jobs (12.1.3/JDK 21 and 12.2/JDK 25, Gradle 9.1.0 for both).
The jobs verify the download checksum, build and install the selected
version, run the headless suite and explicitly require the option editor
PASS marker. The workflow uploads per-version archives and headless logs,
including diagnostic logs on failure. Execution of this new matrix remains
unverified.


## Ghidra 12.2 import configuration regression

The standalone harness includes 82 import configuration and cipher registry checks
and five compiled firmware checks (292 before the inspector update; 377 including the 85 inspector model checks). It covers generic defaults, XIP calculation, large plaintext headers,
strict profile validation, persistence-format round trips, unsupported and
ambiguous cipher sizes (including reversed candidate order), exact fixture
recovery through the CLI profile and explicit overrides, relative file paths,
standalone CLI path opt-in, exclusion from remembered preferences and no-overwrite export. No Ghidra runtime or
external signing tool is required. Run `bash tools/test-parser.sh` (WSL/Linux)
or `.\tools\test-parser.ps1` (Windows PowerShell).

The existing option editor smoke test checks version-specific defaults, the
public-key Browse control, the opt-in Remember checkbox, the single-column
12.2 layout without an approval checkbox, and headless argument parsing. The headless wrappers add three auto-cipher imports and two separate
process imports of a unique copied AES-256 fixture (save with companion, remove
companion, recall and clear the saved profile) on 12.2 only. Save and recall now
omit explicit loader, processor and compiler arguments. A signed plaintext
import also omits all three. The discovery script checks the ordered loader map,
missing/invalid profiles, unknown language/compiler, ELF magic, cleared remembered
selection, format-only profiles and alternate language availability. All prior explicit
imports and rejection tests remain. New 12.2 cases use all three companion
paths without an extra approval option on a disposable fixture, compare the export
with the original signed image, and reject an existing output without overwriting it. Require the markers:

```text
PASS: Ghidra 12.2 auto cipher, companion and remembered import settings
PASS: Ghidra 12.2 automatic format and language selection
PASS: Ghidra 12.2 companion key and export paths (no approval; no overwrite)
PASS: wolfBoot compiled RISC-V encrypted firmware
```

The profile discovery test also opens the Ghidra Options editor with the same
local filesystem provider used by the GUI importer and requires that both
companion key values survive option copies and editor construction. The
compiled firmware is imported twice, first with its companion label settings
and then with explicit headless overrides. See [compiled and application
firmware acceptance](#compiled-and-application-firmware-acceptance).

Run with native Ghidra 12.2 and JDK 25 after building and installing the new
extension. For GUI acceptance follow [import configuration](import-configuration.md).
Confirm the 12.1.3 build continues to use its original manual defaults and that
its existing headless tests pass. The standalone checks passed in the development
container; the new native 12.2 and compatibility tests are pending execution.


## Compiled and application firmware acceptance

The independently generated RV32IM telemetry fixture in
`src/test/fixtures/compiled-riscv/` contains a startup stub, multiple compiled
C functions, loops and initialized state. The 408-byte raw payload is linked
at `0x10000`; its 664-byte signed image and 672-byte AES-256-CTR encrypted image
are included with test-only public key and symmetric key/IV. The independent
OpenSSL-generated signature is valid for the binary SHA-256 digest. This is
not a wolfBoot signer interoperability fixture or a board-validated image.
It complements, rather than replaces, the upstream-signed eight-byte vector.
The checked-in binaries do not require Clang or OpenSSL to run the regression
suite. To regenerate new independent test vectors (with fresh test keys):

```bash
python3 src/test/fixtures/compiled-riscv/generate.py build/compiled-riscv-new
```

The generator requires Clang with an RV32 target, `ld.lld` and OpenSSL 3. The
private signing key is temporary and is not stored in the fixture. Use a new
output directory. The checked-in public and symmetric keys are exclusively
for tests, not deployed systems. See the fixture README for provenance.

After rebuilding, installing and restarting Ghidra 12.2, run the standard
headless suite, which imports the compiled image without explicit loader,
processor, mapping or key arguments. It checks exact payload bytes, header
size, runtime base and entry, ciphertext provenance, cryptographic statuses,
coverage and startup disassembly. The second import checks both explicit
processor-label overrides. For a GUI acceptance test import
`src/test/fixtures/compiled-riscv/telemetry-aes256-encrypted.bin`, accept its
companion defaults, open the CodeBrowser and analyze. Compare the startup,
call graph and decompiled functions with `telemetry.c`. The fixture is for
static analysis, not execution on a particular board.

### Real application (Hazard3 blinky or another target)

Use the actual raw application binary and ELF from your firmware build, not
the synthetic fixture or bootloader ELF. Obtain the signed/encrypted image
from the project's wolfBoot signing workflow, using development/test keys.
Determine the payload load address, entry address, configured image header
size, cipher and architecture from that exact build and linker/ELF metadata.
For example, `readelf -h -l application.elf` reports entry and load segments;
confirm the address associated with the first byte of the raw binary. Do not
assume the test fixture's `0x10000` or the bootloader's own entry address.

Create the adjacent `.ghidra-wolfboot.properties` with those actual values
and the corresponding public key and symmetric key/IV paths. See
[import configuration](import-configuration.md). Validate using the CLI,
then compare decrypted payload to the original raw application. These names
are placeholders for your real build files. Run from the extension directory.

WSL Bash:

```bash
bash tools/test-parser.sh
mkdir -p build/application-acceptance
bash tools/inspect-wolfboot.sh /path/to/application-encrypted.bin \
    --ghidra-config /path/to/application-encrypted.bin.ghidra-wolfboot.properties \
    --use-profile-paths --decrypted-image build/application-acceptance/signed.bin
bash tools/inspect-wolfboot.sh build/application-acceptance/signed.bin \
    --header-size 256 --verify-signature /path/to/application-public.bin \
    --extract build/application-acceptance/payload.bin
cmp /path/to/application.bin build/application-acceptance/payload.bin
```

Windows PowerShell:

```powershell
.\tools\test-parser.ps1
New-Item -ItemType Directory -Force build/application-acceptance | Out-Null
.\tools\inspect-wolfboot.ps1 C:/path/to/application-encrypted.bin `
    --ghidra-config C:/path/to/application-encrypted.bin.ghidra-wolfboot.properties `
    --use-profile-paths --decrypted-image build/application-acceptance/signed.bin
.\tools\inspect-wolfboot.ps1 build/application-acceptance/signed.bin `
    --header-size 256 --verify-signature C:/path/to/application-public.bin `
    --extract build/application-acceptance/payload.bin
$original = (Get-FileHash C:/path/to/application.bin -Algorithm SHA256).Hash
$extracted = (Get-FileHash build/application-acceptance/payload.bin -Algorithm SHA256).Hash
if ($original -ne $extracted) { throw 'Application payload mismatch' }
```

Replace `256` with the actual header size. Use new output paths on every run;
existing files are never overwritten. Require decryption COMPLETED, integrity
MATCH, authenticity VERIFIED, and identical extracted payload. Then import
the encrypted image in Ghidra without opening Options; repeat with Options
opened and accepted without edits. Both import summaries and both manifest
annotations must show VERIFIED and the same expected public-key fingerprint.
Review mapped addresses and entry point against the ELF, then run analysis.
For an intentional digest-only import, clear the public-key field: the
summary must explicitly explain `Signature detail: No public key selected`.
Boot authorization remains NOT CHECKED. Hardware execution is a separate
acceptance test using the actual bootloader and device trust configuration.

## Security Inspector checkpoint (2026-12-03)

Native Windows Ghidra 12.2/JDK 25: clean build and installation archive
comparison passed. The standalone harness reports 377 checks, including
`PASS: 85 wolfBoot inspector model checks`. All 16 snapshot markers passed
(synthetic, unsupported digest, four architectures, five keyed imports,
externally decrypted plaintext, and four native encrypted imports). Existing
headless cases and expected encrypted rejection cases passed. The GUI signed
Blinky demonstration covered all four tabs, field navigation, cursor/row
synchronization and notice display. These do not establish complete GUI
acceptance or validate the new inspector on 12.1.3 or Linux. See
[security inspector](security-inspector.md) for remaining GUI checks.
