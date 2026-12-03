wolfBoot firmware analysis with Ghidra
======================================

The wolfBoot Ghidra extension imports standalone plaintext wolfBoot firmware
images, decodes their manifests, and separates the original payload from the
header. It is maintained in ``ghidra/wolfBoot`` and is independent of the
Hazard3H3IMG extension, target hardware and Doom. No FPGA, RISC-V toolchain,
wolfBoot checkout or signing key is needed for the synthetic exercise below.

For H3IMG files, use :doc:`ghidra` instead. For signing and authenticated
execution on hardware, see :doc:`../walkthroughs/wolfboot-blinky`.

.. important::

   The loader verifies supported SHA-256 firmware digests automatically.
   Ed25519 signature verification additionally requires a public key supplied
   explicitly by the user. A digest match alone does not establish authenticity.
   Even a valid signature does not establish key provenance or device boot
   authorization. This is a static analysis tool, not a secure boot implementation.

Scope and prerequisites
-----------------------

The extension supports ordinary standalone plaintext wolfBoot images, with
SHA-256 digest verification and optional Ed25519/SHA-256 signature verification.
SHA-384, SHA3-384 and other signature algorithms are not yet verified.
Ordinary ChaCha20 and AES-CTR encrypted update packages can be explicitly
decrypted and checked directly in Ghidra using a manually selected encrypted
loader, or using the standalone tool before plaintext import. An unsupported
or mismatching digest does not, by itself, prevent forensic inspection of
plaintext images. Encrypted imports require digest MATCH and any requested
signature verification. Mapping permissions remain explicitly selected.

Use JDK 21 or later for the standalone tools. The extension supports
Ghidra 12.1.x and 12.2.x; 12.1.3 and 12.2 have been tested.
No physical target, private key or native cryptographic library is required.
The repository contains two public-only signed fixtures: one produced by the
pinned upstream wolfBoot v2.10.0 signing tool and one independently signed by
OpenSSL. Both contain the same small RISC-V payload.

Build and install
-----------------

For Ghidra downloads, JDK installation, initial launch and troubleshooting,
see :doc:`ghidra`. Complete that procedure before continuing.

Choose one of the tested combinations:

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Ghidra release
     - JDK (64-bit)
     - Minimum Gradle
     - Wrapper
   * - `12.1.3 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.1.3_build>`_
     - 21
     - 8.5
     - 9.1.0
   * - `12.2 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build>`_
     - 25
     - 9.1
     - 9.1.0

The same source tree builds against either version. Gradle selects exactly one
loader option adapter (``src/ghidra12_1/java`` or ``src/ghidra12_2/java``)
based on the target Ghidra version. Ghidra 12.2 changed the editor and
command-line argument APIs; the adapters keep those differences out of the
shared parser and cryptographic code. Build a separate installation ZIP for
each version. The included Gradle Wrapper downloads Gradle 9.1.0 as needed;
no separate Gradle installation is necessary.

Select the corresponding JDK in the build shell, not just in the Ghidra GUI.
The following examples use 12.1.3 by default; to build for 12.2, replace the
two version-selection lines with the commented alternatives. Replace the JDK
and Ghidra paths with the actual installation directories. The environment
changes apply only to the current shell.

The extension's source and detailed instructions are in
`ghidra/wolfBoot <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/wolfBoot>`_.
Its ``README.md`` links to the architecture, image format, regression tests
and roadmap. The normal Hazard3-Doom build does not require these tools.

**Windows PowerShell**, from the Hazard3-Doom repository root:

.. code-block:: powershell

   Set-Location .\ghidra\wolfBoot
   $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
   $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-21.0.12.101-hotspot'
   # Ghidra 12.2:
   # $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.2_PUBLIC'
   # $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
   $env:Path = "$env:JAVA_HOME\bin;$env:Path"
   Test-Path "$env:GHIDRA_INSTALL_DIR\support\buildExtension.gradle"
   java -version
   javac -version
   .\gradlew.bat --version
   .\gradlew.bat --no-daemon clean check buildExtension

**Native Linux Bash**, from the Hazard3-Doom repository root:

.. code-block:: bash

   cd ghidra/wolfBoot
   export GHIDRA_INSTALL_DIR=/opt/ghidra_12.1.3_PUBLIC
   export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
   # Ghidra 12.2:
   # export GHIDRA_INSTALL_DIR=/opt/ghidra_12.2_PUBLIC
   # export JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
   export PATH="$JAVA_HOME/bin:$PATH"
   test -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle"
   java -version
   javac -version
   ./gradlew --version
   ./gradlew --no-daemon clean check buildExtension

Replace the Ghidra installation path if necessary. The PowerShell path check
must report ``True``; the Bash check must succeed. The build runs the parser
regression harness and generates an installation ZIP in ``dist/`` within the
extension directory. WSL users with only a native Windows Ghidra installation
should run the Windows build above in PowerShell, not point a Linux headless
launcher at the Windows installation. Standalone Bash tests work in WSL without
Ghidra. Use WSL for the full Linux extension build only when a native Linux
Ghidra distribution is installed there.

The Ghidra and JDK directories must exist; the example paths are not
installation commands. Check both ``java -version`` and ``javac -version``
and the Gradle launcher/daemon JVM in the wrapper version output. If the
build script is missing, locate the extracted Ghidra directory rather than
changing the extension source. Gradle native-access warnings under JDK 25
are not by themselves build failures.

Example generated archives (the date is determined by the build):

* ``dist/ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip``
* ``dist/ghidra_12.2_PUBLIC_20261202_ghidra-wolfboot.zip``

Do not install one version's archive into the other version. Use a separate
Ghidra project for each release. See :doc:`ghidra` for the program database
compatibility limitation.

Start Ghidra (``ghidraRun.bat`` on Windows, ``ghidraRun`` on Linux). From the
Ghidra project window select **File > Install Extensions**, click the add
control (plus sign), select the generated ZIP, enable the extension, and
restart Ghidra. Do not unpack the installation ZIP into the source directory.

Uninstall, rebuild and reinstall
--------------------------------

To remove the installed wolfBoot extension without disturbing other extensions
or existing Ghidra projects:

1. Save open programs and close CodeBrowser. In the Ghidra project window,
   select **Help > Runtime Information > Application Layout** and record the
   **Settings Directory** for the running Ghidra version.
2. Select **File > Install Extensions**, uncheck only ``ghidra-wolfboot``,
   accept the change, exit Ghidra completely and restart it.
3. Verify the extension is no longer installed. An unchecked entry for an
   available ZIP is not an installed extension. Attempt a new import of a
   known wolfBoot image and verify that **wolfBoot Firmware Image** is absent
   from the format choices; cancel the import.
4. For complete removal, close all Ghidra processes again. Check
   ``Extensions/ghidra-wolfboot`` under the recorded settings directory and
   ``Ghidra/Extensions/ghidra-wolfboot`` under the Ghidra installation directory.
   If either remains, inspect and remove only that confirmed extension folder.
   Do not delete other extensions, the entire Extensions directory, the
   source checkout, or any saved projects. Restart and repeat the absence
   check if necessary.

See the upstream `Ghidra 12.1.3 extension instructions
<https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.3_build/GhidraDocs/GettingStarted.md#ghidra-extension-notes>`_.

For subsequent Windows updates, run the rebuild helper from the Hazard3-Doom
repository root:

Use the same version and JDK selection as in the build instructions above
before running the rebuild helper or the headless tests.

.. code-block:: powershell

   .\ghidra\wolfBoot\tools\rebuild.ps1

The helper uses the directory containing its own source, runs the clean Gradle
build and regression suite, creates the synthetic fixture, inspects it, extracts
and compares the payload, and prints the new ZIP path and SHA-256 checksum.
It does not modify installed extensions or restart Ghidra. If Windows blocks
an individually reviewed script and local policy permits it, unblock only that
script (and the parser test script if needed). For Linux/WSL use the manual
build and fixture commands in this guide.

Install the newly reported ZIP using the extension manager and restart Ghidra.
If the rebuild helper succeeded, the fixture is already generated; continue
with the import exercise below, using a fresh project or program name. Do not
reopen the old imported program as a substitute for testing the new loader.
The helper tests the build and standalone parser; it does not establish that
the new extension imports correctly until the Ghidra exercise is repeated.

To check the installed JAR and scripts against a specific build, use the actual
archive name printed by the rebuild helper. From ``ghidra/wolfBoot`` in native
Windows PowerShell:

.. code-block:: powershell

   $archive = 'dist\ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip'
   .\tools\extension-status.ps1 -RequireInstalled -Archive $archive
   .\tools\test-headless.ps1 -ExtensionArchive $archive

For 12.2, select the corresponding 12.2 archive instead.

Replace the example archive name with the current build's name. If several
archives are present, the status tool cannot select one unambiguously; an
explicit archive avoids that warning. File identity checks complement, but do
not replace, the headless import tests. If the loader is not offered for a
known firmware fixture, check the installed extension and restart Ghidra.

Generate a synthetic image
--------------------------

Run the following commands from ``ghidra/wolfBoot``. Only Java 21 is needed
for the standalone parser and fixture generator.

**Windows PowerShell**:

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures

If the downloaded script is blocked by Windows, review its contents and your
execution policy before running it. Where the policy permits, remove the
Internet zone marker from that individual trusted script using
``Unblock-File .\tools\test-parser.ps1``. Do not disable system-wide policy.

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures

Both scripts compile the standalone tools and run the complete regression
suite. The expected output is:

.. code-block:: text

   PASS: 36 regression checks (including 1000 mutations)
   PASS: 11 upstream-signed fixture checks
   PASS: 35 digest verification checks
   PASS: 43 signature verification checks
   PASS: 9 upstream signature interoperability checks
   PASS: 71 encrypted firmware checks

The fixture contains a 256-byte manifest and an 8-byte RISC-V payload. The
corresponding raw payload is ``build/fixtures/synthetic-payload.bin``. The
manifest contains placeholder digest and signature bytes, not a valid signature.

Import the synthetic image
--------------------------

1. Create or open a Ghidra project and select **File > Import File**.
2. Select ``build/fixtures/synthetic-wolfboot.bin`` in the extension directory.
   Confirm **wolfBoot Firmware Image** is selected as the format.
3. Open the language selector. Filter using ``RISCV``, not the complete
   colon-separated language identifier. If necessary, uncheck **Show Only
   Recommended Language/Compiler Specs**.
4. Select processor ``RISCV``, variant ``default``, size ``32``, endian
   ``little`` and compiler ``gcc``. The internal language ID is
   ``RISCV:LE:32:default``.
5. Open **Options** and enter the values in the table below. These settings
   apply only to the synthetic fixture.
6. Complete the import, open the program in CodeBrowser and inspect the
   memory map. Automatic analysis may be declined initially to examine the
   imported layout before disassembly.

.. list-table:: Synthetic fixture import settings
   :header-rows: 1
   :widths: 65 35

   * - Option
     - Value
   * - Header size (bytes; auto for inspection)
     - ``256``
   * - Payload address (hex)
     - ``0x10000``
   * - Entry address (hex; optional)
     - ``0x10000``
   * - Map raw payload as executable
     - Checked
   * - Trusted Ed25519 public key file (optional)
     - Leave empty

The Import Results Summary should report a 256-byte header and an 8-byte
payload. In **Additional Information**, expect the following status lines:

.. code-block:: text

   Integrity: MISMATCH (SHA-256)
   Authenticity: NOT CHECKED
   Boot authorization: NOT CHECKED

The mismatch is intentional: the synthetic fixture contains a zero-filled
stored digest. Import must still succeed. Its header prefix and payload
receive amber backgrounds. The stored digest and signature values are not
colored. This exercise tests the loader, not signing or secure boot.

Inspect the memory map and payload
----------------------------------

Select **Window > Memory Map** in CodeBrowser. The expected blocks for this
RISC-V fixture are:

.. list-table:: Synthetic fixture memory map
   :header-rows: 1
   :widths: 28 18 14 14 14 32

   * - Block
     - Length
     - Read
     - Write
     - Execute
     - Purpose
   * - ``wolfboot_payload``
     - ``0x8``
     - Yes
     - No
     - Yes
     - Firmware at ``0x10000``
   * - ``wolfboot_manifest``
     - ``0x100``
     - Yes
     - No
     - No
     - Header overlay in OTHER space
   * - ``csr``
     - ``0x4000``
     - Yes
     - Yes
     - No
     - RISC-V processor register space

The additional uninitialized ``csr`` block is created by Ghidra's RISC-V
language definition. It is not part of the original 264-byte input file.

.. figure:: ../images/Ghidra-wolfBoot-memory-map.png
   :alt: Ghidra memory map showing the payload, CSR space and manifest overlay

   The manifest is non-executable and the payload is executable.

In **Program Trees**, double-click ``wolfboot_manifest`` to inspect the
annotations. The manifest values use little-endian decoding regardless of the
selected payload language. Navigate to ``0x10000`` and disassemble if needed.
The fixture contains ``13 00 00 00`` (``nop``) followed by ``6f 00 00 00``
(a jump to itself at ``0x10004``). The decompiler should recognize the infinite
loop after analysis.

The extension includes ``ghidra_scripts/CheckWolfBootImport.java`` and
``ghidra_scripts/CheckWolfBootArchitecture.java``. The headless wrappers run
these scripts against fresh imports to verify memory layout, payload bytes,
annotations, verification results, exact background color ranges and
architecture-specific disassembly. See the automated tests below.

Verify a genuine wolfBoot signature
-----------------------------------

Use the repository fixture ``src/test/fixtures/riscv32-signed.bin`` within
``ghidra/wolfBoot``. It was produced using the upstream wolfBoot v2.10.0 signing
tool at commit ``eb710fe1656f20addb736b5c205f18bf53fa2998``. Its matching
``riscv32-signed-public.bin`` contains only the raw 32-byte Ed25519 public key.
The original public key was recovered from the public keystore and its
fingerprint was confirmed against the firmware manifest. No private key is
needed. The fixture key is for testing only, not a production trust anchor.

Run the standalone inspector first. The ``--verify-signature`` option requests
both digest and signature verification.

**Windows PowerShell**, from ``ghidra/wolfBoot``:

.. code-block:: powershell

   .\tools\test-parser.ps1
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-signed.bin --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

**Ubuntu / Linux / WSL Bash**, from ``ghidra/wolfBoot``:

.. code-block:: bash

   bash tools/test-parser.sh
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-signed.bin \
       --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

Expected verification output includes:

.. code-block:: text

   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Signature detail: Valid signature against explicitly supplied public key
   Boot authorization: NOT CHECKED

The stored and computed firmware digest must both equal:

.. code-block:: text

   7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae

The supplied raw public key SHA-256 must equal the manifest's ``HDR_PUBKEY``:

.. code-block:: text

   9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e

The full-file SHA-256 shown in Ghidra's program information is a different
hash; it includes the complete header and payload, including the stored digest
and signature. Do not compare that value with the wolfBoot firmware digest.

Import the signed image with its public key
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. From the Ghidra project window select **File > Import File**. Select
   ``src/test/fixtures/riscv32-signed.bin`` (the firmware, not the public key).
   The selected format must be **wolfBoot Firmware Image**.
2. Select the same RISC-V language and compiler as for the synthetic fixture.
3. Click **Options**. Use header size ``256``, payload address ``0x10000``,
   entry address ``0x10000``, and check **Map raw payload as executable**.
4. In **Trusted Ed25519 public key file (optional)** use **Browse...** to select the absolute path
   to ``src/test/fixtures/riscv32-signed-public.bin``. For example, in Windows
   PowerShell, from ``ghidra/wolfBoot``, obtain the path with:

   .. code-block:: powershell

      (Resolve-Path .\src\test\fixtures\riscv32-signed-public.bin).Path

   In native Linux Bash:

   .. code-block:: bash

      realpath src/test/fixtures/riscv32-signed-public.bin

   Use a path valid for the operating system running Ghidra. Do not paste a
   WSL ``/mnt/c/...`` path into native Windows Ghidra.
5. Complete the import under a new program name. In the Import Results Summary,
   read the **Additional Information** section (scroll if needed). Expect
   ``Integrity: MATCH``, ``Authenticity: VERIFIED`` and
   ``Boot authorization: NOT CHECKED``.
6. Open the program in CodeBrowser. In **Program Trees**, double-click
   ``wolfboot_manifest``. The plate comment at the start of the block records
   the verification results, fingerprints, ranges and color legend. Long
   digest strings may be truncated by the Listing display; the import summary
   or standalone inspector shows the complete values.
7. Double-click ``wolfboot_payload`` to inspect the payload. Both instructions
   should have blue backgrounds. Save, close and reopen the program to check
   that the results and colors persist.

The public-key file is not a firmware image. Ghidra correctly recognizes it as
Raw Binary if imported separately. It is not necessary to import it into the
project. For a previously imported program, installing an updated extension
will not refresh the verification or coloring: import the original firmware
again with the desired key.

Integrity, authenticity and boot authorization
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The firmware manifest contains type-length-value (TLV) fields. For ordinary
SHA-256 images, wolfBoot hashes the original header bytes up to, but not
including, the digest TLV and then the complete declared payload. The stored
SHA-256 digest is compared to this calculation. In the Ed25519 configuration,
``HDR_PUBKEY`` contains a SHA-256 fingerprint of the raw public key, not the
key itself. The verifier checks that the supplied key has the matching
fingerprint and verifies the Ed25519 signature over the binary firmware digest.

.. list-table:: Verification results
   :header-rows: 1
   :widths: 35 65

   * - Result
     - Meaning
   * - Integrity: MATCH
     - The computed digest matches the stored value. Anyone who changes the
       image could also replace its digest.
   * - Integrity: MISMATCH
     - The computed digest differs from the stored value.
   * - Authenticity: VERIFIED
     - The digest, public-key hint and Ed25519 signature checks succeeded
       against the explicitly supplied key.
   * - Authenticity: KEY_MISMATCH
     - The supplied key does not match the embedded key fingerprint; the
       signature has not been verified.
   * - Authenticity: INVALID_SIGNATURE
     - The signature does not verify against the supplied matching key.
   * - Authenticity: INTEGRITY_FAILED
     - Digest comparison failed; signature verification was not performed.
   * - NOT CHECKED, UNSUPPORTED or ERROR
     - A check was not requested, is outside the supported scope, or could
       not be completed. Read the accompanying diagnostic.
   * - Boot authorization: NOT CHECKED
     - Device trust anchors, partition permissions, rollback policy and
       hardware security state are outside the extension's scope.

Always obtain production public keys from an independently trusted source.
The embedded key fingerprint alone cannot establish key trust. The extension
checks original imported bytes, not later edits to mapped Ghidra memory.

Interpret the Listing colors
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Listing uses persistent background colors to distinguish digest input
ranges from checked cryptographic values. The following legend describes the
field-highlighting update. Its Ghidra acceptance tests passed as described in the automated regression
section below.

.. list-table:: Import-time cryptographic colors
   :header-rows: 1
   :widths: 25 75

   * - Color
     - Meaning
   * - Blue (``#C9D8F5``)
     - Original bytes included in a matching firmware digest.
   * - Amber (``#F5D7A3``)
     - Original bytes included in a nonmatching firmware digest.
   * - Lavender (``#DCCEF3``)
     - Stored SHA-256 digest value matches the computed digest.
   * - Green (``#C4E5CF``)
     - Ed25519 signature value verified against the supplied public key.
   * - Red (``#F4C4C4``)
     - Ed25519 signature value did not verify after digest and key-hint checks.
   * - Normal background
     - No displayed cryptographic result for these bytes.

For the genuine fixture with a matching public key, expect the following
inclusive file offsets and Listing colors:

.. list-table:: Genuine fixture byte ranges
   :header-rows: 1
   :widths: 28 47 25

   * - File offsets
     - Contents
     - Color
   * - ``0x0000 - 0x0053``
     - Header prefix, including key hint and covered padding
     - Blue (84 bytes)
   * - ``0x0054 - 0x0057``
     - Digest type and length
     - None
   * - ``0x0058 - 0x0077``
     - Stored digest value
     - Lavender (32 bytes)
   * - ``0x0078 - 0x007F``
     - Excluded padding and signature type/length
     - None
   * - ``0x0080 - 0x00BF``
     - Signature value
     - Green (64 bytes)
   * - ``0x00C0 - 0x00FF``
     - Remaining header padding
     - None
   * - ``0x0100 - 0x0107``
     - Payload (mapped at ``0x10000 - 0x10007``)
     - Blue (8 bytes)

The digest and signature TLVs are outside the hash input. Coloring their value
bytes separately does not extend digest coverage. Current-location or selection
backgrounds can temporarily obscure these colors; move the cursor outside the
field. Processor-defined CSR memory must not receive any cryptographic colors.
The legend and colors are import-time results, not a live verification display.

Exercise negative verification results
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Generate the test fixtures using the standalone test command with
``build/fixtures`` as described above. All examples below use the same header,
processor and runtime addresses as the genuine fixture. Import a fresh program
for each case. The independent OpenSSL fixture and its key are under
``src/test/fixtures``; the negative fixtures and wrong public key are under
``build/fixtures``.

.. list-table:: Expected results for negative cases
   :header-rows: 1
   :widths: 32 30 38

   * - Firmware
     - Public key
     - Expected result and colors
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-test-public.bin``
     - VERIFIED; blue, lavender, green
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-wrong-public.bin``
     - KEY_MISMATCH; blue, lavender only
   * - ``ed25519-corrupt-signature.bin``
     - ``ed25519-test-public.bin``
     - INVALID_SIGNATURE; blue, lavender, red
   * - ``ed25519-tampered-payload.bin``
     - ``ed25519-test-public.bin``
     - INTEGRITY_FAILED; amber only
   * - ``riscv32-signed.bin``
     - Leave empty
     - NOT CHECKED authenticity; blue, lavender only
   * - ``unsupported-sha384.bin``
     - Leave empty
     - UNSUPPORTED integrity; no colors

The loader permits these imports for forensic analysis. No verification status
changes memory permissions. In contrast, a CLI verification explicitly requested
with ``--verify-digest`` or ``--verify-signature`` returns a nonzero exit status
if the check does not succeed and does not create an extraction output.

Automated regression tests
--------------------------

The standalone suite has 205 checks, including independent OpenSSL and
upstream wolfBoot signature vectors, encrypted-image vectors for all three
ciphers, negative signature, digest and decryption cases,
and 1,000 deterministic parser mutations. Ghidra headless tests additionally
exercise the smoke test, four processor architectures (including a 64-bit
address above 4 GiB and a big-endian payload), five keyed signature imports,
one unsupported SHA-384 import, and one decrypted AES-256 import. The headless
tests assert exact background color sets, not just verification status messages.

After installing the current extension archive and restarting Ghidra, run
from ``ghidra/wolfBoot`` in native Windows PowerShell:

Use the same version and JDK selection as in the build instructions above
before running the rebuild helper or the headless tests.

.. code-block:: powershell

   .\tools\test-headless.ps1

Or from the same directory in native Linux Bash with a Linux Ghidra installation:

.. code-block:: bash

   bash tools/test-headless.sh

Require all tests to pass, including the genuine upstream keyed import
(``riscv32-upstream-verified``), the unsupported digest test and the decrypted
image import (``riscv32-decrypted``), four direct encrypted imports and four
expected encrypted-import rejections. The wrappers
print a separate log path for each import.

The smoke test exercises the actual options panel for both loaders, including
text fields, checkboxes, file Browse controls, encryption selection, option
copying and command-line argument conversion. Require this message in the
synthetic smoke test's ``headless.log``:

.. code-block:: text

   PASS: wolfBoot plaintext and encrypted import option editors and arguments

The ``.github/workflows/ghidra-wolfboot.yml`` workflow is configured to run
standalone parser tests on Windows and Linux with JDK 21, and two independent
Linux extension jobs: Ghidra 12.1.3/JDK 21 and Ghidra 12.2/JDK 25, both with
Gradle 9.1.0. Each job verifies the Ghidra download checksum, builds and
installs its own archive, runs the headless suite and explicitly requires
the option editor marker. The jobs do not cancel each other on failure.
The version-specific extension archives and headless logs are published as
artifacts (diagnostic logs also on failure). The new matrix has not yet been
confirmed by a GitHub Actions run. Routine CI requires no private key or
upstream signing environment.

On 2026-12-02, both versions passed native Windows clean builds (37 seconds
for 12.1.3 and 43 seconds for 12.2), installed JAR/archive checks, all 205
standalone checks including 1,000 parser mutations, and the complete headless
suite. Fresh AES-256 GUI imports verified the digest and Ed25519 signature,
recovered the 8-byte RISC-V payload and decompiled its infinite loop on both
versions. The 12.2 option editor marker was explicitly observed; the 12.1.3
smoke test passed. Opening a 12.2-created program in 12.1.3 was rejected by
Ghidra; fresh import of the original firmware succeeded. This is not a
wolfBoot loader failure. These tests establish the two specific tested
versions, not every patch release or native hardware execution.

The digest, coverage and signature baseline passed Windows and Linux
regressions at commit ``b05be1b3d9d6354090acbe83908dbe4fdc228c10``.
Cryptographic field highlighting passed native Windows GUI/headless and Linux
CI at commit ``ca0cf9f723abbc5291fc8479e1f8f33413d4942a``. Encrypted firmware support
passed Windows and WSL standalone tests, Windows GUI import of decrypted
plaintext and twelve Windows headless imports. Native encrypted import
(milestone 7.1) adds four successful imports and four rejection tests; updated
Ghidra and Linux CI acceptance passed at commit
``a597f1196bb3de028149c36adf91ba109eb7679b`` (2026-12-02):
205 standalone checks, 20 native Windows headless cases, three CI jobs,
four rebuilds and three documentation builds passed. Native encrypted
import/export, verification, highlighting and disassembly were confirmed.
The encrypted fixtures were created independently with OpenSSL; direct
interoperability with ciphertext generated by the pinned upstream wolfBoot
signing tool remains to be confirmed. No encrypted firmware execution on
Hazard3 hardware is established by these tests.
See the extension's ``docs/testing.md`` and
``docs/digest-coverage.md`` for further details.

Inspect other wolfBoot images
-----------------------------

Unlike H3IMG, a wolfBoot manifest does not generally encode the processor,
load address, entry address or configured header size. Obtain those values
from the actual target configuration, signing tool output and original ELF
or linker map. Do not reuse the synthetic settings for other images.

For a standalone plaintext image, the header begins with ASCII ``WOLF`` and
a little-endian 32-bit payload length, followed by type-length-value (TLV)
metadata and padding. The payload begins at the configured header size.
The loader preserves unknown fields and reports duplicate or ambiguous fields.

Data-only inspection is the default. Automatic header-size inference assumes
exactly one header followed by one payload, without a trailer. Confirm the
actual header size and payload address before enabling executable mapping.
Do not use this inference for a full flash or padded partition dump.

From ``ghidra/wolfBoot``, after compiling the standalone parser, either shell
can inspect a firmware file:

.. code-block:: text

   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin
   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin --header-size 256 --extract payload.bin

Replace ``firmware.bin`` and ``256`` with the actual image path and header
size. Extraction refuses to overwrite an existing output file. Compare the
extracted bytes with the original binary from the same build.

For ordinary supported images, add ``--verify-digest`` to request SHA-256
verification or ``--verify-signature PUBLIC_KEY`` to request Ed25519/SHA-256
verification. Supported public-key files are 32-byte raw Ed25519 keys or
44-byte X.509 SubjectPublicKeyInfo DER encodings. PEM and complete wolfBoot
keystore containers are not directly accepted. A public-only extraction
utility is documented in the extension's ``docs/signature-verification.md``.
Never supply a private key or seed. For the supported ordinary 48-byte,
single-slot Ed25519 public keystore format, the extraction utility validates
the key layout and a caller-supplied expected SHA-256 fingerprint and writes
only the raw 32-byte public key to a new file. Obtain the expected fingerprint
from an independent trusted reference. It refuses to overwrite existing files.
From ``ghidra/wolfBoot``, run the help command for the argument details.

**Windows PowerShell** (Python 3 installed):

.. code-block:: powershell

   python .\tools\extract-keystore-public-key.py --help

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   python3 tools/extract-keystore-public-key.py --help

The committed fixtures already include their matching public keys, so no
keystore extraction or signing operation is needed for the exercises above.

Encrypted firmware inspection
-----------------------------

wolfBoot can encrypt an entire signed update package, including the manifest
and its ``WOLF`` magic. The ciphertext has no reliable identifying header.
Do not import the ciphertext as executable code. Select the encrypted loader
explicitly, or use the standalone inspector to decrypt and verify before
importing the new plaintext file.
The encryption key and the public signature-verification key are different.
No private signing key is needed for inspection.

The cipher and configured manifest size must be known from the original
packaging process. Supported modes and binary key file formats are:

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20 20

   * - Mode
     - Key bytes
     - IV/nonce bytes
     - Total bytes
     - Padding
   * - ``chacha20``
     - 32
     - 12
     - 44
     - None
   * - ``aes128``
     - 16
     - 16
     - 32
     - FF to 16-byte boundary
   * - ``aes256``
     - 32
     - 16
     - 48
     - FF to 16-byte boundary

The key file contains the raw symmetric key followed immediately by the nonce
or IV. It is not a public key, keystore, password or hex-text file. The
inspector requires exact ciphertext length and padding, successful SHA-256
integrity checking and, when requested, successful signature verification
before exporting a new signed plaintext image.

Exercise: import encrypted firmware directly in Ghidra
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Install the updated extension and restart Ghidra. This exercise uses the
repository's public test-only AES-256 encrypted fixture. No command-line
preprocessing is required.

#. In the Ghidra project window, select **File > Import File**. Browse to
   ``ghidra/wolfBoot/src/test/fixtures/riscv32-aes256-encrypted.bin`` within
   the repository checkout. Do not import the symmetric or public key file.
#. In the **Format** drop-down, manually select **wolfBoot Encrypted Firmware
   Image**. Raw Binary is normally offered by default because ciphertext has
   no recognizable format header. The encrypted loader is intentionally a
   lower-priority fallback, not an automatic detector.
#. Select language ``RISCV:LE:32:default:gcc``. Open **Options...** and enter
   the settings below. Relative fixture paths in this table are relative to
   ``ghidra/wolfBoot``; use **Browse...** to select actual local files. For
   native Windows, browse to the checkout on the Windows filesystem.

   .. list-table::
      :header-rows: 1
      :widths: 45 55

      * - Option
        - Value for the reference fixture
      * - Header size
        - ``256`` (explicit; not ``auto``)
      * - Payload address
        - ``0x10000``
      * - Entry address
        - ``0x10000``
      * - Map raw payload as executable
        - Checked
      * - Encryption algorithm
        - ``aes256``
      * - Symmetric key and nonce/IV file
        - ``src/test/fixtures/aes256-test-key.bin``
      * - Trusted Ed25519 public key file (optional)
        - ``src/test/fixtures/riscv32-signed-public.bin``
      * - Export decrypted image (optional new file)
        - Leave empty for analysis without a separate output file

#. Click **OK** to confirm the options, then **OK** to import. The Import
   Results Summary must report the following in **Additional Information**:

   .. code-block:: text

      Integrity: MATCH (SHA-256)
      Authenticity: VERIFIED (Ed25519/SHA-256)
      Boot authorization: NOT CHECKED
      Decryption: COMPLETED (aes256)
      Ciphertext: 272 bytes; plaintext: 264 bytes

#. Open the imported program and accept analysis if desired. Double-click
   ``wolfboot_manifest`` in Program Trees to inspect the persistent verification
   results, and ``wolfboot_payload`` for disassembly. The same blue, lavender
   and green colors described above apply to the recovered plaintext. The
   original encrypted file is not changed.

If the signing public key is omitted, authenticity remains NOT CHECKED. A
wrong symmetric key, wrong signing key when specified, digest mismatch or
invalid requested signature causes import failure. The loader does not fall
back to importing ciphertext or unchecked plaintext.

To export a separate signed plaintext image, select an unused filename with
**Export decrypted image (optional new file)** in the import options. Use an
existing private directory. Export is optional and does not require a second
import; the exported file is produced after verified mapping, independently
of any subsequent project save. The original signed reference is 264 bytes.

For native encrypted imports, Ghidra's executable path and full-file hashes
identify the original ciphertext; mapped bytes, digest ranges and colors refer
to the decrypted plaintext. This distinction is recorded in the manifest.

.. warning::

   Ghidra projects contain plaintext even when separate export is disabled.
   Native import uses a temporary plaintext staging directory under Java's
   temporary directory. Normal completion, failure and cancellation clean up
   staging, but a crash may leave a ``wolfboot-import-*`` directory. Ordinary
   deletion is not secure erasure. Use private temporary, project and output
   directories with restrictive permissions or ACLs. Do not supply production
   keys to CI, or share keys or confidential projects. The extension does not
   intentionally persist key bytes or key paths in program metadata or saved
   option state; paths may appear in dialogs and diagnostics.

Exercise: decrypt and inspect the AES-256 reference from the CLI
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The repository includes a 272-byte AES-256 ciphertext independently created
with OpenSSL from the genuine 264-byte wolfBoot-signed fixture. Its symmetric
key file is public test-only material. Never reuse it for production firmware.
The 8-byte transport padding is removed during decryption; the signed
manifest and payload are preserved byte-for-byte.

From ``ghidra/wolfBoot``, **Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures
   bash tools/inspect-wolfboot.sh \
       src/test/fixtures/riscv32-aes256-encrypted.bin \
       --header-size 256 --decrypt aes256 \
       --decrypt-key src/test/fixtures/aes256-test-key.bin \
       --decrypted-image build/fixtures/riscv32-decrypted.bin \
       --verify-signature src/test/fixtures/riscv32-signed-public.bin
   cmp build/fixtures/riscv32-decrypted.bin src/test/fixtures/riscv32-signed.bin

**Native Windows PowerShell**, from the same extension directory:

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin --header-size 256 --decrypt aes256 --decrypt-key src/test/fixtures/aes256-test-key.bin --decrypted-image build/fixtures/riscv32-decrypted.bin --verify-signature src/test/fixtures/riscv32-signed-public.bin
   Get-FileHash -Algorithm SHA256 build/fixtures/riscv32-decrypted.bin,src/test/fixtures/riscv32-signed.bin

Use an unused output filename if repeating this exercise. Require the following
results (additional digest and public-key details are also printed):

.. code-block:: text

   Decryption: COMPLETED (aes256)
   Ciphertext: 272 bytes; plaintext: 264 bytes
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

In the Ghidra project window, select **File > Import File** and choose
``build/fixtures/riscv32-decrypted.bin``. Use the same settings and matching
``riscv32-signed-public.bin`` public-key path as the genuine signed-image
exercise above. The plaintext loader needs only the signing public key, not
the symmetric key. The resulting
manifest and payload, verification results and colors should match the
original signed fixture. To try ChaCha20 or AES-128, select the corresponding
``riscv32-chacha20-encrypted.bin`` or ``riscv32-aes128-encrypted.bin`` fixture,
mode and ``chacha20-test-key.bin`` or ``aes128-test-key.bin`` file. Use a new
output path for each run.

.. warning::

   Decryption alone does not establish authenticity. The symmetric ciphers
   do not authenticate ciphertext. A digest match without signature
   verification is only consistency with an embedded, untrusted digest.
   Select a public key from an independently trusted source.

   Decrypted firmware, temporary files and Ghidra projects contain plaintext.
   Use a private directory with restrictive permissions/ACLs, including for
   temporary staging. An interrupted operation may leave a
   ``.wolfboot-decrypt-*.tmp`` file; ordinary deletion is not secure erasure.
   Do not upload or commit actual encryption secrets or confidential firmware.

The standalone tool rejects existing output files, requires an explicit header
size, and does not combine decryption with payload extraction. If necessary,
extract the payload in a second operation on the decrypted signed image. Wrong
keys, incorrect sizes, malformed padding and failed required verification
produce nonzero exit status. The extension's ``docs/encrypted-firmware.md``
contains the pinned upstream source review, additional mode examples, test
fixture provenance and the separate upstream encryption acceptance procedure.

Automatic ciphertext recognition, full partition dumps, delta/compression reconstruction,
embedded executable loaders, other hash and signature algorithms, and
device-specific boot authorization remain outside the supported scope.
