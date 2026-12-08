Build-from-source Quick Start
=============================

.. note::

   Want to run Hazard3-Doom before installing the FPGA and RISC-V development
   toolchains? Start with :doc:`no-install` and the published prebuilt images.

.. important:: Windows users: open WSL/Ubuntu first

   This build-from-source page assumes a Linux/Bash shell. On Windows, install
   and use **WSL with Ubuntu** for cloning, installing the build toolchain, and
   running the repository ``.sh`` scripts. Do not substitute PowerShell or
   ``cmd.exe`` for these build commands. Native Windows is used only by the
   explicitly labeled browser, USB-driver, COM-port, or Windows ``.exe`` steps.


Target
------

The primary documented target is the **ULX3S 85F** running Hazard3 at 50 MHz
with HDMI output. ULX4M-LD 85F is also hardware-qualified with Hazard3/AHB at
40 MHz and a 60 MHz LiteDRAM DDR3 user clock. The compact ULX3S 12F and
ULX4M-LS profiles are documented where their clock, video, or memory layout
differs.

System Requirements
-------------------

Minimum development system:

* RAM: 8 GiB configured (VM guests may report slightly less usable memory)
* CPUs: 2
* Disk: 40 GiB filesystem capacity
* Swap: 4 GiB recommended

Recommended for source builds:

* RAM: 12-16 GiB
* CPUs: 4
* Disk: 60 GiB or more
* Swap: 4-8 GiB

Building FPGA tools from source can use substantial memory, especially with
parallel builds. The recommended OSS CAD Suite packages avoid that tool-build
step. Systems below the minimum RAM requirement may still terminate project
build processes due to memory pressure.

The ``check-system-requirements.sh`` script reports the detected resources:

.. code-block:: bash

   ./scripts/check-system-requirements.sh


Install Software Requirements
-----------------------------

For the FPGA toolchain, the recommended cross-platform starting point is the
prebuilt `OSS CAD Suite <https://github.com/YosysHQ/oss-cad-suite-build>`_.
Install the package for your platform and activate its environment so Yosys,
nextpnr, Project Trellis/ecppack, and related tools are available on ``PATH``.
Install a compatible RISC-V bare-metal GCC toolchain separately and make it
available on ``PATH``; see :doc:`prerequisites` for supported toolchain names
and overrides.

For Ubuntu/WSL, the project also provides a convenience installer. The
``full-install.sh`` script is Ubuntu/WSL-specific; on macOS or another Linux
distribution, install the prerequisites for that platform and place the tools on
``PATH`` instead of running this installer. By default, it installs and activates
the project's expected prebuilt OSS CAD Suite automatically, along with the
other software needed for the known-good development environment. Advanced
source-build options are also available when you need selected FPGA tools built
from specific upstream GitHub commits:

.. code-block:: bash

   mkdir -p workspace
   cd workspace

   wget \
       https://raw.githubusercontent.com/ulx3s/Hazard3-Doom/main/scripts/full-install.sh \
       https://raw.githubusercontent.com/ulx3s/Hazard3-Doom/main/scripts/check-system-requirements.sh

   chmod +x ./full-install.sh
   chmod +x ./check-system-requirements.sh

   ./full-install.sh

For an existing Ubuntu/WSL checkout, run the installer from the repository
root. To install required and supported optional tools together, or only the
optional tools, use the following commands as alternatives:

.. code-block:: bash

   ./scripts/full-install.sh --with-optional
   ./scripts/install-optional-tools.sh --all

Use ``./scripts/install-optional-tools.sh --all --dry-run`` to inspect the
planned installation without changes. Optional groups are development,
simulation, native hardware tools and documentation (project virtual
environment). USB permissions, Renode and Ghidra have separate setup
procedures. Run ``./scripts/requirements-check.sh`` to verify the installation.

.. admonition:: Reproducible FPGA tool versions

   The convenience installer uses the project's expected prebuilt OSS CAD Suite
   by default. Its source-build options can instead build selected FPGA tools
   from specific upstream GitHub commits when an exact tool revision is needed.
   If you use an independently installed OSS CAD Suite version, verify the
   resulting build and timing. See
   :doc:`/user-guide/build` and the
   `build-ecp5-bitstream-common.sh <https://github.com/ulx3s/Hazard3-Doom/blob/main/scripts/build-ecp5-bitstream-common.sh>`_
   script for details.

1. Clone the repository
-----------------------

If using the ``./full-install.sh`` (above), this step was completed automatically.

Use a recursive clone so the Hazard3 and DoomGeneric submodules are present:

.. code-block:: bash

   git clone --recursive https://github.com/ulx3s/Hazard3-Doom.git
   cd Hazard3-Doom
   git submodule sync --recursive
   git submodule update --init --recursive

For an existing checkout:

.. code-block:: bash

   ./scripts/setup-submodules.sh

2. Build the complete ULX3S target
----------------------------------

.. code-block:: bash

   ./scripts/build-ulx3s-12f-doom.sh
   ./scripts/build-ulx3s-85f-doom.sh
   ./scripts/build-ulx4m-ld-doom.sh

Important outputs include (for example this 85f):

.. code-block:: text

   build/fpga_ulx3s_85f.bit
   build/ulx3s-85f/monitor/hazard3-boot-monitor.elf
   build/ulx3s-85f/doom-image/hazard3-doom.h3img
   build/ulx3s-85f/hazard3-boot-monitor.hex

3. Program the FPGA for a test run
----------------------------------

From WSL/Bash on Windows, the bundled Windows ``fujprog`` can be invoked
directly through WSL interoperability:

.. code-block:: bash

   ./bin/fujprog-v48-win64.exe ./build/fpga_ulx3s_85f.bit

On native Linux with ``fujprog`` installed:

.. code-block:: bash

   fujprog ./build/fpga_ulx3s_85f.bit

From the web application:

For ULX3S, the Hazard3-Doom web application can load ``fpga_ulx3s_85f.bit``
directly into FPGA SRAM through the board's ``US1`` FT231X JTAG interface.
Expand **FPGA web flasher**, select the ``.bit`` file, connect the ULX3S USB
device, probe JTAG, and choose **Program FPGA SRAM**.

On Windows, this WebUSB path requires the ULX3S FT231X interface to use the
WinUSB driver. See :doc:`../user-guide/web-flasher` for the complete setup,
driver, target-verification, and troubleshooting procedure.

A volatile FPGA load does **not** survive removal of power. Other ULX3S
programming tools can still be used when preferred. For a permanent standalone
installation, see :doc:`programming` and :doc:`../user-guide/sd-card`.

Optional: load the current monitor ELF through OpenOCD
------------------------------------------------------

A software-only monitor update can be loaded without rerouting or reprogramming
the FPGA. This path uses the Hazard3 debug module and requires three cooperating
pieces: OpenOCD, the loopback ``web-server.py`` helper, and the browser Device
Tool. The browser page may be the public GitHub Pages copy; only the helper,
GDB, and OpenOCD must run locally.

First disconnect the browser **FPGA web flasher** from ``US1`` so OpenOCD can
own the FT231X JTAG interface. In one terminal, from the repository root, start
OpenOCD:

.. code-block:: bash

   ./scripts/start-openocd.sh

A healthy ULX3S 85F session includes lines similar to:

.. code-block:: text

   JTAG tap: lfe5u85.hazard3 tap/device found: 0x41113043
   Examined RISC-V core; found 1 harts
   Listening on port 3333 for gdb connections

Leave OpenOCD running. In a second terminal start the loopback helper web server:

.. code-block:: bash

   python3 web/web-server.py

For an optional prompted access key use ``--access-key``. The helper binds only
to ``127.0.0.1`` and reports whether a listener is present on OpenOCD's normal
GDB port ``3333``.

Now either continue with the public Device Tool at
``https://ulx3s.github.io/Hazard3-Doom/`` or open the local copy at
``http://127.0.0.1:8000/``. The **Console firmware uploader** should report both
**Local loader Ready** and **OpenOCD Ready**. Use **refresh** if an immediate
recheck is desired.

Select ``build/ulx3s-85f/monitor/hazard3-boot-monitor.elf`` and load it. GDB connects
to the already-running OpenOCD server, verifies the ELF sections, resumes
Hazard3, and disconnects. The helper's OpenOCD status check is passive and does
not consume a GDB connection slot.

The external J1 USB-UART adapter is a separate path from the ``US1`` JTAG
interface, so Web Serial may remain connected while OpenOCD is running. See
:doc:`../user-guide/web-tool` and :doc:`../user-guide/jtag-debugging` for the
full workflow and troubleshooting details.

4. Load Doom over UART
----------------------

The browser device tool can perform both Doom transfers without leaving the web
console. Expand **Serial connection**, connect the board UART, and confirm the
resident monitor ``>`` prompt is active. Then expand **Device uploading**:

#. Open **Doom H3IMG uploader**, select
   ``build/ulx3s-85f/doom-image/hazard3-doom.h3img``, and choose **Upload H3IMG**.
#. Open **Doom IWAD uploader**, select a legally obtained ``.wad`` file, choose
   the memory profile matching the resident monitor, and choose **Upload IWAD**.
#. Select **Launch with ``j`` after upload** on the IWAD uploader if Doom should
   start immediately after the monitor accepts the IWAD.

For the complete browser workflow and memory-profile table, see
:doc:`../user-guide/web-tool`.

The command-line uploaders remain available when preferred. Close any terminal
or browser connection that owns the UART port first. The normal development
shell is WSL/Linux Bash:

**WSL/Linux Bash**

.. code-block:: bash

   python3 doom/upload-doom-image.py \
       build/ulx3s-85f/doom-image/hazard3-doom.h3img \
       --port /dev/ttyS7

   python3 doom/upload-wad.py \
       /path/to/DOOM.WAD \
       --port /dev/ttyS7 \
       --launch

On WSL, use the serial device exposed for the Windows COM port when available
(for example, a configured COM7 may appear as ``/dev/ttyS7``). The browser
Device Tool is also a convenient way to keep UART access on the Windows side.

Native Windows command shells are **optional UART-upload alternatives only**;
they are not the source-build environment. If you intentionally use them, use
the syntax for the shell that is actually open: PowerShell uses its backtick
line-continuation character, while ``cmd.exe`` uses the caret (``^``).

**Optional: Windows PowerShell**

.. code-block:: powershell

   python.exe .\doom\upload-doom-image.py `
       .\build\ulx3s-85f\doom-image\hazard3-doom.h3img `
       --port COM7

   python.exe .\doom\upload-wad.py `
       C:\path\to\DOOM.WAD `
       --port COM7 `
       --launch

**Optional: Windows Command Prompt (cmd.exe)**

.. code-block:: bat

   python.exe .\doom\upload-doom-image.py ^
       .\build\ulx3s-85f\doom-image\hazard3-doom.h3img ^
       --port COM7

   python.exe .\doom\upload-wad.py ^
       C:\path\to\DOOM.WAD ^
       --port COM7 ^
       --launch

The command-line IWAD uploader now defaults to ``--memory-profile auto``. It
queries the running monitor with the ``v`` command and selects the monitor's
``32m`` or ``64m`` WAD region before sending the header. This prevents a 12F
32 MiB monitor from accidentally receiving a 64 MiB WAD address. An explicit
``--memory-profile 32m`` or ``--memory-profile 64m`` remains available for an
older monitor that does not report ``memory_profile``. The H3IMG image must still
match the board build.

The UART port names are only examples. In WSL/Linux, use the device visible in
that environment, such as ``/dev/ttyS7``, ``/dev/ttyUSB0``, or
``/dev/ttyACM0``. Native Windows uploader examples use the assigned COM port.

5. Verify startup
-----------------

A healthy UART launch includes markers similar to:

.. code-block:: text

   H3L READY
   H3L DATA
   H3L OK
   H3W READY
   H3W DATA
   H3W OK
   Doom SDRAM image startup
   monitor ABI: PASS
   Doom interactive HDMI loop: READY

ULX4M-LD fast path
------------------

For ULX4M-LD, use a timing-qualified 40 MHz Hazard3 / 60 MHz LiteDRAM
bitstream. To enter ordinary DFU, remove power, hold PCB ``BTN3`` while
connecting the ULX4M Micro-B USB cable, wait for VID:PID ``1d50:614b`` to
enumerate, then release ``BTN3``. ``BTN3`` does **not** need to remain held
during programming.

When running the bundled Windows tools directly from WSL, make them executable
if Bash reports ``Permission denied``:

.. code-block:: bash

   chmod +x ./bin/openFPGALoader.exe ./bin/dfu-util.exe

Program the persistent user bitstream, then explicitly leave DFU:

.. code-block:: bash

   ./bin/openFPGALoader.exe --dfu \
       --vid 0x1d50 --pid 0x614b --altsetting 0 \
       ./build/fpga_ulx4m_ld.bit

   ./bin/dfu-util.exe -a 0 -e

Use Tigard Interface 0 with the FTDI VCP driver for the 115200 UART and
Interface 1 with libusbK for OpenOCD JTAG. The complete ULX4M-LD build writes
the Doom upload image to
``build/ulx4m-ld/doom-image/hazard3-doom.h3img``. For example, from WSL/Bash
when the Tigard VCP is exposed as ``/dev/ttyS8``:

.. code-block:: bash

   ./doom/upload-doom-image.py \
       ./build/ulx4m-ld/doom-image/hazard3-doom.h3img \
       --port /dev/ttyS8

The serial device name is only an example; use the COM/TTY device assigned on
your system. Once the monitor is running, check ``s`` for
``external_memory_ready=YES`` and run ``q``. The current qualified route also
passes ``k``, ``d``, and ``x``.

For a software-only monitor update matching the 40 MHz FPGA:

.. code-block:: bash

   HAZARD3_BUILD_DIR="$PWD/build/ulx4m-ld-monitor-test/monitor" \
   HAZARD3_MEMORY_PROFILE=64m \
   HAZARD3_SYS_CLK_HZ=40000000 \
       ./scripts/build.sh

Then start the ULX4M Tigard OpenOCD configuration and load that explicitly
separated test ELF:

.. code-block:: bash

   ./scripts/load-firmware.sh \
       ./build/ulx4m-ld-monitor-test/monitor/hazard3-boot-monitor.elf

For a normal complete ULX4M-LD build, use the board-specific
``scripts/gdb/load-ulx4m-ld-85f-monitor.gdb`` helper instead. See
:doc:`../user-guide/jtag-debugging` for complete driver, wiring, IDCODE, and DTM
troubleshooting details.

Next steps
----------

* Use :doc:`../user-guide/monitor` to inspect and control the resident monitor.
* Use :doc:`../user-guide/sd-card` to boot without a PC.
* Use :doc:`../user-guide/jtag-debugging` for source-level debugging.
* Use :doc:`../user-guide/sao` for SAO/I2C support.
* Use :doc:`../user-guide/i2cdriver` for the HDMI I2C scanner/analyzer interface.

Implementation references
-------------------------
* `openFPGALoader <https://trabucayre.github.io/openFPGALoader/guide/install.html>`_
