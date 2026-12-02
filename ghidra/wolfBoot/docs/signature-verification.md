<!--
signature-verification.md

Document explicit Ed25519 signature verification and acceptance tests.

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

# Ed25519 firmware signature verification

## Reference implementation and scope

Reference: wolfBoot v2.10.0, commit
`eb710fe1656f20addb736b5c205f18bf53fa2998`.

- [tools/keytools/sign.c, key import](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/sign.c#L691-L749):
  Ed25519 uses a 32-byte raw public key and a 64-byte signature.
- [tools/keytools/sign.c, make_header_ex](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/sign.c#L1796-L1872):
  the public-key hint is SHA-256 of the raw public key bytes, not the DER
  encoding and not the firmware digest. The firmware digest covers the
  serialized prefix before its TLV and the declared payload.
- [tools/keytools/sign.c, sign_digest](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/sign.c#L1056-L1072):
  pure Ed25519 signs the binary firmware digest as its message. This is not
  Ed25519ph, a signature over hex text, or a signature over the entire file.
- [src/image.c, wolfBoot_verify_signature_ed25519](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/image.c#L193-L215):
  imports the keystore public key and verifies against the image digest.
- [src/image.c, wolfBoot_verify_authenticity](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/src/image.c#L2479-L2573):
  locates the key by hint, checks image type and integrity, and enforces the
  keystore partition mask. Signature length is checked before dispatch at
  lines 2627-2672. Key selection by hash is at lines 2776-2814.
- [tools/keytools/keygen.c, keygen_ed25519](https://github.com/wolfSSL/wolfBoot/blob/eb710fe1656f20addb736b5c205f18bf53fa2998/tools/keytools/keygen.c#L724-L774):
  exports the raw public key and adds it to the generated public keystore.

This implementation checks only ordinary standalone plaintext, feature-zero
Ed25519 (image authentication ID 0x01) images with SHA-256, one 32-byte
HDR_PUBKEY, and one 64-byte HDR_SIGNATURE. The shared digest verifier enforces
its existing ambiguity, ordering and resource rules. Signature verification
also conservatively limits the header to 65535 bytes. No hybrid signature,
certificate chain, hardware-backed policy, other signature/hash algorithm,
transformed image or encrypted image verification is claimed.

`WolfBootSignatureVerifier` obtains the digest from `WolfBootDigestVerifier`
in a single operation, requires MATCH, and checks the supplied raw key's hash
against HDR_PUBKEY using MessageDigest.isEqual. It then verifies the 32-byte
computed digest with Java 21 KeyFactory and Signature (Ed25519). It rejects
noncanonical y values and the small-order public points before invoking JCA;
see the point values in [libsodium 1.0.18 ge25519_has_small_order](https://github.com/jedisct1/libsodium/blob/1.0.18/src/libsodium/crypto_core/ed25519/ref10/ed25519_ref10.c#L965-L1018).
This is not a general key-validation or subgroup-certification tool. Supply a
properly generated key from an independently trusted source. The JCA provider
performs the actual point decoding and signature verification. No private key,
new cryptography dependency or Ghidra runtime is required by the verifier.

## Trust and results

The key must be selected explicitly. The image's HDR_PUBKEY is a hash/hint,
not the public key and not an independent trust anchor. Do not choose a key
solely because it matches that hint. The extension accepts a local regular
file containing either the 32 raw public key bytes (the wolfBoot keygen
public export), or exactly 44 bytes of RFC 8410 Ed25519 SPKI DER with absent
algorithm parameters. PEM, PKCS#8, keystore containers and other formats are
not accepted directly. A 32-byte private seed is indistinguishable by length;
never select a private key. Reads are bounded to 45 bytes.

| Authenticity result | Meaning |
| --- | --- |
| NOT CHECKED | No key was selected. |
| VERIFIED | Firmware digest matches, key hint matches and the signature verifies against the supplied key. |
| KEY_MISMATCH | SHA-256 of supplied raw key differs from HDR_PUBKEY. |
| INVALID_SIGNATURE | Ed25519 signature does not verify against the supplied key and checked digest. |
| INTEGRITY_FAILED | Digest mismatch; signature was not checked. |
| UNSUPPORTED | Unsupported algorithm, manifest or signature/hint format. |
| ERROR | Digest calculation, key file, key decoding or cryptographic provider failure. |

VERIFIED is relative to the explicitly selected key, not a guarantee that the
key is trustworthy, that a device will boot the image, or that the code is
safe. Boot authorization always remains NOT CHECKED. Partition permissions,
version/rollback policies, device trust anchors and security state are not
simulated. Digest colors remain blue/amber based on the digest result only,
even if signature verification fails. Only original imported file bytes are
verified; later Ghidra memory patches are not checked. Keep standalone input
and key files unchanged during inspection/extraction. The CLI exit status is
1 for any requested verification other than VERIFIED (or a digest-only
non-match). Failed requested verification does not create an extraction
file. Ghidra imports still succeed for forensic analysis when verification
fails or is unsupported, subject to existing parser/mapping validation.

## Standalone acceptance

From the extension directory, Linux / WSL Bash:

```bash
bash tools/test-parser.sh build/fixtures
bash tools/inspect-wolfboot.sh src/test/fixtures/ed25519-openssl-signed.bin \
    --header-size 256 --verify-signature src/test/fixtures/ed25519-test-public.bin
```

Windows PowerShell:

```powershell
.\tools\test-parser.ps1 -FixtureDir build/fixtures
.\tools\inspect-wolfboot.ps1 src/test/fixtures/ed25519-openssl-signed.bin --header-size 256 --verify-signature src/test/fixtures/ed25519-test-public.bin
```

Expect Integrity: MATCH (SHA-256), Authenticity: VERIFIED (Ed25519/SHA-256),
Supplied public key SHA-256 matching the fixture's HDR_PUBKEY, and Boot
authorization: NOT CHECKED. The same image can be verified with
`ed25519-test-public-spki.bin`. Use the following cases with the same command,
substituting the image and key paths. All paths are relative to the extension.

| Image | Key | Integrity | Authenticity | CLI exit |
| --- | --- | --- | --- | --- |
| src/test/fixtures/ed25519-openssl-signed.bin | src/test/fixtures/ed25519-test-public.bin | MATCH | VERIFIED | 0 |
| same image | build/fixtures/ed25519-wrong-public.bin | MATCH | KEY_MISMATCH | 1 |
| build/fixtures/ed25519-corrupt-signature.bin | src/test/fixtures/ed25519-test-public.bin | MATCH | INVALID_SIGNATURE | 1 |
| build/fixtures/ed25519-tampered-payload.bin | src/test/fixtures/ed25519-test-public.bin | MISMATCH | INTEGRITY_FAILED | 1 |
| same signed original image without a key | none (omit --verify-signature) | MATCH if --verify-digest supplied | NOT CHECKED | 0 |

The fixed upstream fixture `riscv32-signed.bin` still lacks its public key in
the repository. The new positive vector is independently OpenSSL-signed using
the upstream manifest layout, not generated by the upstream signing tool.
The original fixture is unchanged. Successful verification against an actual
upstream-generated image and its public key is a milestone acceptance gate.

## Recover the original upstream fixture's public key

If the original disposable upstream checkout still contains the public
`keystore.der` generated by keygen, extract only its public key. The ordinary
single-slot, little-endian host layout is four uint32 values followed by the
32-byte raw key (see `keystore_add` in pinned keygen.c, lines 477-531). This
procedure deliberately refuses other layouts. It checks the original
recorded fingerprint before creating a new public-only file. Do not run keygen
again over existing keys, or upload or select the private key. If the public
keystore is no longer available, generate a new upstream image with a new
exported public key in a separate disposable checkout instead.

Linux / WSL Bash, from that original disposable wolfBoot checkout:

```bash
python3 - <<'PY'
from pathlib import Path
from struct import unpack_from
from hashlib import sha256

store = Path('keystore.der').read_bytes()
if len(store) != 48:
    raise SystemExit('Expected one ordinary Ed25519 keystore slot (48 bytes)')
slot, kind, mask, size = unpack_from('<4I', store)
if (slot, kind, size) != (0, 1, 32):
    raise SystemExit('Unexpected keystore slot layout')
public = store[16:48]
expected = '9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e'
if sha256(public).hexdigest() != expected:
    raise SystemExit('Public key does not match the recorded fixture')
with Path('riscv32-signed-public.bin').open('xb') as out:
    out.write(public)
print('PASS: matching public key exported; no private key read')
PY
```

From the extension directory, verify the original committed fixture using the
exported public key (adjust the public key path if necessary):

```bash
bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-signed.bin \
    --header-size 256 --verify-signature \
    /mnt/c/workspace/wolfboot-fixture.fab4Lw/wolfBoot/riscv32-signed-public.bin
```

Expected results: Integrity MATCH, Authenticity VERIFIED, Boot authorization
NOT CHECKED. Repeat with a fresh GUI import using the same public key. A
successful verification of this original upstream image remains an acceptance
requirement; the independent OpenSSL vector alone does not satisfy it.

## Ghidra acceptance

Build, install the new extension ZIP and restart Ghidra, as described in
[testing](testing.md). Import `ed25519-openssl-signed.bin` as a new program
using the wolfBoot Firmware Image loader and RISCV:LE:32:default (gcc).
In Options, set the header size to 256, payload and entry addresses to 0x10000,
and enable executable import. Enter the absolute path of
`ed25519-test-public.bin` in Trusted Ed25519 public key file (optional).
Leave it empty for an unkeyed import. The equivalent headless loader option
is `-loader-publicKey PUBLIC_KEY`.

Check the Import Results Summary and the persistent `wolfboot_manifest`
plate comment for all three separate statuses and the key fingerprint.
Verify the same result after closing and reopening the program. Repeat
with the three negative image/key combinations in the standalone table.
Wrong key and corrupt signature still show blue digest coverage; tampered
payload shows amber. None of the cases changes the mapping permissions.
Verify the original upstream fixture with its recovered public key as well.

Run the complete `tools/test-headless.sh` or `tools/test-headless.ps1` suite
on the corresponding platform. Require all prior architecture tests and
all four new keyed signature import regressions to pass. These headless
checks are included in the existing CI workflow. Native Windows and Linux
Ghidra execution remain acceptance requirements for this milestone.
