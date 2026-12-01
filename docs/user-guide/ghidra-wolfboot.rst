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

   The initial loader is a static inspection tool. It does not verify the
   image digest, signature, trusted key, or boot authorization. A successful
   import is not proof of integrity or authenticity.

Build and install
-----------------

Install `Ghidra 12.1.3 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.1.3_build>`_
with JDK 21. The included Gradle Wrapper downloads Gradle 9.1.0 on first use
if necessary. Ghidra 12.2 uses a different loader option API and is not yet
validated. Use an extension built for the installed Ghidra version.

The extension's source and detailed instructions are in
`ghidra/wolfBoot <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/wolfBoot>`_.
Its ``README.md`` links to the architecture, image format, regression tests
and roadmap. The normal Hazard3-Doom build does not require these tools.

**Windows PowerShell**, from the Hazard3-Doom repository root:

.. code-block:: powershell

   Set-Location .\ghidra\wolfBoot
   $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
   Test-Path "$env:GHIDRA_INSTALL_DIR\support\buildExtension.gradle"
   java -version
   .\gradlew.bat --version
   .\gradlew.bat --no-daemon clean check buildExtension

**Ubuntu / Linux / WSL Bash**, from the Hazard3-Doom repository root:

.. code-block:: bash

   cd ghidra/wolfBoot
   export GHIDRA_INSTALL_DIR=/opt/ghidra_12.1.3_PUBLIC
   test -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle"
   java -version
   ./gradlew --version
   ./gradlew --no-daemon clean check buildExtension

Replace the Ghidra installation path if necessary. The PowerShell path check
must report ``True``; the Bash check must succeed. The build runs the parser
regression harness and generates an installation ZIP in ``dist/`` within the
extension directory.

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

.. code-block:: powershell

   $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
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

Generate a synthetic image
--------------------------

Run the following commands from ``ghidra/wolfBoot``. Only Java 21 is needed
for the standalone parser and fixture generator.

**Windows PowerShell**:

.. code-block:: powershell

   .\tools\test-parser.ps1

If the downloaded script is blocked by Windows, review its contents and your
execution policy before running it. Where the policy permits, remove the
Internet zone marker from that individual trusted script using
``Unblock-File .\tools\test-parser.ps1``. Do not disable system-wide policy.

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh

Both scripts should report 36 regression checks passing, including 1,000
mutations. In either shell, generate and inspect the synthetic fixture:

.. code-block:: text

   java -cp build/parser-classes wolfboot.format.WolfBootParserTest build/fixtures
   java -cp build/parser-classes wolfboot.cli.WolfBootInspect build/fixtures/synthetic-wolfboot.bin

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

The import summary should report a 256-byte header, an 8-byte payload and
``Integrity and authenticity NOT CHECKED``.

.. figure:: ../images/Ghidra-wolfBoot.png
   :alt: Ghidra import summary for the synthetic wolfBoot image

   Successful synthetic firmware import in Ghidra 12.1.3 on Windows.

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

The extension also includes ``ghidra_scripts/CheckWolfBootImport.java`` for
checking the synthetic layout and payload bytes. Use Script Manager to add
that script directory and run the script. This automated Ghidra check and
headless import are still pending validation; see the extension testing notes.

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

Encrypted images, full partition dumps, delta/compression reconstruction,
embedded executable loaders, digest validation and signature verification
are not supported by this initial version. Actual upstream-generated signed
fixture validation is a subsequent development milestone.
