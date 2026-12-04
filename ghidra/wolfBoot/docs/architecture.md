<!--
architecture.md

Describe extension architecture, parser boundaries, and loader design.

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

# Architecture

## Layers

- `wolfboot.format`: bounded little-endian format parser, tag registry, immutable
  image model, independent streaming digest verifier and Ed25519 signature
  verifier. Does not depend on Ghidra.
- `wolfboot.io`: random-access file adapter for the independent parser.
- `wolfboot.cli`: standalone inspector and streaming extraction of the original
  payload; no duplicate parser implementation.
- `wolfboot.loader`: Ghidra ByteProvider adapter, native loader lifecycle, import
  options and memory blocks. Manifest annotations use byte arrays and decoded
  comments so a big-endian payload language cannot misinterpret header integers.
  Digest coverage is mapped from verifier file ranges onto the actual blocks
  using Ghidra's persistent Listing color range map; no GUI service is required.
  Separate value-only colors use parsed TLV offsets and the shared verification
  results, without rehashing or changing memory permissions.

- `wolfboot.inspector`: read-only Ghidra snapshot adapter and dockable
  ProgramPlugin; reuses `WolfBootInspectorModel` in `wolfboot.format` to
  present original header bytes and allow-listed historical plate-comment
  fields. The adapter validates file-backed mappings before navigation.
  No verification, key access, export or program mutation occurs in the UI.

Input bytes are not modified. Original file data is stored using Ghidra FileBytes;
manifest memory is a non-executable overlay in OTHER space. Runtime placement is
explicit, not derived from the manifest address. Data-only mode maps the payload
without execute permission. Processor-defined analysis still belongs to Ghidra.

The parser limits a header to 1 MiB and 16,384 TLVs. These are resource limits for
this implementation, not asserted wolfBoot format limits. Payload sizes are
unsigned 32-bit values represented as Java long. The parser reads only the header.
The CLI extracts and the verifier hashes payloads with 64 KiB chunks; Ghidra
verifies the original FileBytes snapshot using the same verifier.

The parser is deliberately stricter than individual target lookup functions. A
successful parse is not evidence of a valid signature, correct target configuration,
or boot authorization. Duplicate tags are preserved, with first-match lookup and
an ambiguity warning. All ambiguity warnings disable executable import. Delta and
possible compression markers also disable executable import. Unknown TLVs remain
visible. Nested ELF/FIT detection is not implemented; the operator must select data
mode for those payloads. Unknown future transforms cannot be inferred safely.

## Dependencies and compatibility

Target Ghidra 12.1.3/JDK 21 and Ghidra 12.2/JDK 25 with separate archives
using Gradle 9.1.0. Version-specific loader option adapters handle the 12.1.x
constructor API and 12.2 typed builders and command-line option parsing.
The parser itself compiles with Java 21. No native or extra Java library is required. The build uses
Ghidra's installed `support/buildExtension.gradle`; extension.properties version
is substituted with the Ghidra version by that script. Project development
version is 0.1.0-dev, independent of Ghidra's extension compatibility version.

## Verification boundary

Structure, digest integrity, signature validity, trusted key selection and target
authorization are separate properties. Digest consistency uses Java MessageDigest;
signature verification uses Java KeyFactory and Signature with a user-supplied
Ed25519 public key. The shared signature verifier invokes the digest verifier
first and checks the raw public-key fingerprint before verifying the binary
digest. Only result metadata and the fingerprint are persisted; no trust store
is inferred from embedded key digests. Other algorithms and wolfBoot
library-mode comparison remain future work. Never include private signing keys
or persist symmetric keys. Offline decryption uses the JCA cipher provider and
a private staged plaintext snapshot; the existing parser and verification code
validate it before export. The native `WolfBootEncryptedLoader` is a lower-priority
manual fallback than Raw Binary, not a detector. It adapts the original
`ByteProvider` to the shared bounded decryption source, checks cancellation,
and invokes the same mapping and verification method as `WolfBootLoader`.
The program database stores decrypted file bytes; its executable path and
full-file hashes identify the ciphertext source. The manifest and import log
explain this distinction. Key paths have no persistent option state and key
contents are not stored in program metadata. A separate plaintext export is
optional. See [encrypted firmware](encrypted-firmware.md).
