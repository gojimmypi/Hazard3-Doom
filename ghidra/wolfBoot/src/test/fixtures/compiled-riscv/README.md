<!--
Copyright (C) 2026 gojimmypi
SPDX-License-Identifier: GPL-3.0-or-later
-->

# Compiled RISC-V firmware test vectors

This is an architecture-specific static-analysis fixture, not a firmware
build for a particular board. It includes a freestanding RV32IM startup,
checksum and sample functions, a processing loop and initialized data.
The payload is linked at 0x10000; the entry is 0x10000. The stack pointer
is initialized to a demonstration RAM address, 0x20000. No physical-device
execution or boot authorization is claimed. The extension remains generic.

The recorded vectors were produced with Clang/LLD 17.0.0 and OpenSSL 3.5.5.
The test generator creates a wolfBoot-compatible 256-byte manifest using the
same field offsets as the existing upstream fixture, signs the binary SHA-256
digest using pure Ed25519, and encrypts the padded signed image using OpenSSL
AES-256-CTR. This is an independent vector, not output from the upstream
wolfBoot signing executable. The existing upstream-signed fixtures remain
in the suite for interoperability testing.

| File | Bytes | SHA-256 |
|---|---:|---|
| `telemetry-payload.bin` | 408 | `08e0e63c50d9fc7f7a1058f49c6ed0c43eb381af55d2fb355a2df70e451d6be6` |
| `telemetry-signed.bin` | 664 | `74f899ecc30f22611f31901d05b191a3060f0fa9b81265c54815abdfebf1663f` |
| `telemetry-aes256-encrypted.bin` | 672 | `fe992c8d471a28ac2ee1c06471d5cfe106ef6581afcd6baaf411c1b2db5453f9` |
| `telemetry-public.bin` | 32 | `95ac2e2e7b9f38910737f85255ec890e21b5e0c515cafc784c21f3f069e0718a` |
| `telemetry-aes256-test-key.bin` | 48 | `5be6de840349273004cd3d32acbe7801f9bbfdf929617c127cbee774b1a8da6f` |

All key material is for testing only. The temporary private key used to sign
this vector was discarded. The symmetric key file contains 32 key bytes and
16 IV bytes. Never use these keys for production firmware.

Regenerate new vectors in a new directory using WSL/Linux Bash:

```bash
python3 src/test/fixtures/compiled-riscv/generate.py build/compiled-riscv-new
```

The generator requires Clang with a RISC-V target, LLD and OpenSSL 3. Each run
creates fresh keys, so signed and encrypted byte hashes change. Ordinary
regression runs use the recorded binaries and require no external signer or
cross-compiler. The supplied companion enables processor labels and disables
anchoring to exercise both non-default values.
