<!--
encrypted-firmware.md

Document offline decryption of ordinary wolfBoot update packages.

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

# Encrypted firmware inspection

## Scope

The standalone inspector and the explicitly selected **wolfBoot Encrypted
Firmware Image** loader can decrypt complete ordinary update packages produced
by the wolfBoot signing tool's `--encrypt` option. Automatic ciphertext
recognition is not possible: the magic, length and manifest are encrypted,
and the file does not identify the encryption mode. The encrypted loader is
listed after Raw Binary and must be selected manually unless a 12.2 companion
profile or remembered selection opts into the configured encrypted loader. See
[import configuration](import-configuration.md).

Use the exact algorithm, binary key/IV file and configured header size from
packaging the image. The decryption operation requires SHA-256 digest MATCH;
if a signing public key is supplied (CLI `--verify-signature PUBLIC_KEY`), it additionally requires
Ed25519 signature VERIFIED. A digest-only export does not establish authenticity.
No private signing key is needed. No device boot authorization is performed.
Digest-only export does not add a signature to an unsigned image.
Other digest algorithms, delta reconstruction, hybrid signatures, partition
trailers, flash dumps, hardware/PKCS#11 key identifiers and other encryption
formats are outside this scope. The verifier's existing manifest restrictions
apply; the caller must identify the ordinary standalone image configuration.

## Pinned implementation reference

The reference is wolfBoot v2.10.0, commit
[`eb710fe1656f20addb736b5c205f18bf53fa2998`](https://github.com/wolfSSL/wolfBoot/tree/eb710fe1656f20addb736b5c205f18bf53fa2998),
with wolfSSL submodule `3c5eead44904df64e6a5a1f4ebdce377d35a849a`.
See [`make_header_ex()` in sign.c](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/sign.c),
[`wolfboot.h`](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/include/wolfboot/wolfboot.h),
[encrypted partitions](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/docs/encrypted_partitions.md)
and [wolfCrypt AES-CTR](https://github.com/wolfSSL/wolfssl/blob/3c5eead44904df64e6a5a1f4ebdce377d35a849a/wolfcrypt/src/aes.c).
The signer writes the complete signed image first, then encrypts from file
offset zero. The header is not a cleartext envelope.

| Inspector mode | Signer option | Key bytes | IV/nonce bytes | Total key file bytes | Final padding |
| --- | --- | ---: | ---: | ---: | --- |
| `chacha20` | `--chacha` (default) | 32 | 12 | 44 | None |
| `aes128` | `--aes128` | 16 | 16 | 32 | FF to 16-byte boundary |
| `aes256` | `--aes256` | 32 | 16 | 48 | FF to 16-byte boundary |

The binary key file is exactly key followed by nonce/IV, not a DER-encoded
object, hex text, password, Ed25519 key or keystore. ChaCha20 starts at block
counter zero; AES uses the supplied 128-bit IV as the initial counter and
increments the counter in big-endian order. AES-CTR has no PKCS#7 padding;
the signer adds zero to fifteen `0xFF` bytes before encryption. Only those
transport padding bytes are removed, using the explicit header size and
little-endian declared payload size. An already aligned image adds no padding.

The implementation uses Java 21 `Cipher` with `ChaCha20` or
`AES/CTR/NoPadding`. It streams in 64 KiB chunks to a temporary plaintext
file in the destination directory, validates exact length and padding, and
runs the unchanged digest/signature verifiers on that staged snapshot. The
new output name is published only after required checks succeed. The
plaintext size is limited to the signer's 32-bit size domain, and the explicit
header size to 8 through 65535 bytes. No full-image heap allocation is needed.

## Native Ghidra import (milestone 7.1)

Build and install the current extension as described in the [README](../README.md),
restart Ghidra, and open a local project. The following exercise uses the
repository's public test-only AES-256 vector. No command-line decryption is
required.

1. Select **File > Import File** in the project window and browse to
   `src/test/fixtures/riscv32-aes256-encrypted.bin` in the extension directory.
2. In Ghidra 12.2, confirm **wolfBoot Encrypted Firmware Image (configured)**
   is selected for the supplied AES-256 fixture and its companion. Without a
   configured profile, select **wolfBoot Encrypted Firmware Image** manually;
   Raw Binary is normally selected for unrecognized ciphertext.
   Do not select the plaintext wolfBoot loader or import the key file itself.
3. Select language `RISCV:LE:32:default:gcc` and click **Options...**.
4. In Ghidra 12.2 the included [companion file](import-configuration.md)
   pre-populates the options below, including the two test-key paths. Review
   them and edit or clear unwanted paths before importing.
   In 12.1.x enter the options and select the keys manually. Use paths on the host running Ghidra,
   not WSL paths in native Windows. Browse buttons accept local file paths.

   | Option | Reference fixture value |
   | --- | --- |
   | Header size | `256` (required; auto is not supported) |
   | Payload address | `0x10000` |
   | Entry address | `0x10000` |
   | Map raw payload as executable | Checked |
   | Encryption algorithm | `aes256` |
   | Symmetric key and nonce/IV file | `src/test/fixtures/aes256-test-key.bin` |
   | Trusted Ed25519 public key file (optional) | `src/test/fixtures/riscv32-signed-public.bin` |
   | Export decrypted image (optional new file) | Empty for normal analysis; configurable in companion |

5. Confirm the options and import. The import must fail if decryption, SHA-256
   consistency, or a requested signature check fails. A blank signing public-key
   field permits digest-only analysis; authenticity remains NOT CHECKED.
6. Open the imported program, optionally analyze it, and inspect
   `wolfboot_manifest` and `wolfboot_payload`. The results should include:

   ```text
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED
   Decryption: COMPLETED (aes256)
   Ciphertext: 272 bytes; plaintext: 264 bytes
   ```

   Digest-covered bytes are blue, the matching stored digest is lavender, and
   the verified signature is green. Clear any native Listing selection to see
   the colors. All ranges and Ghidra FileBytes refer to the recovered plaintext.
   The executable path, MD5 and SHA-256 in Ghidra's Program Information refer
   to the original ciphertext, not the recovered image or wolfBoot digest.

For a separate decrypted signed image, set **Export decrypted image (optional
new file)** to an unused path in an existing private directory before import.
The loader writes the verified snapshot after mapping and never intentionally
replaces an existing output. The export is independent of saving the Ghidra
program; it may remain if project saving is later cancelled. With the field
empty there is no separate exported file. The original ciphertext is unchanged.
Use `cmp` (Bash) or `Get-FileHash -Algorithm SHA256` (PowerShell) to compare
an exported test image against `src/test/fixtures/riscv32-signed.bin`.

The headless loader class is `WolfBootEncryptedLoader`. Along with the ordinary
mapping options, it accepts `-loader-decryptMode`, `-loader-decryptKey`, and
optional `-loader-decryptedImage` and `-loader-publicKey`. The existing headless
wrappers exercise all three modes and negative cases. Do not pass actual key
bytes as arguments or use production secrets in CI.

Native import uses a private temporary plaintext staging directory under
`java.io.tmpdir`, then deletes it on ordinary success/failure/cancellation.
POSIX staging uses owner-only permissions; Windows requires restrictive
inherited ACLs. Key bytes are not written to program metadata or persistent
option state by the extension. Key paths may appear in diagnostics. Ghidra
projects still contain plaintext, even when export is disabled. A process or
system crash can leave a `wolfboot-import-*` directory and plaintext; deletion
is not secure erasure. Keep all input/key files stable during import.

## Exercise: decrypt an existing signed reference image from the CLI

The repository includes three independent OpenSSL-encrypted versions of the
original genuine upstream signed RISC-V fixture, with **public, intentionally
insecure test-only symmetric material**. Do not use these keys or nonces for
production images. No upstream signer or private key is required for routine CI.

First compile the tools from `ghidra/wolfBoot` (extension directory). Choose
an unused output filename in the already existing `build/fixtures` directory.

Ubuntu / Linux / WSL Bash:

```bash
bash tools/test-parser.sh build/fixtures
bash tools/inspect-wolfboot.sh \
    src/test/fixtures/riscv32-aes256-encrypted.bin \
    --header-size 256 --decrypt aes256 \
    --decrypt-key src/test/fixtures/aes256-test-key.bin \
    --decrypted-image build/fixtures/riscv32-decrypted.bin \
    --verify-signature src/test/fixtures/riscv32-signed-public.bin
cmp build/fixtures/riscv32-decrypted.bin src/test/fixtures/riscv32-signed.bin
```

Native Windows PowerShell:

```powershell
.\tools\test-parser.ps1 -FixtureDir build/fixtures
.\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin --header-size 256 --decrypt aes256 --decrypt-key src/test/fixtures/aes256-test-key.bin --decrypted-image build/fixtures/riscv32-decrypted.bin --verify-signature src/test/fixtures/riscv32-signed-public.bin
Get-FileHash -Algorithm SHA256 build/fixtures/riscv32-decrypted.bin,src/test/fixtures/riscv32-signed.bin
```

Expected verification summary (additional digest details are printed):

```text
Decryption: COMPLETED (aes256)
Ciphertext: 272 bytes; plaintext: 264 bytes
Integrity: MATCH (SHA-256)
Authenticity: VERIFIED (Ed25519/SHA-256)
Boot authorization: NOT CHECKED
```

The output includes the entire original 256-byte signed manifest and 8-byte
payload, not only the payload. Both plaintext files have SHA-256
`6a9602049b8b7e9ef297bb6e23dfd5687c99ce622fdbe8393aac9c1ad2385ce7`.
For ChaCha20 substitute `riscv32-chacha20-encrypted.bin`, `chacha20` and
`chacha20-test-key.bin`; for AES-128 use `riscv32-aes128-encrypted.bin`,
`aes128` and `aes128-test-key.bin`. Choose a different output path each time.

For the CLI workflow, import `build/fixtures/riscv32-decrypted.bin`, not the encrypted source or
secret file, with Ghidra's **wolfBoot Firmware Image** loader. For this fixture
select RISCV:LE:32:default/gcc, explicit header size 256, payload/entry
address 0x10000 and executable mapping if disassembly is desired. Supply
`src/test/fixtures/riscv32-signed-public.bin` as the external public-key file
(use an absolute path in Ghidra's native filesystem). The loader recomputes
verification on the plaintext and displays the same digest coverage, lavender
digest value and green signature value as the original signed fixture.
The key/IV file must never be selected as the trusted public-key file.

## Failures and sensitive data

The command refuses existing output names, including the input name, and
returns nonzero on bad input, invalid mode, key/IV length, wrong header,
malformed padding, parse failure, digest mismatch or a failed requested
signature check. An explicit header size is required (either `--header-size`
or `--ghidra-config`); `--extract` cannot be combined with decryption. Use
the plaintext output for a subsequent extraction. Ghidra 12.2 and the standalone
CLI support `auto` only for a unique key/IV size match; ambiguity requires explicit
selection. See [import configuration](import-configuration.md). Wrong symmetric material usually produces
invalid magic or manifest; do not treat decryption alone as authentication.
ChaCha20 and CTR are malleable; always supply an independently trusted public
key when authenticity is required.

Use only authorized firmware and place all keys, input and output in private
local directories with restrictive permissions/ACLs. Keep those files and
output directory stable and free of concurrent modifications. Staging may
contain unverified plaintext until checks complete. Normal failures remove
the temporary file; interruption, process termination or disk failure can
leave `.wolfboot-decrypt-*.tmp` files. Deletion is not secure erasure. The
published file and Ghidra projects contain plaintext, including backups and
exports. Do not store them in a public or synchronized location. The command
clears its own key arrays on a best-effort basis; Java provider internals,
OS caches, swap and crash dumps cannot be guaranteed erased. Do not supply
secret bytes on the command line or commit production symmetric keys.

## Upstream interoperability acceptance

The fixed ciphertext fixtures are independently generated with OpenSSL, not
by wolfBoot's encryption routine. Their plaintext was signed by the actual
pinned wolfBoot signer. See `src/test/fixtures/README.md` for provenance and
reproduction. The Java tests check all three modes plus corruption, wrong
key/IV, padding, signature, streaming and output protection. The existing
headless wrappers also decrypt the AES-256 fixture, compare the complete
plaintext to the genuine fixture, and import it using the original public key.

For a separate genuine encrypted-output check, use the pinned upstream
checkout and its disposable development signing key (never a production key).
Run these commands in Linux / WSL Bash from that checkout, with a new temporary
directory. The upstream sign tool and test signing key must already exist.
Set `extension` to the actual extension source directory. Only use the public
test encryption material for these public test images. Verify the checkout
commit before running the commands.

```bash
extension=/mnt/c/workspace/Hazard3-Doom/ghidra/wolfBoot
fixtures="$extension/src/test/fixtures"
git rev-parse HEAD
(
set -e
work=$(mktemp -d)
for mode in chacha20 aes128 aes256; do
    case "$mode" in
        chacha20) flag=--chacha ;;
        aes128) flag=--aes128 ;;
        aes256) flag=--aes256 ;;
    esac
    printf '\x13\x00\x00\x00\x6f\x00\x00\x00' > "$work/$mode.bin"
    ./tools/keytools/sign --ed25519 --sha256 "$flag" \
        --encrypt "$fixtures/$mode-test-key.bin" "$work/$mode.bin" test-private.der 1
    bash "$extension/tools/inspect-wolfboot.sh" \
        "$work/${mode}_v1_signed_and_encrypted.bin" \
        --header-size 256 --decrypt "$mode" \
        --decrypt-key "$fixtures/$mode-test-key.bin" \
        --decrypted-image "$work/$mode-decrypted.bin" \
        --verify-signature "$fixtures/riscv32-signed-public.bin"
    cmp "$work/$mode-decrypted.bin" "$work/${mode}_v1_signed.bin"
    printf 'PASS: genuine wolfBoot %s encrypted output\n' "$mode"
done
printf 'Artifacts: %s\n' "$work"
)
```

The example assumes the original matching disposable signing key and 256-byte
header configuration; confirm those from the sign tool output. If using a new
key, supply its independently recovered public key instead. Each encrypted
output must round trip byte-for-byte to its corresponding newly signed image;
its timestamp and digest may differ from the committed reference. Do not upload
private keys or real symmetric key files. Genuine upstream encryption execution
and the new headless imports remain acceptance checks for this source update.
