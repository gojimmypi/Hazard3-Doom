<!--
README.md

Record provenance for upstream-signed regression fixtures.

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

# Recorded upstream-signed fixture

`riscv32-signed.bin` is an exact reconstruction of the 264-byte test image
produced on December 1, 2026, by the upstream wolfBoot C signing tool. The
manifest bytes were captured with `xxd -l 256 sample_v1_signed.bin`; the
eight-byte original payload was appended. The reconstructed full-file SHA-256
was checked against the original signer output. No private key or keystore
is included. This is disposable test firmware, not production firmware.

- wolfBoot tag: `v2.10.0`
- wolfBoot commit: `eb710fe1656f20addb736b5c205f18bf53fa2998`
- wolfSSL commit: `3c5eead44904df64e6a5a1f4ebdce377d35a849a`
- Other pinned submodules (not needed for routine fixture tests):
  - wolfCOSE: `f907071b10127f3ae2dd7719749a91b039ff04a1`
  - wolfHAL: `63cedc8e11bbecd116446732efb23d71ed8ce7db`
  - wolfHSM: `86dd6df04572b5d457da4a86f12750b93cf83bf4`
  - wolfPKCS11: `caeaaa5693ad7b4253d6bc585e642381033a6a87`
  - wolfPSA: `55ae0ec58cd2ef4c528f44e8466095550c16ca8a`
  - wolfTPM: `c3c0621333f6bf8795eace065b3903d54289adc8`
- Algorithm: Ed25519; hash: SHA-256; version: 1; partition: 1.
- Header: 256 bytes; payload: 8 bytes; raw timestamp: 1796161138.
- Payload bytes: `130000006f000000` (RISC-V NOP and self-branch).
- File SHA-256: `6a9602049b8b7e9ef297bb6e23dfd5687c99ce622fdbe8393aac9c1ad2385ce7`
- Payload SHA-256: `9f3b3048486c79cbc40d6d88b594fa04cee011972c99659f2cc4dc6aa0b3e459`
- Stored digest: `7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae`

The commands used in the disposable upstream checkout (Linux / WSL Bash):

```bash
make -C tools/keytools
./tools/keytools/keygen --ed25519 -g test-private.der
printf '\x13\x00\x00\x00\x6f\x00\x00\x00' > sample.bin
./tools/keytools/sign --ed25519 --sha256 sample.bin test-private.der 1
```

Regeneration with a new test key or timestamp produces different bytes. The
recorded fixture is fixed for regression testing and is covered by the
project-authored test material license (GPL-3.0-or-later). The signing tool
and its source are not distributed with this fixture.

The parser checks its provenance hash, structure, metadata and exact payload.
This is not signature verification or a statement of trust in its signing key.
