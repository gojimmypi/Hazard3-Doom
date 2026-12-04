<!--
README.md

Document extension capabilities, build, installation, and use.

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

# ghidra-wolfBoot

An independent Ghidra extension for importing and inspecting wolfBoot firmware images.

The extension source is maintained in `ghidra/wolfBoot` within the Hazard3-Doom
repository. It remains independently buildable and has no Hazard3-Doom runtime
or hardware dependencies. The [repository Ghidra guide](../../docs/user-guide/ghidra-wolfboot.rst)
includes a complete synthetic-image import exercise.

**Development status:** targeting Ghidra 12.1.x and 12.2.x and wolfBoot v2.10.0. Both Ghidra 12.1.3 (JDK 21) and 12.2 (JDK 25) passed native Windows builds, installed archive checks, all 205 standalone checks, the complete headless suite and fresh AES-256 GUI import and analysis on 2026-12-02.
On 2026-12-03 the Windows Ghidra 12.2/JDK 25 build passed 377 standalone
checks and 16 inspector snapshot cases in addition to the existing headless
suite. The dockable inspector has been demonstrated on signed Blinky firmware;
current inspector GUI acceptance on 12.1.3 and Linux remains pending.
SHA-256 digest verification passed Windows and Linux standalone and Ghidra
regressions, including four processor architectures and a genuine signed fixture.
Digest coverage passed native Windows GUI/headless and Linux CI at commit
`0a03ddc6e345273b6c9c55d007060419f73f513e`. Ed25519/SHA-256 signature
verification with an explicitly supplied public key passed native Windows
and WSL standalone tests, Windows Ghidra GUI/headless tests with the OpenSSL
vector, and genuine upstream CLI verification. The recovered upstream public
key is included in the expanded automated regression suite. All 134 standalone
checks and ten headless imports passed on Windows and Linux at commit
`b05be1b3d9d6354090acbe83908dbe4fdc228c10`. Cryptographic field highlighting
passed native Windows GUI/headless and Linux CI at `ca0cf9f723abbc5291fc8479e1f8f33413d4942a`.
Offline encrypted-image decryption passed Windows and WSL standalone tests,
Windows GUI import of recovered plaintext, and twelve Windows headless imports.
Native encrypted import passed native Windows Ghidra tests on both versions.
The earlier Linux CI baseline passed; execution of the new two-version CI
matrix and genuine upstream encryption-tool interoperability remain pending.
This is not a release or boot authorization tool.

## Features

- Recognize standalone plaintext wolfBoot images by structure, not magic alone.
- Decode the manifest, retain unknown and duplicate fields, and report ambiguity.
- Preserve original file bytes and separate manifest and payload memory blocks.
- Select a processor and compiler from Ghidra; specify payload and entry addresses.
- Opt in to executable mapping after confirming the header size and payload address.
- Inspect and extract payloads using a standalone Java command-line utility.
- Verify SHA-256 digest consistency for ordinary standalone plaintext images.
- Color digest-covered original bytes in the Listing; blue for MATCH, amber
  for MISMATCH, and no coverage colors for unsupported or failed calculations.
- Optionally verify Ed25519 signatures against a user-selected public key,
  including the embedded public-key digest. Boot authorization is not checked.
- Separately color checked cryptographic values: lavender for a matching stored
  SHA-256 digest, green for a verified Ed25519 signature, and red for an invalid
  signature. Type/length fields and excluded padding remain uncolored.
- Decrypt ordinary complete ChaCha20, AES-128-CTR and AES-256-CTR update
  packages using explicitly selected symmetric key/IV files and header size.
  Require digest MATCH and any requested signature verification before export.
- Explicitly select the encrypted loader in Ghidra, browse for key files, and
  decrypt/verify before mapping. A separate plaintext export is optional.

No board, target toolchain, native library, or wolfBoot runtime is required for
ordinary inspection. The initial loader supports byte-addressed target spaces.
Full partition dumps, reconstruction of delta/compressed images, embedded
executable loaders and other signature algorithms are deferred. Ordinary encrypted
update packages can be explicitly decrypted to verified plaintext before
Ghidra import, or imported directly using the manual encrypted loader.

## wolfBoot Security Inspector

Enable `WolfBootSecurityInspectorPlugin` under CodeBrowser File > Configure >
Extensions > Configure. The first recognized wolfBoot program opens the
window; reopen it via Window > wolfBoot Security Inspector. Four tabs show
original manifest fields, recorded security results and mapped addresses.
Status row colors are separate from Listing byte colors. The inspector does
not repeat verification or establish device boot authorization. See the
[inspector guide](docs/security-inspector.md) and the
[published documentation source](../../docs/user-guide/ghidra-wolfboot-inspector.rst).

## Build and install

Download Ghidra from the [official Ghidra releases](https://github.com/NationalSecurityAgency/ghidra/releases)
and follow the [installation instructions](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.2_build/GhidraDocs/GettingStarted.md).
Use the JDK appropriate for the selected distribution:

| Ghidra | JDK | Minimum Gradle |
| --- | --- | --- |
| 12.1.3 | 21 (64-bit) | 8.5 |
| 12.2 | 25 (64-bit) | 9.1 |

The included Gradle 9.1.0 Wrapper supports both; no separate Gradle installation
is required. Set `JAVA_HOME` and `PATH` to the matching JDK before building.
The build selects the loader option adapter using the installed Ghidra version.
Build a separate installation ZIP for each version; do not reuse a 12.1.3 ZIP
in 12.2 or vice versa. Keep separate Ghidra projects: program databases
created or upgraded in 12.2 may not open in 12.1.3. Back up projects before
upgrading; reimport the original firmware in the older version (prior analysis
and annotations are not retained). Verify the downloaded packages
using their upstream release checksums. This source archive is not an installable
Ghidra extension; the following commands produce the installation ZIP.

Ubuntu / Linux / WSL Bash, from the Hazard3-Doom repository root:

```bash
cd ghidra/wolfBoot
export GHIDRA_INSTALL_DIR=/opt/ghidra_12.2_PUBLIC
export JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
java -version
javac -version
# JDK 24+: authorize the Gradle launcher only (JEP 472).
GRADLE_OPTS="${GRADLE_OPTS:+$GRADLE_OPTS }--enable-native-access=ALL-UNNAMED" ./gradlew --version
GRADLE_OPTS="${GRADLE_OPTS:+$GRADLE_OPTS }--enable-native-access=ALL-UNNAMED" \
    ./gradlew --no-daemon clean check buildExtension
```

Windows PowerShell, from the Hazard3-Doom repository root:

```powershell
Set-Location .\ghidra\wolfBoot
$env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.2_PUBLIC'
$env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
java -version
javac -version
# JDK 24+: authorize the Gradle launcher only (JEP 472).
$previousGradleOpts = $env:GRADLE_OPTS
try {
    $env:GRADLE_OPTS = "$previousGradleOpts --enable-native-access=ALL-UNNAMED".Trim()
    .\gradlew.bat --version
    if ($LASTEXITCODE -ne 0) { throw 'Gradle version check failed' }
    .\gradlew.bat --no-daemon clean check buildExtension
    if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed' }
} finally {
    $env:GRADLE_OPTS = $previousGradleOpts
}
```

For 12.1.3, substitute the 12.1.3 Ghidra directory and a JDK 21 home in
the examples and omit the native-access option (not needed on JDK 21). Use the actual installation paths. On Windows, verify the extension build script
with `Test-Path "$env:GHIDRA_INSTALL_DIR\support\buildExtension.gradle"`.
The wrapper downloads its Gradle distribution on first use if needed. Verify
that the Git executable mode of `gradlew` is 100755 for Bash use.
The official Ghidra packaging script creates `ghidra/wolfBoot/dist/*.zip`
(relative to the repository root).
In Ghidra's project window, select **File > Install Extensions**, use the add
control to select the generated ZIP, enable the extension, and restart Ghidra.

## Uninstall and update

Use Ghidra's normal extension manager to remove an installed version before
installing its replacement. This does not remove the source checkout, build ZIPs,
other extensions or existing Ghidra projects.

1. Save any open programs and close CodeBrowser windows. In the Ghidra project
   window, open **Help > Runtime Information > Application Layout** and record
   the **Settings Directory** for this Ghidra version.
2. Select **File > Install Extensions**, uncheck only `ghidra-wolfboot`, accept
   the change and exit Ghidra completely. Restart Ghidra to complete removal.
3. Verify that the extension is no longer installed. An unchecked entry for an
   available archive does not mean the extension is still installed. Start a
   fresh import of a known wolfBoot image and verify that **wolfBoot Firmware
   Image** is no longer offered; cancel the import.
4. For a complete removal, exit Ghidra again and check the recorded settings
   directory's `Extensions/ghidra-wolfboot` folder and the installation's
   `Ghidra/Extensions/ghidra-wolfboot` folder. If either remains, inspect it and
   remove only that confirmed extension directory while all Ghidra processes
   are closed. Do not delete the entire `Extensions` directory, the source
   directory, other extension folders or Ghidra project files. Restart and
   repeat the absence check if necessary.

See the [Ghidra extension instructions](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.2_build/GhidraDocs/GettingStarted.md#ghidra-extension-notes).

For local rebuilds, use the helper for your operating system. From the
Hazard3-Doom repository root:

Ubuntu / Linux / WSL Bash:

```bash
bash ghidra/wolfBoot/tools/rebuild.sh
```

Windows PowerShell:

```powershell
.\ghidra\wolfBoot\tools\rebuild.ps1
```

The rebuild and headless helpers read the same [common defaults file](tools/ghidra-defaults.conf).
It defaults to Ghidra 12.2 (`/opt/ghidra_12.2_PUBLIC` on Linux,
`C:\tools\ghidra_12.2_PUBLIC` on Windows). Edit the version or platform
installation roots in that file to change both scripts. Explicit path
arguments override `GHIDRA_INSTALL_DIR`; the actual installed Ghidra version
selects the matching local JDK (25 for 12.2, 21 for 12.1). Without an explicit
JDK, a mismatched `JAVA_HOME` is skipped if a matching JDK is discovered.
No JDK is downloaded or installed, and the PowerShell helpers restore the
calling session environment on completion.

The rebuild helpers also read `gradle.nativeaccess.minimumjdk` and
`gradle.nativeaccess.modules` from that file. On JDK 24 or later, they append
`--enable-native-access=ALL-UNNAMED` to `GRADLE_OPTS` for the Gradle launcher
only. This explicitly authorizes Gradle's existing native-platform JNI calls
under [JEP 472](https://openjdk.org/jeps/472); it is not a warning filter.
Existing options are preserved and the temporary setting is removed after
Gradle exits, including on failure. It does not change Ghidra runtime settings
or the standalone Java tools. Set `gradle.nativeaccess.modules=none` to opt out.
No native-access option is added on JDK 21. Direct wrapper invocations (including
CI jobs that do not use rebuild) need their own scoped launcher option as in the
manual build examples above.
Override the paths explicitly if necessary:

```bash
bash ghidra/wolfBoot/tools/rebuild.sh \
    --ghidra-install-dir /opt/ghidra_12.2_PUBLIC \
    --java-home /usr/lib/jvm/java-25-openjdk-amd64
```

```powershell
.\ghidra\wolfBoot\tools\rebuild.ps1 `
    -GhidraInstallDir 'C:\tools\ghidra_12.2_PUBLIC' `
    -JavaHome 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
```

Use the actual installation paths. The Linux helper requires a native Linux
Ghidra distribution and JDK; use PowerShell for the Windows installation.
The helpers can be invoked from any working directory. They run the clean
Gradle build and existing regression tests, generate and inspect the synthetic
fixture, extract its payload, compare the original and extracted payloads, and
print the new installation ZIP and its SHA-256 checksum. The PowerShell helper
also checks installed extension status without modifying it. Neither helper
installs, uninstalls or restarts Ghidra or modifies saved projects. If Windows
blocks the reviewed script under a policy that permits locally unblocked
scripts, use `Unblock-File` on that script (and `tools/test-parser.ps1` if
needed), not a system-wide policy change.

Install the newly reported ZIP via **File > Install Extensions** and restart
Ghidra. Import the newly generated `build/fixtures/synthetic-wolfboot.bin` as a
new program (use a new project or name rather than reopening a previous import).
Repeat the [Ghidra smoke test](docs/testing.md#ghidra-smoke-test) and run the
headless tests separately. The rebuild helpers do not establish GUI or
headless import success by themselves.

## Import a firmware image

1. Obtain a standalone plaintext signed wolfBoot image and its actual signing
   header size (`IMAGE_HEADER_SIZE`), target architecture and link/load address.
2. Create or open a Ghidra project. Select **File > Import File** and select the image.
3. Choose **wolfBoot Firmware Image** as the loader. Select the appropriate language
   and compiler specification. The container does not identify these.
4. Open importer **Options**. Enter the actual manifest header size (decimal or
   `0x` hexadecimal) and payload address (hexadecimal). Select **Map raw payload
   as executable** only if the payload is a raw executable binary. Optionally
   enter its entry address (hexadecimal, in the selected instruction mode).
   Optionally enter the absolute path of a trusted Ed25519 public key file in
   **Trusted Ed25519 public key file (optional)**. Leave blank for digest-only
   inspection. See [signature verification](docs/signature-verification.md).
5. Finish import. Open the program and examine the Memory Map. The
   `wolfboot_manifest` block is a non-executable overlay; `wolfboot_payload`
   begins at the selected payload address. Manifest fields have decoded comments.
   Double-click either block in Program Trees to view the import-time coverage
   and cryptographic field colors. See [digest coverage](docs/digest-coverage.md)
   for the legend, exact address mapping and acceptance steps. Green means
   signature verification succeeded against the explicitly selected key, not
   that the key is trusted or that the target will boot the image.
6. Use the ordinary Ghidra analysis workflow. For targets with vector tables or
   special instruction modes, apply the appropriate processor-specific analysis.

### Import defaults and companion files (Ghidra 12.2)

Ghidra 12.2 can pre-populate the initial Import Format and Language fields
and the Options dialog using a local companion file, including optional key and
plaintext export paths. Review the companion and its file paths before use.
The same configuration is read by the 12.2 headless importer and, explicitly,
by the standalone inspector. See [import configuration](docs/import-configuration.md)
for the complete format, precedence, remembering settings, and examples.
Ghidra 12.1.x retains its existing importer options and manual workflow.

Default import is data-only, at address zero if no address is supplied. Automatic
header inference assumes the file contains exactly one header and one payload;
it is not proof of the layout. For executable import and extraction, confirm the
actual header size explicitly. The loader intentionally rejects inconsistent
explicit sizes rather than interpreting trailing data as firmware. A padded or
truncated file can still resemble a standalone image if its boundary bytes are
padding; do not use inference to analyze flash dumps.

## Standalone parser and inspector

The parser and CLI require only JDK 21 or newer. No Ghidra installation, Gradle,
or network connection is needed for these commands. Run them from
`ghidra/wolfBoot` within the repository.

Linux / WSL Bash:

```bash
bash tools/inspect-wolfboot.sh firmware.bin
bash tools/inspect-wolfboot.sh firmware.bin --header-size 256 --extract payload.bin
```

Windows PowerShell:

```powershell
.\tools\inspect-wolfboot.ps1 firmware.bin
.\tools\inspect-wolfboot.ps1 firmware.bin --header-size 256 --extract payload.bin
```

Both wrappers locate the parser relative to the script and run the standalone
parser build and regression tests if the compiled inspector is missing.
Image and extraction paths are relative to the caller's current directory.
Quote paths containing spaces. Use `--help` to display wrapper usage.

To rebuild the parser after changing Java sources, or to invoke the Java CLI
manually, use the following commands from `ghidra/wolfBoot`.

Linux / WSL Bash:

```bash
bash tools/test-parser.sh
java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin
java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin --header-size 256 --extract payload.bin
```

Windows PowerShell:

```powershell
.\tools\test-parser.ps1
java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin
java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin --header-size 256 --extract payload.bin
```

Replace 256 with the actual header size. Extraction requires an explicit header
size and refuses to overwrite files. When repeating an extraction, choose a new
output filename or remove the previous extracted file after reviewing it.
Digest verification is opt-in for the inspector. Rebuild the parser after updating
sources (the wrappers do not rebuild an existing compiled inspector).

Linux / WSL Bash:

```bash
bash tools/test-parser.sh
bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-signed.bin --verify-digest --header-size 256
```

Windows PowerShell:

```powershell
.\tools\test-parser.ps1
.\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-signed.bin --verify-digest --header-size 256
```

With `--verify-digest`, only a digest match permits extraction, and any other
verification result exits with status 1. Without either verification option,
inspection and extraction retain their previous behavior. Ghidra checks the
digest at import and reports the result without changing mapping permissions.
A digest match alone is not signature authenticity or boot authorization.
Use `--verify-signature PUBLIC_KEY` to request signature verification, which
also checks the digest and requires a successful signature before extraction.
See [signature verification](docs/signature-verification.md) for public-key
formats, result semantics, examples, and acceptance instructions. Boot
authorization always remains `NOT CHECKED`.
See [digest verification](docs/digest-verification.md) for coverage, supported
scope, limitations, and the milestone acceptance procedure.

## Encrypted firmware

Select **wolfBoot Encrypted Firmware Image** manually in Ghidra, specify
the original cipher, key/IV file and header size, and optionally select a
trusted signing public key and unused plaintext export path. Alternatively,
use the standalone inspector to decrypt and verify before normal plaintext
import. See [encrypted firmware inspection](docs/encrypted-firmware.md)
for algorithm and key-file formats, commands for Windows and Linux, a complete
fixture exercise, upstream interoperability and sensitive-data precautions.

## Development

See [architecture](docs/architecture.md), [format](docs/image-format.md),
[testing](docs/testing.md), and [roadmap](docs/roadmap.md).
The [repository CI workflow](../../.github/workflows/ghidra-wolfboot.yml)
runs the parser on Windows and Linux and builds the extension on Linux.
Build output and Gradle caches remain local to this directory.

## Licensing and attribution

Project-authored ghidra-wolfBoot files are licensed under the GNU General Public
License, version 3 or (at your option) any later version (GPL-3.0-or-later).
See [LICENSE](LICENSE) for the complete GPLv3 text. Earlier versions made
available under Apache-2.0 remain available under their original terms.
The license applies to this extension, not unrelated components of its host
repository.

[wolfBoot](https://github.com/wolfSSL/wolfBoot) is a secure bootloader developed
by [wolfSSL Inc.](https://www.wolfssl.com/). ghidra-wolfBoot is an independently
developed Ghidra extension for inspecting wolfBoot firmware images. It is not
currently an official wolfSSL product.

Ghidra and the Gradle Wrapper retain their respective third-party licenses.
See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). No upstream wolfBoot or
Ghidra source files or binaries are bundled.


### Compiled firmware regression

The 408-byte RV32IM telemetry example adds real compiled startup and C
functions to the deterministic eight-byte vectors. The independently signed
and AES-256-CTR encrypted fixture is tested by the standalone suite and
Ghidra 12.2 headless suite. See [compiled firmware acceptance](docs/testing.md#compiled-and-application-firmware-acceptance)
for fixture and real-application testing, and [import configuration](docs/import-configuration.md)
for processor label defaults and explicit command-line overrides.
