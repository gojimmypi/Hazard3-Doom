wolfBoot import configuration and blinky analysis
=================================================

Use this guide with Ghidra 12.2 after installing the extension as described in
:doc:`ghidra-wolfboot`. The companion file is optional; the Ghidra 12.1.x
importer retains its manual workflow. The extension is independent of
Hazard3-Doom hardware and can be tested without building blinky.

Companion configuration
-----------------------

For a local firmware file named ``firmware.bin``, create
``firmware.bin.ghidra-wolfboot.properties`` in the same directory. Use literal
key=value entries, one per line, and comments beginning with ``#``. The example
below uses the committed AES-256 regression fixture with its generic label
defaults made explicit in ``ghidra/wolfBoot/src/test/fixtures``. The first
three properties configure the initial Import dialog; the others configure
Options. All values remain editable.

.. code-block:: ini

   format=encrypted
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x10000
   entryAddress=0x10000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   encryptionAlgorithm=aes256
   trustedPublicKeyFile=riscv32-signed-public.bin
   symmetricKeyFile=aes256-test-key.bin
   # exportDecryptedImage=riscv32-aes256-decrypted.bin

A valid encrypted profile selects **wolfBoot Encrypted Firmware Image
(configured)** and the specified language/compiler. Without an applicable
profile, Raw Binary remains the normal fallback for ciphertext; choose
**wolfBoot Encrypted Firmware Image** manually. Plaintext with WOLF magic uses
**wolfBoot Firmware Image**. Invalid/unknown properties, conflicting addresses
and unsupported selections are diagnosed; never infer an architecture from
ciphertext. Review the options when changing language or loader.

The header is 256 bytes for these fixtures, not for every image. For ordinary
XIP firmware, ``bootPartitionAddress`` plus an explicit header size can derive
the payload address. For RAM-loaded firmware use ``payloadAddress``. The entry
point may differ from the payload base. Obtain the effective addresses from the
original ELF, linker script and build settings; automatic ELF/C-header
extraction is not implemented.

File paths in a companion are relative to that companion directory, with
forward slashes, not absolute paths or Windows drive prefixes. The Browse
controls show resolved native paths and a tooltip with the full path. Review
the independently trusted public key and the symmetric key/IV file. Ghidra uses
configured paths without a separate approval checkbox. Export is optional and
never overwrites an existing file; leave it blank for normal analysis. A
companion supplied by an untrusted party is not a trust anchor and may request
plaintext export. Do not import unattended using unreviewed companions. Keep
keys, decrypted firmware and project files private.

Explicit GUI choices or CLI arguments override the companion; the companion
overrides remembered settings, which override generic defaults. **Remember
non-secret settings for this image** saves format, language/compiler, mapping,
header, cipher and label choices after a successful import, scoped to that
image and selection. Clear the checkbox and complete a successful import to
remove the remembered profile. Key material, key paths and export destinations
are not remembered. Companion values still apply until the file is edited or
removed.

For encrypted imports the built-in header default is 256 (verify it), and
``auto`` filters the cipher registry by raw key/IV file size: AES-128-CTR 32
bytes, ChaCha20 44 bytes, AES-256-CTR 48 bytes. Exactly one matching algorithm
permits an attempt; zero or multiple matches require correction or explicit
selection. Decryption, length/padding, digest and requested signature checks
still apply. The size is not proof of algorithm identity.

Processor labels and memory
---------------------------

**Apply Processor Defined Labels** creates optional names defined by the selected processor specification. **Anchor Processor Defined Labels** keeps the labels at their absolute addresses when relocating memory. The generic defaults are false and true respectively; required processor labels may still appear. In RISC-V, the ``csr`` block is the control/status register model, typically 16,384 bytes, not part of the firmware. Unknown ``??`` values are not a decryption error. The Options dialog stays in a single column. The import summary records the effective label choices. A new program can report zero instructions and functions before analysis; open it in CodeBrowser and accept analysis.

Headless and standalone imports
-------------------------------

Run from ``ghidra/wolfBoot`` with the native Ghidra 12.2 installation and JDK
25 selected (set ``GHIDRA_INSTALL_DIR`` for these direct launcher commands). A
complete trusted companion supplies all loader settings, including key files.
No extra approval flag is needed for Ghidra.

**Windows PowerShell**

.. code-block:: powershell

   New-Item -ItemType Directory -Force build/headless | Out-Null
   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-profile `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   mkdir -p build/headless
   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-profile \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -noanalysis -deleteProject

For a hybrid import, add ``-loader-publicKey`` and ``-loader-decryptKey`` with
explicit paths, or override the cipher with ``-loader-decryptMode auto``.

**Windows PowerShell**

.. code-block:: powershell

   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-hybrid `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-hybrid \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
       -noanalysis -deleteProject

For a completely explicit import, copy the image to a fresh location without
its companion. The following commands specify all mapping, format, cipher and
key inputs; use a fresh project name and destination if repeating the exercise.

**Windows PowerShell**

.. code-block:: powershell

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

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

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

The standalone inspector does not automatically read sibling profiles. Use
``--ghidra-config FILE`` and, to use its file paths, ``--use-profile-paths``.
Explicit arguments override the profile. The inspector validates mapping
metadata but does not map Ghidra memory. It requires an unused plaintext output
for decryption. The separate CLI opt-in is not a Ghidra importer option.

Use a new output filename on each run:

**Windows PowerShell**

.. code-block:: powershell

   .\tools\test-parser.ps1
   New-Item -ItemType Directory -Force build/fixtures | Out-Null
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin `
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties `
       --use-profile-paths `
       --decrypted-image build/fixtures/profile-decrypted.bin

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   bash tools/test-parser.sh
   mkdir -p build/fixtures
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-aes256-encrypted.bin \
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties \
       --use-profile-paths \
       --decrypted-image build/fixtures/profile-decrypted.bin

Independent compiled firmware regression
----------------------------------------

The files in ``ghidra/wolfBoot/src/test/fixtures/compiled-riscv`` are fixed
regression inputs. The source, generator, reference binaries, public test key,
test-only symmetric key and companion form a self-contained test set. The
408-byte
RV32IM payload was independently signed and encrypted using OpenSSL (664-byte
signed image; 672-byte ciphertext). It does not require a compiler at test
time. The extension remains buildable without the Hazard3 example. Import
``telemetry-aes256-encrypted.bin`` and accept analysis; the expected digest
ranges are [0x0, 0x54) and [0x100, 0x298). The signature must be VERIFIED with
the reference key. The companion selects apply=true and anchor=false. The
original eight-byte fixtures remain useful for precise negative tests.

Exercise: analyze the existing signed Hazard3 blinky
----------------------------------------------------

Follow :doc:`../walkthroughs/wolfboot-blinky` through the signing step to
create ``examples/wolfboot/keys/trusted/blinky_v1_signed.bin`` and the matching
``keystore.der``. Use the existing blinky application, not a new copy of its
source. The example below uses a 158-byte payload with a 256-byte
header. The linker script ``examples/wolfboot/blinky/link.ld`` places the entry
and payload at 0x20400000, with stack top 0x20410000. Verify the actual linked
addresses if building another version. Do not import the full staging buffer or
private signing key.

The extension already includes ``tools/extract-keystore-public-key.py``. It
validates the ordinary single-slot little-endian Ed25519 public keystore
layout, checks an expected SHA-256 fingerprint and creates a new 32-byte raw
public key file. Run from the repository root. The commands compute the
expected fingerprint from the locally generated trusted public keystore, not
the firmware manifest. Only use this procedure if the keystore is independently
trusted. Newly generated keys have different fingerprints. Do not use an
existing output file; if already extracted, verify its hash instead.
**Windows PowerShell**

.. code-block:: powershell

   $store = 'examples/wolfboot/keys/trusted/keystore.der'
   $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path $store).Path)
   if ($bytes.Length -ne 48) { throw 'Unexpected keystore size' }
   $sha = [System.Security.Cryptography.SHA256]::Create()
   try {
       $expected = [BitConverter]::ToString($sha.ComputeHash([byte[]]($bytes[16..47]))).Replace('-', '').ToLowerInvariant()
   } finally { $sha.Dispose() }
   python .\ghidra\wolfBoot\tools\extract-keystore-public-key.py `
       $store examples/wolfboot/keys/trusted/blinky-public.bin `
       --expected-sha256 $expected

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   store=examples/wolfboot/keys/trusted/keystore.der
   expected=$(python3 -c 'import hashlib,sys; from pathlib import Path; b=Path(sys.argv[1]).read_bytes(); assert len(b)==48; print(hashlib.sha256(b[16:48]).hexdigest())' "$store")
   python3 ghidra/wolfBoot/tools/extract-keystore-public-key.py \
       "$store" examples/wolfboot/keys/trusted/blinky-public.bin \
       --expected-sha256 "$expected"

In ``examples/wolfboot/keys/trusted`` save the following as exactly
``blinky_v1_signed.bin.ghidra-wolfboot.properties`` (not with a trailing .txt).
The generated public key must be beside it. Do not commit this local keys
directory, private keys or generated images.

.. code-block:: ini

   format=plaintext
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x20400000
   entryAddress=0x20400000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   trustedPublicKeyFile=blinky-public.bin

Import the signed image in Ghidra 12.2. Confirm the initial format is
**wolfBoot Firmware Image**, language is ``RISCV:LE:32:default:gcc``, and
Options shows the addresses and public key above. Use a fresh program name,
import, and check Additional Information. Expected output:

.. code-block:: text

   wolfBoot: header 256 bytes; payload 158 bytes.
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

For this 158-byte payload, the runtime range is 0x20400000-0x2040009D.
The manifest has its own address space; total memory includes the CSR block.
If the public key is omitted, ``Authenticity: NOT CHECKED`` and
``Signature detail: No public key selected`` indicate that signature
verification was skipped, not that it failed. If the payload is mapped at
0x10000 instead of its linked address, correct the options and reimport the
original file. In CodeBrowser accept analysis, navigate to ``wolfboot_payload`` and inspect
startup at 0x20400000, application at 0x20400048, GPIO at 0x40008000 and timer
at 0x40000008. Compare with ``blinky/start.S`` and ``blinky/hazard3.c``. A
startup stack-pointer warning and fallback infinite loop are expected; they do
not establish execution on the board.

Optional negative check: import the signed image from ``keys/wrong`` with the
trusted public key, and expect KEY_MISMATCH for the plaintext forensic import.
Use the correct mapping; do not mistake the wrong-key image for the trusted
one.

After analysis, open :doc:`ghidra-wolfboot-inspector` to inspect the actual
Blinky manifest, recorded verification and runtime mapping without reimporting.
