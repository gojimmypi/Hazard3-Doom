Renode: from instructions to virtual LEDs
=========================================

This exercise introduces :term:`Renode`, a :term:`functional simulator <Functional simulation>` that runs
firmware on a software model of a computer. No FPGA, JTAG adapter, Doom WAD
or signing key is needed. Start with three machine instructions, then run
compiled RISC-V firmware, control a custom GPIO peripheral and automate the
same checks with :term:`Robot Framework`.

Unlike RTL simulation (for example Verilator), Renode executes instructions
and models software-visible peripherals without simulating every hardware
clock edge. This is useful for testing firmware behavior before using a board.
It does not establish cycle accuracy, FPGA timing closure or complete ISA
compliance. This exercise uses a generic RiscV32 model, not Hazard3 RTL.

Prerequisites and installation
------------------------------

Use an existing Hazard3-Doom checkout containing ``renode/``. Only Renode,
.NET, Python, OpenSSL and a compatible bare-metal RISC-V toolchain are needed.
Yosys, nextpnr, Project Trellis, OpenOCD, a Doom WAD and an FPGA are not needed
for these exercises. On Windows use WSL Bash for the build and regression;
native Ubuntu uses the same commands with its own checkout path. Substitute
your actual checkout path throughout. No USB device or graphical desktop is
required.

Use GCC 12 or newer with matching binutils supporting RV32IMC, Zicsr,
Zifencei, :term:`Zba`, :term:`Zbb` and :term:`Zbs`. GCC 12.2 with binutils 2.40 was validated locally;
Ubuntu 24.04 GCC 13.2 with binutils 2.42 passed CI. The stock Ubuntu 22.04
``gcc-riscv64-unknown-elf`` (10.2) is too old for the current ISA options.
On Ubuntu 22.04, use a compatible Linux x64 bare-metal toolchain, for example
an appropriate release of `xPack RISC-V GCC <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_, rather than the stock compiler.
See :doc:`../getting-started/prerequisites` for general toolchain guidance.
On Ubuntu 24.04 the distribution packages can be installed as follows.

**WSL Ubuntu 24.04 / native Ubuntu 24.04 Bash:**

.. code-block:: bash

   sudo apt update
   sudo apt install gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf

Renode (official website `renode.io <https://renode.io/>`_) is written in
:term:`C#` and uses the :term:`.NET` runtime on the :term:`Host`. Neither .NET
nor Python is part of the :term:`Guest` RISC-V firmware. The :term:`SDK` is
optional for additional .NET development: the Linux CI run passed, including
the custom C# peripheral, with only the .NET 10 runtime installed. An existing
.NET 10 SDK installation is also suitable; do not uninstall it for this exercise.
The Debian package needs a compatible .NET runtime; portable
Renode releases bundle it. Other Ubuntu versions may need different .NET
installation steps. See `Renode installation <https://renode.readthedocs.io/en/latest/introduction/installing.html>`_
and `Microsoft .NET on Ubuntu <https://learn.microsoft.com/en-us/dotnet/core/install/linux-ubuntu>`_.

**WSL Ubuntu 22.04 / native Ubuntu 22.04 Bash (x64):** install once. The
SHA-256 check must succeed before the package is installed. Stop if any
installation command fails. The checksum is specific to this release asset.

.. code-block:: bash

   sudo apt update
   sudo apt install software-properties-common python3-venv python3-pip wget openssl
   sudo add-apt-repository ppa:dotnet/backports
   sudo apt update
   sudo apt install dotnet-runtime-10.0

   cd /tmp
   wget https://github.com/renode/renode/releases/download/v1.17.1/renode_1.17.1_amd64.deb
   printf '%s  %s\n' 56617b19c42e1ed9d674e201cf243c05593f20f221b6377db8251adbcd69cfa0 renode_1.17.1_amd64.deb | sha256sum --check && \
       sudo apt install ./renode_1.17.1_amd64.deb

Install the Python dependencies from the installed Renode release in a
separate Python virtual environment. Activate it again in every new shell.

**WSL / Ubuntu Bash:**

.. code-block:: bash

   mkdir -p ~/.venvs
   python3 -m venv ~/.venvs/renode-1.17.1
   source ~/.venvs/renode-1.17.1/bin/activate
   python -m pip install -r /opt/renode/tests/requirements.txt
   python -m pip check
   python -c 'import robot; print("Robot Framework", robot.__version__)'
   renode --version
   dotnet --info

Expected versions in the validated environment: Renode 1.17.1, .NET 10.0.15,
Robot Framework 6.1 and no broken Python requirements. Robot's command-line
``--version`` can return 251 even when installed correctly; importing the
module is the appropriate availability check. Do not install unrelated
packages to satisfy the script's internal ``check`` function.

1. Build and inspect the firmware
---------------------------------

**WSL / Ubuntu Bash:**

The script discovers the compiler automatically. If necessary, set ``RISCV_CC``
to the full path of your installed Linux GCC executable (not a Windows EXE).
For example, the validated WSL compiler is at
``/opt/riscv/bin/riscv32-unknown-elf-gcc``. Check the selected toolchain before
building; GCC's ``-print-prog-name`` selects its matching binutils.

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   cc=$(bash tools/build-probes.sh --print-compiler)
   "$cc" --version
   bash tools/build-probes.sh
   objdump=$("$cc" -print-prog-name=objdump)
   readelf=$("$cc" -print-prog-name=readelf)
   "$objdump" -d build/cpu-probe.elf
   "$readelf" -h -l -A build/cpu-probe.elf

The script discovers GCC (or accepts ``RISCV_CC``), assembles each ``.S``
source into a named ``.o`` object, and links with ``examples/probe.ld``.
The linker script puts the entry point at ``0x20400000``. ELF files preserve
symbols and debug information; the ELF validator checks architecture, entry,
ABI flags and :term:`PT_LOAD` segment bounds, alignment and overlap. Objdump shows
instructions; readelf shows headers and segments. Adjust the binutils paths
if your toolchain is installed elsewhere.

The :term:`Renode Monitor` is a host-side console, not the resident
Hazard3 boot monitor. A :term:`.resc` file contains Monitor commands; a
:term:`.repl` file declares the simulated machine and its connections.

2. Execute three instructions without a compiler
------------------------------------------------

**WSL / Ubuntu Bash:** start a fresh console session:

.. code-block:: bash

   renode --console --disable-xwt

**Renode Monitor (not Bash):** enter the following commands. The reference
:term:`Mi-V` platform is a built-in example, not a Hazard3-Doom platform.

.. code-block:: text

   mach create "riscv-reference"
   machine LoadPlatformDescription @platforms/cpus/miv.repl
   sysbus WriteDoubleWord 0x80000000 0x02A00293
   sysbus WriteDoubleWord 0x80000004 0x00128313
   sysbus WriteDoubleWord 0x80000008 0x0000006F
   sysbus.cpu PC 0x80000000
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T0"
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T1"
   sysbus.cpu Step 3
   sysbus.cpu PC
   quit

The first word encodes ``addi x5,x0,42`` (T0 = 42, PC = ``0x80000004``).
The second encodes ``addi x6,x5,1`` (T1 = 43, PC = ``0x80000008``).
The third is ``jal x0,0``: execution stays at ``0x80000008`` even after
three more steps. Register values may be printed in hexadecimal (0x2a and
0x2b). This is the :term:`fetch/decode/execute cycle <Instruction cycle>` observed through the simulator.
The Monitor writes instructions through :term:`sysbus` directly to guest RAM; no compiler or ELF
loader is involved in this experiment.

3. Run the Hazard3-Doom CPU probe
---------------------------------

Start another Renode session with the same Bash launch command. In the
**Renode Monitor** load the project script and step the CPU:

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
   peripherals
   sysbus.cpu PC
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc4
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x0001ffd0
   quit

``cpu-probe.resc`` creates the machine, loads ``hazard3-minimal.repl``, loads
the ELF into memory and sets the PC. The :term:`platform description <Platform description>` configures
RV32IMC with Zicsr, Zifencei, Zba, Zbb and Zbs, machine mode only. Its
software-visible memory map is a subset of the 64 MiB board profile:

* SRAM: ``0x00000000`` through ``0x0001ffff`` (128 KiB).
* External RAM: ``0x20000000`` through ``0x23ffffff`` (64 MiB).
* Firmware entry: ``0x20400000`` inside external RAM.
* Optional GPIO: ``0x40008000`` through ``0x40008fff`` (next exercise).

See :doc:`../architecture/memory-map` and
:doc:`../architecture/hazard3/isa-and-configuration` for the physical system.
The model has mapped memory, not a simulated SDRAM/DDR3 controller.

The assembly writes a result and diagnostic words in SRAM:

.. list-table:: CPU probe result words
   :header-rows: 1
   :widths: 25 35 40

   * - Address
     - Meaning
     - Expected after completion
   * - ``0x0001ffc0``
     - Result
     - ``0x600d600d``
   * - ``0x0001ffc4``
     - misa (ISA CSR)
     - Record the model value
   * - ``0x0001ffc8``
     - mcause (trap cause)
     - ``0x00000000``
   * - ``0x0001ffcc``
     - Last stage
     - ``0x00000007``
   * - ``0x0001ffd0``
     - External RAM readback
     - ``0x12345678``

The seven stages are RAM load/store, multiplication/division (M), compressed
instruction (C), Zba address arithmetic, Zbb population count, Zbs bit set,
and Zifencei (instruction fence). Each comparison branches to failure on a
mismatch; the trap handler saves mcause. The result is zero before execution,
``0xbad00000`` on failure or trap, and ``0x600d600d`` only after all stages.
The final self-branch makes finite stepping safe. These are standalone scratch
addresses, not a new ABI or safe addresses in a running Doom system.

The local model reported ``misa=0x40001104``; a physical Hazard3 previously
reported ``0x40801106``. The automated mask ``0xc0001105`` requires RV32,
I, M, C and absence of A, not identical CPU identity. The selected B-subset
instructions are exercised directly. The two MISA values need not match.

4. Control the virtual GPIO and LEDs
------------------------------------

Start a fresh Renode session again. **Renode Monitor:**

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc
   peripherals
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x40008000
   sysbus WriteDoubleWord 0x40008000 0xffffffff
   sysbus ReadDoubleWord 0x40008000
   sysbus.gpio Reset
   sysbus ReadDoubleWord 0x40008000
   quit

The GPIO probe loads a second platform description, ``hazard3-gpio.repl``,
and the custom C# model ``peripherals/Hazard3DoomGpio.cs`` through
``gpio-platform.resc``. The CPU writes ``0x00``, ``0x55`` and ``0x123456a5``
to the memory-mapped :term:`GPIO_OUT` register and reads them back. At the final write the
model applies ``value & 0xff``, retaining only bits 7:0. The result must be
``0x600d600d``, mcause zero, stage 3, GPIO ``0xa5``.

.. code-block:: text

   Bit / LED:  D7 D6 D5 D4 D3 D2 D1 D0
   0xA5:        1  0  1  0  0  1  0  1

The eight logical LED objects are driven by the corresponding bit, active
high. They are not a graphical board rendering. The last Monitor commands
write all ones directly to the peripheral (readback ``0xff``), then reset it
(readback ``0x00``). Direct Monitor writes bypass guest instructions; the
CPU-driven test and individual LED assertions are therefore separate checks.
Only aligned 32-bit accesses to offset zero are modeled; other word offsets
warn and read zero or ignore writes. Byte and halfword access are out of scope.
See :doc:`../reference/apb-peripherals` for hardware register definitions.

.. important::

   This is a static LED pattern, not timed blinky or wolfBoot authentication.
   The value ``0xa5`` alone is not evidence of secure boot rejection.

5. Check reproducibility and run regression tests
-------------------------------------------------

**WSL / Ubuntu Bash** (after exiting Renode):

.. code-block:: bash

   bash tools/test-reproducibility.sh

The test performs two independent builds and compares the ELF and extracted
raw binaries byte-for-byte, printing SHA-256 values. Before the fix, GCC's
random temporary object filenames appeared in the ELF symbol table, although
the raw bytes matched. Explicit object filenames retain debug information
and eliminate that source of variation. Reproducibility is within the same
checkout, toolchain and options; different paths or compiler versions may
change the ELF. Historical hashes are not hard-coded test expectations.

**WSL / Ubuntu Bash:** run the full suite (do not run builds concurrently):

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   source ~/.venvs/renode-1.17.1/bin/activate
   bash tools/test-renode.sh
   echo "Regression exit status: $?"

The entry point runs environment checks, host SHA-256 known-answer and
Ed25519 positive/negative checks, Python validator unit tests, reproducibility,
a fresh build, four Robot cases and report validation. The host crypto tests
use disposable keys; they are not guest cryptography or device authorization.
Expected signature verification failures for modified data are successful
negative tests. A required failure produces a nonzero final exit status;
independent checks continue when possible. A failed build blocks simulation.

The suite is defined in ``renode/tests/smoke.robot`` (a :term:`.robot` file).
The host checks can also be run independently with ``tools/test-environment.sh``
and ``tools/test-crypto.sh`` from ``renode/``.

The four Robot cases are the reference instructions, CPU probe, GPIO masking
and reset, and firmware-driven eight LED states. Robot compares actual values
against assertions, not host timing delays. The wrapper checks all four
expected XML records and nonempty HTML reports. A successful run ends with:

.. code-block:: text

   PASS: 4 Robot test cases verified in XML
   PASS: Renode regression suite
   Regression exit status: 0

6. Read the reports and CI results
----------------------------------

The runner creates ``report.html`` (summary), ``log.html`` (detailed keyword
and assertion log) and ``robot_output.xml`` (machine-readable results) in
``renode/``. In WSL, open the reports in the Windows browser:

.. code-block:: bash

   explorer.exe "$(wslpath -w report.html)"
   explorer.exe "$(wslpath -w log.html)"

On native Ubuntu use the browser's Open File command. Copy reports elsewhere
if you want to keep them; a new run replaces them. Confirm Git ignores the
outputs (**WSL / Ubuntu Bash**):

.. code-block:: bash

   git check-ignore -v robot_output.xml log.html report.html
   git status --short -- .

The workflow ``.github/workflows/renode.yml`` runs on changes to ``renode/``
or the workflow, on :term:`pull requests <Pull request (PR)>` and by manual dispatch. Its separate source
checks cover syntax, advisory ShellCheck, Git executable modes, ignore rules
and Python tests. The simulation job uses Ubuntu 24.04 x64, pinned Renode
1.17.1 with SHA-256 verification, distribution RISC-V GCC/binutils and
Python 3.10, then runs the same local wrapper. CI does not require submodules
or FPGA tools. In the repository Actions tab, open **Renode regression tests**,
inspect both jobs and download the artifact for the run. The artifact contains
reports, regression.log and probe ELF files when available, even on failure;
retention is 14 days. A local pass does not prove hosted CI passed.

The December 4, 2026 local WSL checkpoint passed all ten Python unit tests,
four Robot tests, both ELF and both binary comparisons, cryptographic checks
and report checks, with final exit status 0. See ``renode/VALIDATION.md`` for
validation records. On the same date both hosted Renode jobs passed (`CI 47424362161 <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47424362161>`_),
including ShellCheck, all ten Python tests and four Robot tests. The raw CPU
and GPIO binaries matched the local GCC 12.2 builds byte-for-byte; complete
ELFs reproduced within each environment, not across toolchains. This is a
historical checkpoint, not a fixed hash requirement or a guarantee for future
builds. Fresh Ubuntu 22.04 runtime-only installation and native Windows
execution were not exercised in the local walkthrough retest.

Optional native Windows Monitor
-------------------------------

The project baseline for regression is Linux/WSL. For manual experiments,
Renode also provides a native Windows installer and portable ZIP at
`Renode releases <https://github.com/renode/renode/releases>`_. Extract the
portable release, for example to ``C:\tools\renode-1.17.1``. The portable
release bundles the runtime. Build the ELF files in WSL first. Adjust the
executable path to the actual extracted layout.

**Windows PowerShell:**

.. code-block:: powershell

   Get-ChildItem C:\tools\renode-1.17.1 -Recurse -Filter Renode.exe
   & 'C:\tools\renode-1.17.1\Renode.exe' --version
   & 'C:\tools\renode-1.17.1\Renode.exe'

**Renode Monitor:** use Windows-style absolute paths with forward slashes:

.. code-block:: text

   include @C:/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc

Use the same remaining Monitor commands for the CPU and GPIO exercises,
substituting ``C:/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc`` for
the GPIO script. The native Windows path is an alternative, not part of the
validated automated baseline. Do not mix Windows and WSL executables or
install Linux Python dependencies in Windows.

Troubleshooting and completion
------------------------------

* ``No module named 'robot'``: activate the virtual environment and install
  the requirements for the installed Renode release.
* Compiler not found: set ``RISCV_CC`` to the GCC executable. If needed,
  set ``RISCV_OBJCOPY`` for the reproducibility test.
* File not found: build probes first, use your actual absolute script path,
  and start each exercise in a fresh Renode session.
* Result zero: check PC and step count. Result ``0xbad00000``: inspect the
  stage and mcause before increasing the step count. Do not treat a failed
  comparison as a timing problem.
* A failure in CI: inspect the regression log and individual job outcomes;
  do not disable checks to obtain a green result.

Completion means the three manual exercises have the expected observations,
the full regression exits 0, and the four Robot records are present. UART,
interrupts, timer, SD, video, precise traps, custom CSRs, cache and pipeline,
reset/boot ROM, memory-controller timing and electrical behavior are not
validated here. The 32 MiB profile is not modeled by this exercise. Continue
with the physical :doc:`wolfboot-blinky` exercise or
:doc:`../user-guide/jtag-debugging` to compare real hardware behavior.

Further reading
---------------

* ``renode/README.md`` and ``renode/VALIDATION.md`` in the checkout.
* `Renode platform descriptions <https://renode.readthedocs.io/en/latest/basic/describing_platforms.html>`_.
* `Renode peripheral models <https://renode.readthedocs.io/en/latest/advanced/writing-peripherals.html>`_.
* `Renode testing API <https://renode.readthedocs.io/en/latest/basic/renode-testing-api.html>`_.
* :doc:`../glossary`.
