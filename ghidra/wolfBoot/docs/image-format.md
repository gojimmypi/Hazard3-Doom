<!--
image-format.md

Document the wolfBoot firmware image format and upstream reference sources.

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

# wolfBoot image format reference

Baseline: wolfBoot v2.10.0. Source references:

- [wolfboot.h](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/include/wolfboot/wolfboot.h)
- [wolfBoot_find_header](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/src/libwolfboot.c)
- [sign.c](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/tools/keytools/sign.c)
- [image.c](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/src/image.c)
- [Signing.md](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/docs/Signing.md)
- [library mode](https://github.com/wolfSSL/wolfBoot/blob/v2.10.0/docs/lib.md)

## Standalone plaintext images

| Offset | Content |
| --- | --- |
| 0 | ASCII WOLF (`57 4F 4C 46`) |
| 4 | Payload length, unsigned little-endian 32-bit |
| 8 | Manifest TLVs and padding |
| Header size | Payload, declared number of bytes |

The header size is an external configuration value. For the exact standalone
case only, file length minus declared payload length is a candidate. This initial
implementation rejects explicit sizes inconsistent with the file length and
requires a confirmed size for executable mapping and CLI extraction.

TLV type and length are little-endian 16-bit integers. An ordinary field has
four bytes of framing followed by its value. At an aligned image base, the target
lookup stops on a zero type, skips a low byte of FF or an odd offset, and checks
field lengths against the configured header boundary. It returns the first match.
The initial inspector requires normal erased padding after the manifest (zero
padding is allowed following an explicit end marker), and rejects incomplete
nonpadding fragments. It retains all decoded TLVs including duplicates.

`HDR_IMG_TYPE` is 0x0004, not 0x0030 as found in an older documentation example.
The high byte identifies authentication (0xFF means unsigned); the next nibble
contains features and the low nibble identifies the partition. Delta uses feature
value 0xD0; hybrid signing may use 0x80. See `WolfBootFormat.java` for the full
baseline registry. 0x0034 and 0x0035 are reserved for command line and device-tree
digest respectively. Tags 0x0008 through 0x000A are treated conservatively as
possible transformed-payload indicators, without assigning v2.10.0 meanings.

The recognizer requires version, image type, one supported digest type, and a
nonempty signature when the authentication field is not unsigned. It validates
known fixed lengths, but does not validate cryptographic encodings or require
algorithm-specific signature sizes. Timestamp is optional. Strict recognition
may reject unusual or future formats that an upstream target can interpret.

## Digest verification and deferred work

The ordinary digest covers the raw bytes preceding the digest TLV and the
declared payload, not the entire file. See [digest verification](digest-verification.md)
for the pinned source review and SHA-256 verification scope. Signing and encryption are distinct: encryption can obscure the
magic and the entire manifest. The shared decryption tool supports ordinary
ChaCha20 and AES-CTR sign-tool packages with explicit mode, key/IV and header
size. See [encrypted firmware inspection](encrypted-firmware.md) for the precise
counter and FF padding rules. Native encrypted import requires explicit loader
selection; automatic ciphertext recognition and full flash partition imports
remain unsupported.
