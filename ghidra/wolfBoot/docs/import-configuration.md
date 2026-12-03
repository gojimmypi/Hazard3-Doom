<!--
import-configuration.md

Document Ghidra import configuration and defaults.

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

# Import configuration (Ghidra 12.2)

This feature is new for Ghidra 12.2. The 12.1.x importer retains its previous
manual options and behavior. The standalone inspector has no Ghidra dependency
and accepts the new file format only when explicitly requested.

## Defaults and precedence

A plaintext image defaults to `auto` header size and data-only mapping at zero.
The encrypted loader defaults to a numeric header size of 256 bytes and `auto`
encryption algorithm. The header size is a convenience, not a discovered value;
confirm the actual signer configuration, especially for larger signature types.
Both loaders leave addresses blank unless configured. Entry and executable
mapping must be supplied only when appropriate for the linked payload. The
initial Format and Language fields can be pre-populated by a local companion
or remembered selection. Ciphertext has no reliable magic; the original manual
loader remains below Raw Binary. A separate 12.2-only loader, **wolfBoot
Encrypted Firmware Image (configured)**, is offered above Raw Binary only
for an explicit `format=encrypted` profile with a plausible size and valid
language/compiler IDs (if present). It does not claim ELF, MZ or WOLF magic.
The ordinary encrypted and Raw Binary formats remain available. Ghidra's other
higher-priority recognized formats retain their priority.

The order, from highest to lowest priority, is:

1. Explicit Format/Language choices, Options dialog edits, or headless arguments.
2. The complete image-specific companion profile, if present.
3. Previously remembered non-secret settings for the same file revision, loader,
   language and compiler specification (if opted in).
4. Generic built-in defaults.

The companion is a complete set of defaults, not a merge with saved preferences.
Missing fields use generic defaults. A malformed companion shows an error in the
header option instead of silently applying it; correct or remove the file and
reopen the import dialog, or explicitly correct the options. Ghidra still
validates the final options against the selected address space and image.

## Companion file name and format

For a local image named `firmware.bin`, place a file next to it named exactly:

```text
firmware.bin.ghidra-wolfboot.properties
```

ASCII `name=value` lines, blank lines and full-line `#` comments are supported.
Names are case-sensitive; duplicate or unknown fields, empty values, non-ASCII
text, symlinks and files larger than 4096 bytes are rejected. This intentionally
uses a strict subset of Java properties syntax (no escapes or continuations).

| Field | Meaning |
| --- | --- |
| `format` | Optional `plaintext` or `encrypted`; `encrypted` opts into configured encrypted discovery. Plaintext still requires a recognizable wolfBoot image. |
| `language` | Optional Ghidra language ID, e.g. `RISCV:LE:32:default`. Requires `compiler`. |
| `compiler` | Optional compiler spec ID, e.g. `gcc`. Requires `language`. Both IDs must match an installed pair for preferred selection. |
| `headerSize` | Decimal or `0x` hex byte count; `auto` only for plaintext inspection. |
| `payloadAddress` | Actual linked/runtime payload base, hexadecimal. |
| `bootPartitionAddress` | XIP partition start, hexadecimal; requires explicit `headerSize`, mutually exclusive with `payloadAddress`. |
| `entryAddress` | Optional actual entry, hexadecimal; requires executable mapping. |
| `executable` | `true` or `false` (default false). |
| `applyProcessorLabels` | `true` or `false` (default false); populate optional processor-defined labels. |
| `anchorProcessorLabels` | `true` or `false` (default true); keep processor labels at absolute addresses. |
| `encryptionAlgorithm` | Encrypted loader only: `auto`, `chacha20`, `aes128`, or `aes256`. |
| `trustedPublicKeyFile` | Optional public-key file reference for either loader. |
| `symmetricKeyFile` | Optional key/IV file reference for encrypted import. |
| `exportDecryptedImage` | Optional new output file for encrypted import. |

For example, an XIP image could use:

```properties
headerSize=256
bootPartitionAddress=0x08020000
entryAddress=0x08020100
executable=true
```

The payload base becomes `0x08020100`. This formula applies only when the
application executes directly after the header in the BOOT partition. On RAM
loaded systems use `payloadAddress` instead. The entry may differ from the
payload base; for a vector-table target it is usually the reset handler, not the
vector table itself. Confirm the linked entry and memory layout from the original
ELF or effective build configuration; do not assume `user_settings.h` alone
contains all effective defines. These values are analysis hints, not claims of
boot authorization.

The included AES-256 fixture has the companion
`src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties`:

```properties
format=encrypted
language=RISCV:LE:32:default
compiler=gcc
headerSize=256
payloadAddress=0x10000
entryAddress=0x10000
executable=true
encryptionAlgorithm=aes256
trustedPublicKeyFile=riscv32-signed-public.bin
symmetricKeyFile=aes256-test-key.bin
# Optional: uncomment and choose a new filename for each export.
# exportDecryptedImage=riscv32-aes256-decrypted.bin
```

The signed plaintext fixture also has a companion with `format=plaintext` and
the same RISC-V language/compiler. Profiles without these new fields continue
to supply Options defaults only. A format-only encrypted profile selects the
configured format in the GUI but still needs an explicit language; headless
automatic import requires a preferred language/compiler. An unknown installed
language/compiler is logged; no configured encrypted format is promoted.
A companion for the other format is ignored when that format is explicitly
selected. The language list remains editable; review addresses when changing
architecture. Profiles and remembered settings do not authenticate the image.

These addresses are only for that test fixture. For new firmware a build system
can generate the companion from the actual application linker and sign-tool
configuration. Automatic C-header/ELF parsing is not implemented.

## Automatic encryption selection

The enum registry defines stable algorithm IDs, key and IV sizes, alignment,
JCA cipher transformations and parameter construction. Its IDs populate the
Ghidra dropdown and are shared with the CLI and profile validator. The `auto`
selector filters supported modes by raw combined key/IV file length:

| Raw bytes | Current candidate |
| ---: | --- |
| 32 | AES-128-CTR |
| 44 | ChaCha20 |
| 48 | AES-256-CTR |

Exactly one match permits a decryption attempt; zero matches or multiple matches
require correction or explicit selection. Registry enumeration order never
resolves a collision. Explicit mode selections are also checked for key size.
Successful decryption still requires a valid manifest, expected length/padding,
matching SHA-256 and, when supplied, a verified signature. Size alone does not
identify an algorithm or authenticate plaintext. Future AEAD or other formats
may require additional tag, framing or verification logic, not just a new enum
entry. Signature algorithms remain independent of cipher selection.

## Remember settings

Select **Remember non-secret settings for this image** in the 12.2 Options dialog
(or `-loader-remember true` in headless). After successful loader completion the
selected format, language, compiler, header, addresses, executable flag, processor label options and cipher selection are saved in
Java user preferences under `ghidra-wolfboot/12.2/imports`, as the same validated
properties format. The preference key is a SHA-256 of the canonical path, size,
modification time, language/compiler and loader type; it is not a content hash
or authenticity check. An additional per-image discovery index records the most
recent opted-in format and language/compiler before the dialog is opened. Older
remembered profiles still supply Options defaults for their original selection
but gain discovery metadata only after a successful opt-in import. A changed path, size or modification time normally
requires a fresh profile. No defaults are shared across unrelated firmware.
When a remembered profile is found the checkbox is initially checked. Clear it
(or pass `-loader-remember false`) and complete a successful import to remove
that remembered profile and its matching discovery index. A companion still takes precedence, so remove or edit
it separately if desired. Preference failures are logged without blocking an
otherwise valid import.

The three optional file properties pre-populate the file fields. They are
literal relative paths with forward slashes, resolved against the directory
containing the companion file, not the process working directory. Parent
segments may refer to other directories; review the resolved paths before use.
Absolute paths, backslashes and drive or URI prefixes are rejected in companions.
Explicit GUI edits and CLI arguments can still use native absolute paths.

The resolved paths are ordinary editable importer options. No separate approval
checkbox or Ghidra headless approval argument is required. Review the signing
key independently, verify the symmetric key file, and confirm or clear the
export destination before importing. Import only from companion files you trust,
including during unattended headless imports: a configured export can write
plaintext to disk. Neither key contents, key paths nor export destinations are
saved by Remember. A companion file is not a trust anchor; a signature checked
against an attacker-supplied key is not evidence of an independently trusted
signer. Do not commit production key material or disclose sensitive paths. The
fixtures contain only public test vectors.

The previous `-loader-approveProfilePaths` option has been removed. The
standalone inspector retains its explicit `--use-profile-paths` opt-in.

The optional export remains blank unless configured or entered. Existing files
are never overwritten; choose a new filename or clear the export field for repeat
imports. The Browse buttons start in the image directory. Local archive members
and nonlocal providers do not receive local sibling defaults.

## Quick GUI example (12.2)

1. Import `src/test/fixtures/riscv32-aes256-encrypted.bin`.
2. Confirm **wolfBoot Encrypted Firmware Image (configured)** and `RISCV:LE:32:default:gcc` are already selected. Without a profile, select the ordinary encrypted loader and language manually.
3. Open Options. Confirm header `256`, payload and entry `0x10000`, executable
   checked and cipher `aes256` from the companion.
4. Review the pre-populated `aes256-test-key.bin` and independently verified
   `riscv32-signed-public.bin` paths. Edit or clear unwanted paths.
5. Optionally check Remember; leave export blank for normal analysis.
6. Import and verify `Integrity: MATCH`, `Authenticity: VERIFIED`, and
   `Boot authorization: NOT CHECKED` in the manifest. Verify payload mapping.

## Headless example (Linux / WSL Bash)

Run from the extension directory after installing the 12.2 build. Ensure
`GHIDRA_INSTALL_DIR` refers to the native Linux distribution and JDK 25 is active.
The companion provides format, language, compiler, addresses, header, executable flag, cipher and both test-key paths. Review the companion before running:

```bash
mkdir -p build/headless
"$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-profile \
    -import src/test/fixtures/riscv32-aes256-encrypted.bin \
    -noanalysis -deleteProject
```

## Headless example (Windows PowerShell)

Run from the extension directory with `GHIDRA_INSTALL_DIR` set to the native
Windows 12.2 installation and JDK 25 active:

```powershell
New-Item -ItemType Directory -Force build/headless | Out-Null
& "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-profile `
    -import src/test/fixtures/riscv32-aes256-encrypted.bin `
    -noanalysis -deleteProject
```

Add `-loader-decryptMode auto` to override the companion cipher or
`-loader-remember true` to retain the successful options. Explicit loader,
processor, cipher, mapping and file arguments remain available. To force the original manual loader, specify
`-loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc`.

## Processor-defined labels and CSR memory

The two existing Ghidra checkboxes can be set in the companion without adding
any visible options. Defaults are `applyProcessorLabels=false` and
`anchorProcessorLabels=true`; older profiles use these same defaults. Explicit
GUI selections and headless `-loader-applyLabels true` and
`-loader-anchorLabels false` override the profile. The effective values are
recorded in the import summary and manifest annotation. Required processor
labels may still appear with optional labels disabled. In RISC-V the `csr`
block represents Ghidra's processor control/status register address space,
not bytes from the signed image. It can account for 16,384 additional mapped
bytes and many uninitialized `??` entries. Do not use total program memory
size as the firmware payload length. These settings do not affect integrity
or signature verification.

## Fully explicit headless imports (no companion required)

These alternatives specify all mapping, format, cipher and key inputs. To
verify the no-companion case, use a copy of the encrypted binary in a fresh
location without an adjacent properties file. The key paths still refer to
our original fixture directory. Do not copy the companion into that location.

WSL Bash:

```bash
mkdir -p build/headless
cp src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
"$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-explicit \
    -import build/headless/manual-aes256.bin \
    -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc \
    -loader-headerSize 256 -loader-payloadAddress 0x10000 \
    -loader-entryAddress 0x10000 -loader-executable true \
    -loader-decryptMode aes256 \
    -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
    -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
    -noanalysis -deleteProject
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force build/headless | Out-Null
Copy-Item src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
& "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-explicit `
    -import build/headless/manual-aes256.bin `
    -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc `
    -loader-headerSize 256 -loader-payloadAddress 0x10000 `
    -loader-entryAddress 0x10000 -loader-executable true `
    -loader-decryptMode aes256 `
    -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
    -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
    -noanalysis -deleteProject
```

A hybrid invocation can omit mapping and selection arguments when an applicable
companion supplies them, while retaining explicit `-loader-publicKey` and
`-loader-decryptKey` overrides. Configuration is optional, not a dependency.

## Standalone inspector

The inspector deliberately does not discover adjacent profiles automatically.
Use `--ghidra-config FILE` explicitly. It uses the same syntax and validation;
mapping fields are validated but not used to map memory in the CLI. Format must
match the requested plaintext/decryption operation; language/compiler are
syntax-checked but not resolved against Ghidra installations by the standalone CLI. Explicit
`--header-size` and `--decrypt` override the profile. File paths in an explicitly
selected profile are ignored unless `--use-profile-paths` is supplied. With that
flag, all three paths are available and explicit path arguments override them.
For encrypted input a key and a new output path are still required, either via
approved properties or explicit arguments. A profile alone never initiates
decryption or export. `--decrypt auto` also works without a profile when the
header is given.

Linux / WSL Bash, from the extension directory:

```bash
bash tools/test-parser.sh
mkdir -p build/fixtures
bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-aes256-encrypted.bin \
    --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties \
    --use-profile-paths \
    --decrypted-image build/fixtures/profile-decrypted.bin
```

Windows PowerShell, from the extension directory:

```powershell
.\tools\test-parser.ps1
New-Item -ItemType Directory -Force build/fixtures | Out-Null
.\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin `
    --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties `
    --use-profile-paths `
    --decrypted-image build/fixtures/profile-decrypted.bin
```

Use a new output filename for each test run. See [testing](testing.md) for
regression coverage and native acceptance.
