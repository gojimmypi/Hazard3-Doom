<!--
digest-coverage.md

Document Listing coverage colors and acceptance tests.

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

# Digest-covered byte ranges in Ghidra

## Scope and legend

The loader applies persistent Listing background colors automatically during a
fresh import. It uses the ranges from the existing digest verifier, not a
second hash implementation. The colors describe original imported FileBytes,
not subsequently patched memory. Blue and amber describe only the digest
input ranges. Separate colors on cryptographic values describe the corresponding
comparison or signature result. None establishes key provenance, boot
permission, or safety of execution. Boot authorization remains NOT CHECKED.
Memory permissions do not depend on these results.

| Digest result | Listing coverage color | Meaning |
| --- | --- | --- |
| MATCH | Blue (`#C9D8F5`) | Bytes included in the completed matching hash |
| MISMATCH | Amber (`#F5D7A3`) | Bytes included in the completed nonmatching hash |
| UNSUPPORTED or ERROR | None | No completed hash to display |

The stored digest TLV, signature TLV and remaining header padding are excluded
from the hash input. Covered padding before the digest TLV is blue or amber.
The following additional colors apply only to value bytes, not the two-byte
type or two-byte length fields. Uncolored bytes are not necessarily invalid.

| Field result | Value color | Meaning |
| --- | --- | --- |
| SHA-256 MATCH | Lavender (`#DCCEF3`) | Stored digest matches the computed digest |
| Ed25519 VERIFIED | Green (`#C4E5CF`) | Signature verified against the supplied key |
| Ed25519 INVALID_SIGNATURE | Red (`#F4C4C4`) | Signature did not verify after successful digest and key-hint checks |
| Digest MISMATCH, UNSUPPORTED or ERROR | None on digest value | No matching digest value |
| Signature NOT CHECKED, KEY_MISMATCH, INTEGRITY_FAILED, UNSUPPORTED or ERROR | None on signature value | No completed signature verdict |

A wrong key is not an invalid signature. Green is relative to the supplied
key, not evidence that a device trusts that key. The public-key hint remains
blue/amber if it is part of the original hash input.
The legend in the manifest plate comment and import log records the result at
import. Ghidra user colors can subsequently be changed or cleared; the legend
is not a live description of such changes.

## Mapping

For the recorded genuine SHA-256 fixture imported with a payload base of
`0x10000`, the exact colored addresses are:

| Source file range (exclusive end) | Listing addresses (inclusive end) | Bytes |
| --- | --- | --- |
| `[0x0, 0x54)` | `wolfboot_manifest::00000000` through `wolfboot_manifest::00000053` | 84 |
| `[0x100, 0x108)` | `ram:00010000` through `ram:00010007` | 8 |

The header from offset `0x54` through `0xff` is outside digest coverage.
For a matching digest, the stored value at `0x58` through `0x77` is lavender.
If the signature was verified, its value at `0x80` through `0xbf` is green;
if invalid, it is red. Otherwise the signature value is uncolored. The digest
and signature TLV framing and excluded padding remain uncolored. Ghidra's
processor-defined register blocks (such as RISC-V CSR) remain uncolored.
A verified fixture therefore has 92 blue, 32 lavender and 64 green bytes.

`WolfBootDigestCoverage` maps each half-open range to an inclusive address
range relative to the corresponding actual memory block. It validates range
bounds and order before setting any colors. It does not use a flat runtime
address for the header, convert long offsets to int, or iterate over individual
payload bytes. The Ghidra 12.1.3
[Listing color model](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.3_build/Ghidra/Features/Base/src/main/java/ghidra/app/util/viewer/listingpanel/PropertyBasedBackgroundColorModel.java)
reads the persistent integer range map also used by the
[ColorizingService provider](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.3_build/Ghidra/Features/Base/src/main/java/ghidra/app/plugin/core/colorizer/ColorizingServiceProvider.java).
The loader writes that map in the normal import transaction without a GUI
service dependency. The existing loader does not support loading into existing
programs, so the update does not recolor previously imported programs.

## GUI acceptance

Rebuild and install the updated extension, then restart Ghidra. Import a new
copy of `src/test/fixtures/riscv32-signed.bin` using the wolfBoot loader,
RISC-V little-endian 32-bit default language, gcc, explicit header size 256,
payload and entry addresses `0x10000`, and executable mapping enabled.

1. Leave the public-key option empty. Confirm MATCH and the blue coverage
   legend in the Import Results Summary.
2. Open the new program. Double-click `wolfboot_manifest` in Program Trees.
   Click in the Listing to clear any selection that masks the background.
   Confirm blue from offset 0 through 0x53 and lavender at 0x58 through 0x77.
   The digest type/length at 0x54 through 0x57, signature TLV and excluded
   padding must retain the normal background when no public key is supplied.
3. Double-click `wolfboot_payload`. Both RISC-V instructions should have blue
   backgrounds; unrelated processor-defined memory must not be colored.
4. Save and close the program, then reopen it. Confirm the colors and legend
   persist. The original-file result is not recomputed by reopening the program.
5. Repeat with `build/fixtures/synthetic-wolfboot.bin` generated by the rebuild
   helper. Expect MISMATCH and amber over header offsets 0 through 0x21 and
   both payload instructions. The digest TLV at 0x22 must not be colored.
6. Import `build/fixtures/unsupported-sha384.bin` using the same options.
   Expect UNSUPPORTED (SHA-384), a no-coverage legend and no colors.
7. Import the genuine fixture again, supplying the absolute path of
   `src/test/fixtures/riscv32-signed-public.bin` in the trusted public-key
   option. Expect green at 0x80 through 0xbf, with the blue and lavender
   ranges unchanged. Do not import the public key as a program.
8. Import the independent OpenSSL fixture and use the negative image/key
   combinations in [signature verification](signature-verification.md).
   For a wrong key expect blue and lavender only; for a corrupt signature
   expect blue, lavender and red; for a tampered payload expect amber only.
   Check the manifest legend and save, close and reopen a keyed import.

Ghidra's current-location/selection background can mask the actual range color.
Move the cursor outside the field when inspecting its color. The manifest
plate comment records the import-time result and the color legend.

These are fixed light-background colors; appearance can vary with the theme
and selections. Ghidra Listing background colors are editable using the
standard Colors context menu; do not treat any applied color as a trust marker.
Previously imported programs must be freshly imported to obtain these annotations.

## Automated acceptance

The existing headless smoke test and all four architecture tests now check
both coverage colors and exact address sets, including excluded bytes and the
x86-64 runtime address above 4 GiB. The five keyed imports additionally check
exact digest/signature value colors and the absence of unexpected colors.
The existing PASS markers are unchanged;
all assertions must succeed before those markers are printed. Existing
standalone digest tests remain unchanged. Optional genuine fixtures generated
with the pinned ordinary Ed25519/SHA-256 signer layout are expected to have
header prefix length 0x54, as in the recorded fixture.

Windows PowerShell (extension directory, after reinstalling the extension):

```powershell
.\tools\test-parser.ps1
.\tools\test-headless.ps1
```

Native Linux Bash (extension directory, with native Ghidra installed):

```bash
bash tools/test-parser.sh
bash tools/test-headless.sh
```

Both standard wrappers now include the unsupported-algorithm case, for a total
of eleven headless imports. To run just that case separately, generate its
synthetic fixture and use the installed extension script with the `unsupported`
argument. Use a disposable project directory that did not previously exist.

Windows PowerShell:

```powershell
$run = Join-Path (Get-Location) ('build/coverage-' + [Guid]::NewGuid().ToString('N'))
.\tools\test-parser.ps1 -FixtureDir $run
& "$env:GHIDRA_INSTALL_DIR\support\analyzeHeadless.bat" $run wolfboot-unsupported `
    -import (Join-Path $run 'unsupported-sha384.bin') -loader WolfBootLoader `
    -processor RISCV:LE:32:default -cspec gcc -loader-headerSize 256 `
    -loader-payloadAddress 0x10000 -loader-entryAddress 0x10000 `
    -loader-executable true -noanalysis -deleteProject `
    -postScript CheckWolfBootImport.java unsupported
if ($LASTEXITCODE -ne 0) { throw 'Headless import failed' }
```

Native Linux Bash:

```bash
mkdir -p build
run=$(mktemp -d "$(pwd)/build/coverage.XXXXXXXX")
bash tools/test-parser.sh "$run"
"$GHIDRA_INSTALL_DIR/support/analyzeHeadless" "$run" wolfboot-unsupported \
    -import "$run/unsupported-sha384.bin" -loader WolfBootLoader \
    -processor RISCV:LE:32:default -cspec gcc -loader-headerSize 256 \
    -loader-payloadAddress 0x10000 -loader-entryAddress 0x10000 \
    -loader-executable true -noanalysis -deleteProject \
    -postScript CheckWolfBootImport.java unsupported
```

Require `PASS: wolfBoot unsupported digest has no coverage colors` and no
`REPORT SCRIPT ERROR:` lines in the headless output. A zero launcher exit
alone does not establish script success.

Coverage coloring passed Windows and Linux headless checks and native Windows
GUI acceptance at commit `0a03ddc6e345273b6c9c55d007060419f73f513e`. The
signature milestone passed at `b05be1b3d9d6354090acbe83908dbe4fdc228c10`.
The field-color update retains the coverage colors and adds separate value
colors. Its native Windows GUI/headless and Linux CI acceptance passed at
`ca0cf9f723abbc5291fc8479e1f8f33413d4942a`; see
[signature verification](signature-verification.md).
