.. _walkthrough-wolfboot-blinky:

01 - Authenticated Blinky with wolfBoot
=======================================

Objective
---------

Build a small RISC-V application that illuminates the eight ULX3S LEDs in
sequence. Run it directly first, then sign it on the host computer and execute
it through a wolfBoot-based verifier on the FPGA. Finally, demonstrate that
altered or unauthorized firmware cannot execute through the verifier.

This exercise begins with a fresh software workspace and a working ULX3S-85F
Hazard3-Doom configuration. It uses Windows with Ubuntu under WSL for the
RISC-V build, Visual Studio for the native Windows signing tools, and Windows
OpenOCD and GDB for the physical board tests. No previous wolfBoot checkout,
Doom WAD, HDMI display, external JTAG adapter or cryptographic knowledge is
required. The ordinary Hazard3-Doom firmware and RTL are unchanged.

.. important::

   This is a **volatile authenticated execution demonstration**, not a
   production secure boot implementation. The trusted verifier is loaded into
   RAM through JTAG, which can also bypass it. The FPGA configuration is not
   authenticated. Persistent root of trust, rollback protection, update slots,
   encryption and secure storage are outside the scope of this exercise.
   Do not use production signing keys. Do not write flash in this exercise.

What you will learn
~~~~~~~~~~~~~~~~~~~

* The distinction between a native host program and a bare-metal RISC-V program.
* How ELF files, linker addresses, flat binaries and JTAG fit together.
* How a digital signature, public key and SHA-256 integrity check work together.
* How to build a pinned dependency, generate test keys, sign a payload and
  authenticate it before transferring control to the application.
* How to distinguish a deliberate rejection from a CPU fault using LEDs and GDB.

Exercise architecture
~~~~~~~~~~~~~~~~~~~~~

The FPGA is a programmable logic device containing the Hazard3 RV32 CPU and
its peripherals. The existing resident monitor initializes external SDRAM and
starts the timer. The host builds a separate application and verifier, which
are loaded into this already initialized memory for the exercise.

.. code-block:: text

   Host computer (Windows and WSL)          ULX3S-85F (Hazard3)
   -------------------------------          ------------------
   Build blinky.bin (RV32)                   Resident monitor initializes RAM
            |                                              |
   Sign using private key                   JTAG loads trusted verifier
            |                                              |
   Signed image (header + payload) -------> Staging RAM
                                                           |
   Public keystore linked into verifier --> Validate lengths and image type
                                                           |
                                            Verify SHA-256 and Ed25519
                                                           |
                                     +---------------------+------------------+
                                     | accepted                               | rejected
                                     v                                        v
                              Copy and compare payload                  Fixed LEDs 0xA5
                              Execute at 0x20400000                     No handoff
                              Walking LEDs

A private key authorizes firmware by creating a digital signature. A public
key permits verification of that signature, but does not permit signing new
firmware. SHA-256 calculates a digest of the firmware data and relevant header
fields; Ed25519 authenticates the digest against the trusted public key.
The verifier must pass both checks and the image validation checks before
copying the executable payload. Signing does not encrypt the firmware.

The files used in this exercise are in ``examples/wolfboot``. The native test
program models LED values and gate decisions, not the RISC-V processor or
real cryptography. Real cryptographic verification runs on Hazard3 in the
hardware tests below.

Step 1 - Prepare the equipment and tools
----------------------------------------

Required equipment:

* ULX3S-85F (LFE5U-85F), with the 64 MiB SDRAM Hazard3-Doom profile.
* Windows 11 x64 computer with Ubuntu under WSL and a data-capable USB cable
  connected to the board's ``US1`` port (onboard JTAG).
* A 3.3 V USB-to-UART adapter for observing the normal monitor prompt. Connect
  it as described in :doc:`../getting-started/no-install` (TX/RX crossed,
  common ground, VCC not connected).
* Visual Studio 2026 with the Desktop development with C++ workload, Windows
  SDK and CMake supporting the ``Visual Studio 18 2026`` generator.
* Python 3 on Windows if running the optional native Python tests; Python 3,
  Git, CMake, Ninja, a native C compiler and a bare-metal RISC-V GCC toolchain
  under WSL. The RISC-V toolchain must support RV32 and include its target C
  headers and matching objcopy.

Install WSL and the tools using :doc:`../getting-started/prerequisites`.
For the WSL native build tools, the following Ubuntu package command is a
starting point. **Run in Ubuntu/WSL Bash**, not PowerShell:

.. code-block:: bash

   sudo apt-get update
   sudo apt-get install git build-essential cmake ninja-build python3
   git --version
   cmake --version
   ninja --version
   gcc --version
   python3 --version

CMake 3.21 or later is required for the standalone example. Use a newer
CMake for the Visual Studio 2026 generator and the wolfBoot preset. The
verified Windows build used CMake 4.3.1-msvc1 and MSVC 19.51.36260.0; the
verified RV32 build used GNU 12.2.0. See the RISC-V GCC section of
:doc:`../getting-started/prerequisites` for installation and toolchain selection.
An existing ``/opt/riscv/bin/riscv32-unknown-elf-`` installation works.

Open **Developer PowerShell for Visual Studio 2026** from the Windows Start
menu. Check the native tools:

.. code-block:: powershell

   cmake --version
   cl
   cmake --help

Confirm that ``Visual Studio 18 2026`` appears in the list of generators.
The compiler may print usage information when invoked without a source file.

Shells and paths
~~~~~~~~~~~~~~~~

The remainder of the exercise uses three types of command prompt. Do not type
prompt characters (``$``, ``PS ...>`` or ``(gdb)``) as part of commands.

.. list-table::
   :header-rows: 1
   :widths: 26 38 36

   * - Prompt / application
     - Example working directory
     - Use
   * - Ubuntu / WSL Bash
     - ``/mnt/c/workspace/Hazard3-Doom/examples/wolfboot``
     - Git, Python, native Linux tests and RISC-V cross-compilation
   * - Windows Developer PowerShell
     - ``C:\workspace\Hazard3-Doom\examples\wolfboot``
     - Native Visual Studio builds, key generation and signing
   * - GDB (started from Windows PowerShell)
     - Inherits the example directory
     - Load, halt, inspect and run the physical processor

The two filesystem paths refer to the same files. They do not refer to two
independent clones. Do not reuse a CMake build directory across Windows and
WSL. Native Windows compilation in this exercise is limited to the CMake
host programs and signing tools; the repository's ordinary Bash build scripts
still run under WSL.

Each command block identifies its shell and working directory, or retains
those from the immediately preceding block. Run commands in order and stop
on unexpected errors. A Bash backslash at the end of a line continues that
command on the next line; it is not PowerShell syntax.

Step 2 - Obtain the example source
----------------------------------

If starting with no Hazard3-Doom checkout, use Ubuntu/WSL Bash:

.. code-block:: bash

   mkdir -p /mnt/c/workspace
   cd /mnt/c/workspace
   git clone --recursive https://github.com/ulx3s/Hazard3-Doom.git
   cd Hazard3-Doom

Use the project revision containing this walkthrough and the corresponding
``examples/wolfboot`` source (secure blinky v3 or later). If using a development
branch or fork, select the repository and branch supplied with the example
instead of assuming the example is present on upstream main. For an existing
checkout containing the files, skip cloning and enter that checkout directly.
Do not overwrite or discard local changes. Record the actual project revision
and any local example changes so another reader can reproduce the exercise.

**WSL Bash, repository root**:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom
   git rev-parse HEAD
   git status --short
   cd examples/wolfboot
   ls CMakeLists.txt secure/prepare_dependency.py secure/make_cases.py

If these files do not exist, stop and obtain the corresponding example
source. This documentation does not install the example code by itself.

Fresh exercise directories
~~~~~~~~~~~~~~~~~~~~~~~~~~

A new checkout should have no generated exercise files. For a repeat in an existing
checkout, use a new checkout or preserve the old generated directories before
starting. The dependency helper and fixture generator intentionally refuse to
overwrite existing files, and development keys must not be overwritten.

If repeating in the existing checkout, the following **optional WSL Bash**
commands move only this example's generated directories to a new backup
outside the repository. Close applications using these files first. Review the
listing before running the backup commands. Preserve the backup securely
because it may contain private keys. Do not use ``git clean`` or remove the
repository-level ``build/`` directory.

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/examples/wolfboot
   ls -ld build keys third_party 2>/dev/null

If the listed directories are the generated exercise directories you intend
to preserve, continue in the same WSL Bash terminal:

.. code-block:: bash

   backup=$(mktemp -d /mnt/c/workspace/wolfboot-exercise-backup.XXXXXXXX)
   printf 'Backup: %s\n' "$backup"
   for directory in build keys third_party; do
       if [ -d "$directory" ]; then
           mv -- "$directory" "$backup/" || break
       fi
   done

Do not proceed if any move fails. The backup is not used by subsequent
steps. On Windows, store it in a location accessible only to authorized users.

Step 3 - Build and test the native Windows example
--------------------------------------------------

The host program displays the LED sequence in the console without needing
an FPGA. CTest runs three regression tests, including a mock authentication
gate that checks the order of operations and failure handling.

**Windows Developer PowerShell**:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom\examples\wolfboot
   cmake -S . -B build/vs -G "Visual Studio 18 2026" -A x64
   cmake --build build/vs --config Debug
   ctest --test-dir build/vs -C Debug --output-on-failure
   .\build\vs\Debug\blinky_host.exe

Expected CTest result: ``100% tests passed, 0 tests failed out of 3``.
The tests are ``blinky_pattern``, ``blinky_host`` and ``secure_gate``.
The console program displays the sequence ``01 02 04 08 10 20 40 80`` in
hexadecimal, repeated twice. These are the eight LED bit masks.

If Python 3 is installed in Windows, also run the native staging fixture
regression from the same PowerShell directory:

.. code-block:: powershell

   python3 tests/test_secure_cases.py

Expect four passing tests. If the Windows Python launcher is installed instead,
use ``py -3 tests/test_secure_cases.py``. The WSL run in Step 4 is required
regardless of whether the optional Windows Python test is run.

Step 4 - Build and test the native WSL example
----------------------------------------------

Open Ubuntu/WSL Bash. Build the same host source with the native Linux
compiler in a different directory:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/examples/wolfboot
   cmake -S . -B build/host -G Ninja -DCMAKE_BUILD_TYPE=Release
   cmake --build build/host
   ctest --test-dir build/host --output-on-failure
   ./build/host/blinky_host
   python3 tests/test_secure_cases.py
   python3 tests/test_toolchain_discovery.py

Expected results:

* CTest: three passing tests, as on Windows.
* Secure staging fixture tests: four passing tests.
* RISC-V toolchain discovery tests: nine passing tests.

The discovery tests require POSIX and are intentionally skipped if run using
native Windows Python. No private keys or FPGA access are needed for these
host tests. If CMake reports a mismatch between ``C:/`` and ``/mnt/c/`` paths,
check the shell and build directory before trying again.

Step 5 - Cross-compile the RISC-V blinky application
----------------------------------------------------

A cross-compiler runs on the host but generates instructions for a different
processor, in this case Hazard3. The output is not a Windows or Linux program.
The toolchain file selects a matching compiler and objcopy from an explicit
``RISCV_PREFIX``, the ``TOOLCHAIN_PREFIX`` environment variable, PATH, or the
historical ``/opt/riscv/bin`` installation, in that order.

**WSL Bash, example directory**:

.. code-block:: bash

   cmake -S . -B build/rv32-auto -G Ninja \
     -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
     -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
   cmake --build build/rv32-auto
   ls -l build/rv32-auto/blinky.*
   sha256sum build/rv32-auto/blinky.bin

Expected build checkpoint:

.. code-block:: text

   PASS: RV32 ELF entry 0x20400000, 158 binary bytes

The exact size and hash can differ with a different compatible compiler or
source revision. For the tested GNU 12.2.0 build, the 158-byte payload SHA-256
was ``b9c02ff62bfc8cb7a9645e83fefb58fc0012b51841b7e36da3e98bdaaddde079``.

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - File in ``build/rv32-auto``
     - Purpose
   * - ``blinky.elf``
     - Executable and Linkable Format: addresses, executable sections and symbols for GDB.
   * - ``blinky.bin``
     - Flat executable payload, without an ELF header; input to the signing tool.
   * - ``blinky.map``
     - Linker map showing section and symbol placement.

If CMake cannot find a usable compiler, see Step 1. Set ``RISCV_PREFIX`` to
an absolute prefix including the trailing hyphen, for example
``-DRISCV_PREFIX=/opt/riscv/bin/riscv32-unknown-elf-``. Use a new build directory
if changing compilers and substitute that directory in all later commands.

Step 6 - Start the board and OpenOCD
------------------------------------

Use a known-working, board-matched ULX3S-85F Hazard3-Doom FPGA configuration.
If the board does not already have one, use the temporary FPGA SRAM programming
procedure in :doc:`../getting-started/no-install` (Steps 1 through 4 only),
selecting ``fpga_ulx3s_85f.bit`` and checking its inventory and board profile.
Alternatively build and qualify the ULX3S-85F configuration as described in
:doc:`../getting-started/build`. Do not use a bitstream built for an incorrect
FPGA device or an unqualified timing result.

Connect the UART at 115200 baud, 8 data bits, no parity, one stop bit and no
flow control. Wait for the monitor banner and ``>`` prompt. Use monitor ``s``
to check the current memory configuration; confirm the 64 MiB SDRAM heap
includes the exercise regions described in Step 10. Remove any SD card used
for automatic Doom boot before starting the board. Do not launch Doom, upload
a Doom image or allocate its heap during this exercise.

Disconnect the browser FPGA flasher from JTAG when done. Close other debugger
sessions. The onboard FTDI interface is sufficient; Tigard is not required.
See :doc:`../user-guide/web-flasher` and :doc:`../user-guide/jtag-debugging`
for Windows USB driver setup and adapter ownership.

Open a separate **Windows PowerShell (terminal 1)** window. From the repository
root, start OpenOCD, which provides the connection between USB JTAG and GDB:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom
   .\scripts\start-openocd.bat

Confirm that the selected configuration is
``openocd/ulx3s-85f-openocd.cfg``. Expected output includes:

.. code-block:: text

   JTAG tap: lfe5u85.hazard3 tap/device found: 0x41113043
   Examined RISC-V core; found 1 harts
   hart 0: XLEN=32, misa=0x40801106
   Listening on port 3333 for gdb connections

A hart is a hardware execution thread. Leave this terminal open. If the
configuration or target is wrong, or OpenOCD cannot examine the core, stop
and resolve the board/driver issue before continuing.

Step 7 - Run the unsigned blinky hardware baseline
--------------------------------------------------

This independent hardware test establishes that the CPU, memory, timer,
LED output and JTAG access work before introducing cryptography.

Open **Windows PowerShell (terminal 2)**:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom\examples\wolfboot
   ..\..\bin\gdb\riscv-none-elf-gdb.exe .\build\rv32-auto\blinky.elf

GDB is the GNU debugger. It connects to OpenOCD over TCP, reads and writes
processor memory and registers, and controls execution. Enter the following
at the **GDB prompt** (not PowerShell):

.. code-block:: text

   target extended-remote 127.0.0.1:3333
   monitor halt
   info registers pc sp
   load
   compare-sections

Use the numeric IPv4 address. In the tested Windows GDB, ``localhost`` caused
error 138. Do not proceed if the connection, load or comparison fails. Do not
issue ``reset halt``: the monitor must already have initialized SDRAM and the
timer. The loaded ``.text`` section should match on readback.

**GDB**:

.. code-block:: text

   set $pc = 0x20400000
   continue

The program counter (PC) selects the next instruction to execute. The
application startup code initializes its own stack pointer (SP). Observe D0
through D7 illuminate one at a time, repeating continuously. Press Ctrl-C in
the GDB terminal to halt the processor, then inspect its registers:

.. code-block:: text

   info registers pc sp
   x/4wx 0x20400000

For the tested build, PC was ``0x20400074``, SP was ``0x2040fff0`` and the
first instruction word was ``0x30047073``. Record the first word for comparison
in the authenticated test. Exit GDB with ``quit`` and confirm detachment if
prompted. Detaching may resume execution, so the LEDs may continue walking.
Leave the board powered and OpenOCD running; the initialized SDRAM is needed
later. If the board is reset or loses power, restore the normal monitor first
as in Step 6. This unsigned JTAG load deliberately bypasses authentication.

Step 8 - Initialize the pinned wolfBoot dependency
--------------------------------------------------

wolfBoot supplies the image format and authentication routines; wolfSSL's
wolfCrypt supplies the cryptographic primitives. The dedicated checkout is
separate from the Hazard3-Doom source tree's normal submodules and from any
other wolfBoot development workspace.

Use the project fork `gojimmypi/wolfBoot <https://github.com/gojimmypi/wolfBoot>`_
and its ``hazard3-doom-dev`` development branch. Pin the exact tested commit,
not the moving branch head, to reproduce the experiment.

**WSL Bash, example directory**:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/examples/wolfboot
   revision=a0ebbe60d50282a4b7bdc2e7e790facfd515e042
   python3 secure/prepare_dependency.py \
     --source https://github.com/gojimmypi/wolfBoot.git \
     --revision "$revision"
   git -C third_party/wolfBoot remote -v
   git -C third_party/wolfBoot rev-parse HEAD
   git -C third_party/wolfBoot submodule status

Expected revisions:

.. code-block:: text

   wolfBoot: a0ebbe60d50282a4b7bdc2e7e790facfd515e042
   wolfSSL:  c81176ab76f02538ea8caaa414bb4390adaa7c7e

The helper creates ``third_party/wolfBoot`` with detached HEAD at the selected
commit and initializes only ``lib/wolfssl`` at its recorded gitlink. A leading
space on the wolfSSL submodule status line means it matches the gitlink.
A leading minus on the other submodule lines means they are not initialized;
this is intentional. No other wolfBoot submodules are needed here. Do not
run a recursive update that fetches unrelated dependencies.

On shared Windows/WSL checkouts, Windows Git may report executable-bit-only
changes on files checked out under WSL. Set this repository-local preference
for the two dependency checkouts only (not globally):

.. code-block:: bash

   git -C third_party/wolfBoot config --local core.filemode false
   git -C third_party/wolfBoot/lib/wolfssl config --local core.filemode false
   git -C third_party/wolfBoot status --short
   git -C third_party/wolfBoot/lib/wolfssl status --short

Both status commands should be empty. This does not change the committed modes
or grant executable permissions; it tells Git not to report working-tree
mode differences. On native Linux filesystems that preserve executable bits,
leave the normal Git setting enabled. Investigate real content differences
instead of discarding them. The verifier build checks the pin and tracked
source integrity.

Step 9 - Build the native signing tools and sign the application
----------------------------------------------------------------

Build the host tools from the same pinned sources rather than reusing older
executables. The Visual Studio preset and target names are wolfBoot's own
CMake configuration. The generated project names ``keygen_build`` and
``sign_host`` differ from the executable filenames ``keygen.exe`` and
``sign.exe``.

**Windows Developer PowerShell**:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom\examples\wolfboot\third_party\wolfBoot
   cmake --preset vs2026 -B ../../build/keytools-vs
   cmake --build ../../build/keytools-vs --config Debug --target keytools
   Get-ChildItem ..\..\build\keytools-vs\Debug\*.exe
   git status --short

Expected outputs: ``keygen.exe`` and ``sign.exe`` in
``examples/wolfboot/build/keytools-vs/Debug``. The dependency working tree
should remain clean. The preset selects Ed25519 and SHA256. Only the host
keytools target is built; no upstream FPGA or simulator firmware is needed.
The verified workflow uses Windows keytools; native WSL signing tools are
not required for this exercise.

Create two independent development keys
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

One key represents the authorized developer. The other represents an
unauthorized signer and is used only for a negative test. A different key
must be generated in each directory. The private signing key is not compiled
into the verifier. Only the trusted public ``keystore.c`` is linked into it.

**Windows Developer PowerShell**:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom\examples\wolfboot
   $root = (Get-Location).Path
   $keygen = Join-Path $root 'build\keytools-vs\Debug\keygen.exe'
   $sign = Join-Path $root 'build\keytools-vs\Debug\sign.exe'
   Test-Path $keygen
   Test-Path $sign
   git check-ignore keys/trusted/dev-key.der keys/wrong/dev-key.der

Both path checks must return ``True`` and both key paths must appear in the
Git ignore output. If either key directory already exists, stop: use the
fresh workspace procedure in Step 2. Git ignore rules are not access control;
keep all private keys confidential and out of commits, logs and shared files.

**Windows Developer PowerShell, example directory**:

.. code-block:: powershell

   if ((Test-Path keys\trusted) -or (Test-Path keys\wrong)) {
       throw 'Existing keys found. Use a fresh exercise workspace.'
   }
   New-Item -ItemType Directory -Path keys\trusted, keys\wrong -ErrorAction Stop
   Copy-Item build\rv32-auto\blinky.bin keys\trusted\blinky.bin -ErrorAction Stop
   Copy-Item build\rv32-auto\blinky.bin keys\wrong\blinky.bin -ErrorAction Stop

   foreach ($kind in @('trusted', 'wrong')) {
       $dir = Join-Path $root "keys\$kind"
       Push-Location $dir
       try {
           & $keygen --ed25519 --no-overwrite -g dev-key.der -keystoreDir $dir
           if ($LASTEXITCODE -ne 0) {
               throw "Key generation failed: $kind"
           }
           & $sign --ed25519 --sha256 blinky.bin dev-key.der 1
           if ($LASTEXITCODE -ne 0) {
               throw "Signing failed: $kind"
           }
       } finally {
           Pop-Location
       }
   }
   Get-ChildItem keys -Recurse -File | Select-Object FullName,Length

The signing command's final ``1`` is the firmware version. The default target
partition ID is also 1; these are separate fields. The tool should report
``ED25519``, ``SHA256``, ``Manifest header size: 256`` and successful image
creation for each key. For the 158-byte payload, expect these files in each
of ``keys/trusted`` and ``keys/wrong``:

.. list-table::
   :header-rows: 1
   :widths: 32 18 50

   * - File
     - Bytes (tested)
     - Meaning
   * - ``dev-key.der``
     - 64
     - Private signing key material. Keep on the host.
   * - ``keystore.c``
     - 2387
     - Generated C source containing the public keystore.
   * - ``keystore.der``
     - 48
     - Generated binary public keystore.
   * - ``blinky.bin``
     - 158
     - Copy of the original unsigned payload.
   * - ``blinky_v1_signed.bin``
     - 414
     - 256-byte wolfBoot manifest followed by the executable payload.

Key values and signed image hashes change when fresh keys are generated.
The two signed images must differ. Do not use ``keys/wrong/keystore.c`` in the
verifier build. Do not load a signed image directly as an executable: its
first bytes are a manifest, not RISC-V instructions.

Step 10 - Prepare the test images and compile the verifier
----------------------------------------------------------

The application and verifier use temporary, nonoverlapping areas of the
normal 64 MiB SDRAM profile's Doom heap. The reservation is not available to
Doom while this exercise is running. Addresses below are inclusive.

.. list-table::
   :header-rows: 1
   :widths: 25 39 36

   * - Region
     - Address range
     - Purpose
   * - Application
     - ``0x20400000..0x2040EFFF``
     - Up to 60 KiB of application code/data.
   * - Application stack
     - ``0x2040F000..0x2040FFFF``
     - 4 KiB stack; initial SP ``0x20410000``.
   * - Staging
     - ``0x20500000..0x2050FFFF``
     - 64 KiB input buffer.
   * - Verifier
     - ``0x20600000..0x206EFFFF``
     - Code, public key, static data and BSS.
   * - Verifier stack
     - ``0x206F0000..0x206FFFFF``
     - 64 KiB stack; initial SP ``0x20700000``.

These are reserved capacities, not measured memory utilization. The signed
image buffer has its own four-byte little-endian length prefix, followed by
the wolfBoot manifest and payload and zero padding to 65536 bytes. This prefix
is specific to the exercise, not part of the wolfBoot signed image format.

Generate the test fixtures
~~~~~~~~~~~~~~~~~~~~~~~~~~

**WSL Bash**:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/examples/wolfboot
   sha256sum keys/trusted/blinky_v1_signed.bin keys/wrong/blinky_v1_signed.bin
   python3 secure/make_cases.py \
     --signed keys/trusted/blinky_v1_signed.bin \
     --wrong-key keys/wrong/blinky_v1_signed.bin \
     --payload build/rv32-auto/blinky.bin \
     --output build/secure-cases
   ls -l build/secure-cases/

The generator checks image layout and matching application payloads, but does
not verify signatures. Expect eight files, each exactly 65536 bytes:

* ``valid.bin`` - unmodified trusted signed image.
* ``wrong-key.bin`` - the same payload signed using the other key.
* ``payload-corrupt.bin`` - one bit flipped in the executable payload.
* ``signature-corrupt.bin`` - one bit flipped in the Ed25519 signature.
* ``truncated.bin`` - last byte removed from the signed image.
* ``oversized.bin`` - manifest payload size changed to ``0xffffffff``.
* ``unsigned.bin`` - raw unsigned application without a manifest.
* ``empty.bin`` - zero-length image.

The full-size buffer ensures each load overwrites the previous input,
including stale trailing data. If generation reports that a file exists,
use fresh output as in Step 2; the helper never overwrites existing cases.

Compile the verifier
~~~~~~~~~~~~~~~~~~~~

**WSL Bash, example directory**:

.. code-block:: bash

   revision=a0ebbe60d50282a4b7bdc2e7e790facfd515e042
   cmake -S . -B build/secure -G Ninja \
     -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
     -DHAZARD3_TARGET=ON \
     -DHAZARD3_WOLFBOOT=ON \
     -DWOLFBOOT_REVISION="$revision" \
     -DWOLFBOOT_KEYSTORE="$PWD/keys/trusted/keystore.c" \
     -DCMAKE_BUILD_TYPE=MinSizeRel
   cmake --build build/secure
   ls -l build/secure/secure_blinky.*
   sha256sum build/rv32-auto/blinky.bin build/secure/blinky.bin

The two unsigned blinky hashes should match. Expected build output for the
verified compiler and source revisions:

.. code-block:: text

   PASS: RV32 ELF entry 0x20400000, 158 binary bytes
   PASS: RV32 ELF entry 0x20600000, 13532 binary bytes

The verifier includes wolfBoot image verification, required wolfCrypt code,
Hazard3 startup and HAL, the application gate and the trusted public
keystore. It does not include the complete upstream flash/update state machine.
The build validates the ELF and flat binary layout, but not runtime
cryptographic correctness. If it fails, retain the full log; never disable
verification to make the code build.

Step 11 - Run the trusted signed firmware
-----------------------------------------

Ensure the board is still initialized from Step 6, and OpenOCD is running.
If starting a new session, complete Step 6 again before loading the verifier.
Use a new GDB session with the verifier ELF, not the blinky ELF.

**Windows PowerShell (terminal 2)**:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom\examples\wolfboot
   ..\..\bin\gdb\riscv-none-elf-gdb.exe .\build\secure\secure_blinky.elf

**GDB**:

.. code-block:: text

   target extended-remote 127.0.0.1:3333
   monitor halt
   set substitute-path /mnt/c/workspace/Hazard3-Doom C:/workspace/Hazard3-Doom
   show substitute-path
   load
   compare-sections

The path substitution allows Windows GDB to find the WSL-compiled C sources.
Adjust both paths if the checkout is elsewhere. The reference build produced
``.text`` at ``0x20600000`` (13484 bytes) and ``.keystore`` at ``0x206034ac``
(48 bytes). Both sections must match. A CP1252 to UTF-32 warning was observed
in Windows GDB but did not prevent debugging.

Invalidate the first instruction of the old unsigned application to show
that the new payload is actually installed by the verifier. This writes only
volatile SDRAM. Load the valid staging image, not ``blinky.elf``:

.. code-block:: text

   set {unsigned int}0x20400000 = 0
   x/4wx 0x20400000
   restore build/secure-cases/valid.bin binary 0x20500000
   x/8wx 0x20500000

Confirm the first application word is zero. The restore must report the range
``0x20500000`` to ``0x20510000`` (exclusive end). For the reference payload,
the first three staging words must be:

.. code-block:: text

   0x20500000:  0x0000019e  0x464c4f57  0x0000009e

They represent the 414-byte signed image length, the wolfBoot ``WOLF`` magic
and the 158-byte payload length. If using a different compiler, lengths may
change consistently with the actual payload size.

**GDB**:

.. code-block:: text

   set $pc = 0x20600000
   continue

Observe the eight LEDs walking. Press Ctrl-C once in the GDB terminal, then
inspect the result:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

PASS criteria (all required):

* Walking LEDs.
* ``secure_status`` is ``0x0``.
* PC is in the application range, not in the verifier; reference PC ``0x20400074``.
* SP is in the application stack; reference SP ``0x2040fff0``.
* First application word restored to the original value from Step 7
  (``0x30047073`` in the reference build).

A walking LED pattern by itself is insufficient evidence: it might be an old
application. The invalidation and readback checks establish that this boot
path installed the authenticated payload. Leave the processor halted at the
GDB prompt for the next test.

Step 12 - Reject firmware signed with the wrong key
---------------------------------------------------

All remaining hardware tests use the same GDB session, verifier ELF and
trusted public key. Do not rebuild the verifier, change its keystore or
reload unsigned blinky between cases. Startup reinitializes the verifier
on each invocation. The processor must be halted before each restore. Stop on any GDB restore or memory-write error; do not continue on partial input.

This first rejection test uses a valid signed image for the same application,
but the signature belongs to a key not present in the trusted keystore.

**GDB, with the processor halted**:

.. code-block:: text

   restore build/secure-cases/wrong-key.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Wait for the LEDs to settle. D0, D2, D5 and D7 must be on; the other four
must be off. This is the fixed hexadecimal rejection value ``0xA5``.

.. code-block:: text

   LED:    D7 D6 D5 D4 D3 D2 D1 D0
   State:   1  0  1  0  0  1  0  1

Press Ctrl-C in GDB, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000
   list secure_reject

Expected status: ``0x6`` (authentication failure). PC must be inside
``secure_reject()`` in the verifier (reference PC ``0x20600052``), SP must
be within the verifier stack (reference SP ``0x206ffff0``), and the first
application word must remain ``0x00000000``. The source listing should show
the assignment of ``0xa5u`` to ``GPIO_OUT`` and the infinite loop.

These checks apply to every rejection test below. An arbitrary hang, trap,
wrong status, walking LEDs or a modified application entry word is a failure,
not a successful rejection. Leave GDB halted between tests. Do not enter
``continue`` again until you have staged the next case and set the PC.

Step 13 - Reject a corrupted executable payload
-----------------------------------------------

One bit of the trusted application's executable payload has been flipped
without regenerating its manifest or signature. Its SHA-256 digest must
no longer match the expected digest.

**GDB**:

.. code-block:: text

   restore build/secure-cases/payload-corrupt.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe fixed ``0xA5`` LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status: ``0x5`` (integrity failure). The PC and SP must remain in
the verifier's rejection loop and stack, respectively. The application entry
word must remain zero. This demonstrates detection of altered content.

Step 14 - Reject a corrupted signature
--------------------------------------

The trusted image's payload remains intact, but one bit of its 64-byte
Ed25519 signature has been changed.

**GDB**:

.. code-block:: text

   restore build/secure-cases/signature-corrupt.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

The LEDs may briefly turn off during verification. Wait for the fixed
``0xA5`` pattern, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status for the pinned revision: ``0x6`` (authentication failure).
The PC must be in ``secure_reject()``, SP in the verifier stack, and the
application entry word zero. This demonstrates detection of altered signature
bytes, independently of payload corruption.

Step 15 - Reject a truncated image
----------------------------------

The fixture removes the last byte from the signed image, leaving its manifest
payload length unchanged. The four-byte staging length reflects the actual
shorter image. The verifier must reject the inconsistent lengths before
calling the cryptographic verifier.

**GDB**:

.. code-block:: text

   restore build/secure-cases/truncated.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe fixed ``0xA5`` LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status: ``0x3`` (invalid payload length). Confirm execution remains
in ``secure_reject()``, SP is within the verifier stack, and the application
entry word remains zero.

Step 16 - Reject an oversized image declaration
-----------------------------------------------

The fixture changes the manifest payload length to ``0xffffffff`` while
keeping the actual staging image size unchanged. The verifier must reject
this declaration before reading or copying data beyond the permitted bounds.

**GDB**:

.. code-block:: text

   restore build/secure-cases/oversized.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe fixed ``0xA5`` LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status: ``0x3`` (invalid payload length). Confirm execution remains
in ``secure_reject()``, SP is within the verifier stack, and the application
entry word remains zero.

Step 17 - Reject unsigned firmware
----------------------------------

The staging buffer contains only the original unsigned blinky payload, not a
wolfBoot manifest. This is the same application that worked when loaded
directly through JTAG in Step 7. It must not execute through the verifier.

**GDB**:

.. code-block:: text

   restore build/secure-cases/unsigned.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe fixed ``0xA5`` LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status for the 158-byte unsigned payload: ``0x1`` (invalid staged
image length), because it is smaller than the required 256-byte manifest.
For a different compiler producing a payload larger than the header, the
bad-magic check may instead return ``0x2``. Confirm execution remains in
``secure_reject()``, SP is within the verifier stack, and the application
entry word remains zero. There is no unsigned fallback in this example.

Step 18 - Reject an empty image
-------------------------------

This fixture declares a zero-length image. The entire staging reservation is
still written, so no previously accepted image remains in the input buffer.

**GDB**:

.. code-block:: text

   restore build/secure-cases/empty.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe fixed ``0xA5`` LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status: ``0x1`` (invalid staged image length). Confirm execution
remains in ``secure_reject()``, SP is within the verifier stack, and the
application entry word remains zero.

Step 19 - Repeat the trusted firmware test
------------------------------------------

After all rejection tests, repeat the original trusted image to ensure that
the normal verification and handoff path still works. Do not reset the board
or reload the verifier for this recovery test.

**GDB**:

.. code-block:: text

   restore build/secure-cases/valid.bin binary 0x20500000
   set {unsigned int}0x20400000 = 0
   set $pc = 0x20600000
   continue

Observe walking LEDs, press Ctrl-C, then enter:

.. code-block:: text

   p/x secure_status
   info registers pc sp
   x/4wx 0x20400000

Expected status: ``0x0``. PC must be inside blinky, SP within the application
stack, and the first instruction restored to the reference value recorded
in Step 7. All Step 11 acceptance criteria must pass again.

Step 20 - Record the results and restore normal operation
---------------------------------------------------------

Use the following table as the exercise completion checklist. Record the
actual status, LED pattern, PC, SP and application entry word for each case.
All nine hardware cases must meet the expected result. The status values
below are specific to this example, not universal wolfBoot error codes.

.. list-table:: Hardware test checklist and initial validation record
   :header-rows: 1
   :widths: 8 29 15 22 26

   * - Step
     - Fixture
     - Expected status
     - Expected LEDs
     - Reference result
   * - 11
     - ``valid.bin``
     - ``0x0``
     - Walking
     - PASS, ``0x0``
   * - 12
     - ``wrong-key.bin``
     - ``0x6``
     - Fixed ``0xA5``
     - PASS, ``0x6``
   * - 13
     - ``payload-corrupt.bin``
     - ``0x5``
     - Fixed ``0xA5``
     - PASS, ``0x5``
   * - 14
     - ``signature-corrupt.bin``
     - ``0x6``
     - Fixed ``0xA5``
     - PASS, ``0x6``
   * - 15
     - ``truncated.bin``
     - ``0x3``
     - Fixed ``0xA5``
     - Not yet tested
   * - 16
     - ``oversized.bin``
     - ``0x3``
     - Fixed ``0xA5``
     - Not yet tested
   * - 17
     - ``unsigned.bin``
     - ``0x1``
     - Fixed ``0xA5``
     - Not yet tested
   * - 18
     - ``empty.bin``
     - ``0x1``
     - Fixed ``0xA5``
     - Not yet tested
   * - 19
     - ``valid.bin`` (repeat)
     - ``0x0``
     - Walking
     - Not yet tested

Reference validation as of November 30, 2026: both native CTest runs passed
3/3, the Python staging tests passed 4/4, the toolchain tests passed 9/9,
the pinned dependencies and native Windows keytools built successfully,
the unsigned physical blinky ran, both signed images were generated, and
both RV32 ELFs compiled and passed their layout checks. Steps 11 through 14
passed on the physical ULX3S-85F with the status values shown above. Steps 15
through 19 are expected results based on the implementation, not yet observed
hardware results. The complete fresh-start procedure on this page still needs
a repeat qualification run.

To save a debugging record, use the GDB terminal output or enable logging
at the start of a future run (``set logging file build/secure-hardware.log``,
``set logging enabled on``). Include compiler versions, Git revisions, signed
image hashes, board revision and the observations above. Do not include private
keys in the record.

When done, halt execution with Ctrl-C if necessary, enter ``quit`` in GDB and
confirm detachment if requested. Close OpenOCD with Ctrl-C in its own terminal.
Disconnect other JTAG clients. Power-cycle the board if its normal firmware
is installed in flash, or reload the known-working volatile FPGA image if it
is not. Wait for the original monitor prompt. The exercise does not modify
persistent FPGA flash or SD card contents. Restore the SD card only when
ready to return to normal operation.

Troubleshooting and diagnostic reference
----------------------------------------

The following values correspond to the ``secure_result`` enumeration in
``examples/wolfboot/secure/gate.h``. The LED rejection loop is implemented
in ``secure/hazard3_hal.c``.

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Status (hex)
     - Meaning
   * - ``0x0``
     - Success; application handoff.
   * - ``0x1``
     - Invalid staging buffer or image length.
   * - ``0x2``
     - Missing or invalid wolfBoot image magic.
   * - ``0x3``
     - Invalid or inconsistent payload length.
   * - ``0x4``
     - Invalid image descriptor or image type.
   * - ``0x5``
     - Integrity verification failed.
   * - ``0x6``
     - Authenticity verification failed.
   * - ``0x7``
     - Expected verification flags not set.
   * - ``0x8``
     - Copied application data did not match the verified payload.
   * - ``0x9``
     - Unexpected application return or example panic.
   * - ``0xA``
     - Verification in progress.

If verification appears to hang, interrupt GDB and inspect PC, SP and
``secure_status``. A status of ``0xA`` that does not complete, an unexpected
trap, or all LEDs remaining off is not a passing test. Internal wolfBoot
panics and CPU traps may not produce the normal rejection pattern. Record
all diagnostics before resetting the target.

Common issues:

* **CMake cache mismatch:** Windows and WSL build directories must be separate.
  Check Step 3 or Step 4 before rebuilding. Do not delete signing keys.
* **Missing wolfBoot preset:** verify the fork and exact pinned commit from
  Step 8; do not substitute a different upstream branch without qualification.
* **Dirty dependency checkout:** in both repositories use ``git diff --summary``
  and ``git diff --numstat`` to distinguish file mode changes from content
  changes. The Windows/WSL setting in Step 8 handles mode-only discrepancies.
  Do not reset a checkout with unknown edits.
* **No target connection:** verify USB/JTAG ownership, the correct OpenOCD
  config, and port 3333. Close other GDB clients. A raw TCP port probe may
  appear as a rejected GDB connection in OpenOCD; rely on the actual GDB
  remote connection result. Use ``127.0.0.1`` rather than ``localhost``.
* **Source file not found:** use the Step 11 ``set substitute-path`` command
  to map WSL source paths to Windows paths. This does not modify the ELF.
* **Wrong LED result or readback mismatch:** stop. Confirm the monitor
  initialized SDRAM, the board profile matches, the correct verifier ELF
  and staging file are loaded, and the trusted public keystore was used.
* **Correct image unexpectedly rejected:** verify the payload hash and the
  original key pair. If keys or payloads change, regenerate the signed images
  and all fixtures in a fresh output directory, rebuild the verifier with
  the corresponding trusted public keystore and reload it. Do not bypass
  authentication.

For background on the physical debug interface and memory system, see
:doc:`../user-guide/jtag-debugging`, :doc:`../architecture/memory-map` and
:doc:`../architecture/hazard3/debug`.

Source tour
-----------

The files below are relative to ``examples/wolfboot`` in Hazard3-Doom.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - File or directory
     - Responsibility
   * - ``blinky/pattern.c``, ``blinky/host.c``
     - Walking LED algorithm and host demonstration.
   * - ``blinky/hazard3.c``, ``blinky/start.S``, ``blinky/link.ld``
     - Physical LED/timer operations, startup and application memory layout.
   * - ``cmake/riscv32-gcc.cmake``
     - RISC-V compiler discovery and cross-compile configuration.
   * - ``secure/prepare_dependency.py``
     - Create the pinned wolfBoot and wolfSSL checkout.
   * - ``secure/make_cases.py``
     - Generate full-size staging buffers for the eight distinct input cases.
   * - ``secure/gate.c``, ``secure/gate.h``
     - Validate lengths and magic, invoke verification, and copy/compare
       only an accepted payload. Defines the example diagnostic codes.
   * - ``secure/verify.c``
     - Adapter to the wolfBoot memory-image verification API.
   * - ``secure/hazard3_hal.c``, ``secure/start.S``, ``secure/link.ld``
     - Target HAL, LED rejection loop, verifier startup and RAM reservation.
   * - ``secure/CMakeLists.txt``, ``secure/target.h``
     - Pinned source integration and target configuration.
   * - ``tests/``
     - Host regressions and ELF layout checks.

Further reading
---------------

* `wolfBoot project and documentation <https://github.com/wolfSSL/wolfBoot>`_
* `Pinned wolfBoot source used in this exercise <https://github.com/gojimmypi/wolfBoot/tree/a0ebbe60d50282a4b7bdc2e7e790facfd515e042>`_
* `Pinned wolfSSL source used in this exercise <https://github.com/wolfSSL/wolfssl/tree/c81176ab76f02538ea8caaa414bb4390adaa7c7e>`_
* :doc:`../architecture/hazard3/index`

Completion of this exercise establishes a foundation for future examples
involving a persistent bootloader, firmware updates and authenticated Doom.
It does not establish a hardware-enforced security boundary against an
attacker with access to JTAG or the FPGA configuration.
