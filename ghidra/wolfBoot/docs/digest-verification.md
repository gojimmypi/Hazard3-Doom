<!--
digest-verification.md

Document digest verification, coverage, scope and acceptance tests.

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

# Firmware digest verification

## Reference implementation

The reference is wolfBoot v2.10.0, commit
`eb710fe1656f20addb736b5c205f18bf53fa2998`. The following source was reviewed
at that exact commit:

- [tools/keytools/sign.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/sign.c#L1796-L2032):
  `make_header_ex` computes the key hint separately, hashes the serialized
  header prefix including alignment bytes, then reads the declared firmware
  bytes. The digest TLV is appended after finalization, before the signature.
- [src/image.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/image.c#L1092-L1193):
  `header_sha256` locates the digest value and subtracts the four TLV framing
  bytes to find the exclusive end of the header hash; `image_sha256` then
  hashes the firmware bytes, including a partial final block.
- [src/image.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/image.c#L1225-L1414):
  `header_sha384`, `image_sha384`, `header_sha3_384`, and `image_sha3_384`
  follow the analogous ordinary-image range rule with distinct algorithms.
- [src/libwolfboot.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/libwolfboot.c#L1267-L1337):
  `wolfBoot_find_header` scans aligned TLVs, skips erased padding, stops at
  an end marker, checks bounds, and returns the first matching value.
- [src/image.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/image.c#L1837-L1859):
  `wolfBoot_verify_integrity` checks the digest length, computes the image
  hash and compares it with the embedded value. Authenticity and partition
  authorization are separate checks.

For an ordinary standalone plaintext file, with digest TLV start D, header
size H and declared payload size P, hash the following ranges in order:

1. `[0, D)`
2. `[H, H + P)`

The stored digest TLV (including its type and length), subsequent signature,
and remaining header padding are excluded. Never hash reconstructed TLVs.
This differs from a payload-only digest or a full-file identity hash.

The recorded genuine fixture has D = 0x54, H = 0x100, P = 8. Its expected
SHA-256 digest is
`7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae`.
See `src/test/fixtures/README.md` for its provenance. No private key is needed.

## Implementation scope

`wolfboot.format.WolfBootDigestVerifier` uses Java MessageDigest and the
existing Source interface. It re-parses a bounded raw header snapshot and
checks consistency with the caller's parsed manifest. The raw header prefix
is hashed directly, and the payload is streamed in chunks of at most 64 KiB
with long offsets. The header remains limited to 1 MiB by the parser. Source
length and raw header are rechecked after hashing. Short reads and I/O errors
cannot yield MATCH. The caller must provide a stable source: these checks do
not provide a transactional snapshot of a concurrently modified payload.
Keep the input file unchanged throughout inspection and extraction.

Only SHA-256 (HDR_SHA256, 0x0003, 32 bytes) is enabled in this milestone.
SHA-384 (0x0014) and SHA3-384 (0x0013) are recognized distinctly, but return
UNSUPPORTED until genuine upstream vectors and negative cases are validated.
Ordinary feature-zero images, including unsigned manifests, can be checked.
Duplicate TLVs, parser warnings, special feature bits, secondary signature,
policy, certificate, delta and other reserved special TLVs are declined.
The signature must follow the digest, and other metadata must precede it.
Custom TLVs in the ordinary prefix are hashed as raw bytes. A device-tree
hint does not verify an external device tree. This is not a recursive payload
parser. Encrypted, transformed, nested, compressed and partition/trailer
formats are outside the supported interpretation; opaque payload content is
not classified or decoded. Inference assumes an exact standalone plaintext
file. Prefer the explicitly configured header size when known.

| Result | Meaning |
| --- | --- |
| MATCH | Computed hash equals the untrusted embedded digest. |
| MISMATCH | Hash completed but differs from the embedded digest. |
| UNSUPPORTED | Ambiguity, unvalidated algorithm or special configuration. |
| ERROR | Inconsistent source, read failure or unavailable hash implementation. |
| NOT CHECKED | CLI verification was not requested. |

Malformed images can be rejected by the parser before verification. Completed
hash results include algorithm, stored and computed digest, and two half-open
file-offset ranges. No range is described as authenticated. Anyone can replace
both a payload and its digest. Digest verification alone does not check
signature authenticity or boot authorization. Optional Ed25519 verification
uses the same digest calculation (see [signature verification](signature-verification.md)).
No encryption or new executable mapping policy is implemented. See
[digest coverage](digest-coverage.md) for import-time Listing colors based on
these exact ranges.

## CLI and Ghidra behavior

Use `--verify-digest` in addition to the existing inspector options. The flag
can occur before or after option/value pairs. Exit status 0 indicates a
successful requested check (and extraction if requested). Exit status 1
indicates a non-match, declined check, parse/I/O/argument error, or failed
extraction. A failed requested check does not create an extraction target.
Without the flag, existing inspection and extraction are unchanged. Extraction
always requires an explicit header size and a new output path.

The Ghidra loader checks the original FileBytes stored at import, using the
same verifier. Manifest plate comments and import logs contain the digest
result and range data, with authenticity NOT CHECKED unless an explicit key
is selected. Boot authorization is always NOT CHECKED. This is
an import-time result, not a live check of subsequently patched memory. The
result does not change the existing data/executable mapping policy. The loader
checks cancellation between reads. Malformed input remains subject to normal
parser and import validation.

## Acceptance procedure

Run from the extension directory. Rebuild standalone classes before using
an existing inspector wrapper.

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

Expect the original 36 regression checks (including 1000 mutations), 11
upstream-signed fixture checks, and the additional digest verification PASS
line. The genuine CLI result must show MATCH, the known digest, ranges
`[0x0, 0x54)` and `[0x100, 0x108)`, and NOT CHECKED for authenticity and boot
authorization. Negative tests include covered-byte, signature and stored-digest
changes, ambiguous or unsupported manifests, short reads, changing length,
header consistency, streaming chunk boundaries and CLI extraction protection.

On native Windows, run `tools/rebuild.ps1` in PowerShell, explicitly install the
new extension archive, restart Ghidra and run `tools/test-headless.ps1`. In
Linux CI, `gradle --no-daemon check buildExtension` and the existing headless
workflow perform the corresponding checks. Confirm the genuine RISC-V import
reports MATCH, the three synthetic architecture imports report MISMATCH, and
all architecture layout/disassembly checks still pass. Optional genuine signed
additional-architecture fixtures should instead report MATCH. The synthetic
smoke test must also report MISMATCH in its manifest metadata.

Digest verification acceptance passed on Windows and Linux at commit
`a9c3119c2b8e081a221540e3fe9125b7946abe81`, including native Windows GUI
import and persistent manifest annotations. Coverage coloring subsequently
passed at commit `0a03ddc6e345273b6c9c55d007060419f73f513e`.
