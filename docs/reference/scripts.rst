Script Reference
================

The ``scripts/`` directory contains the host-side build, setup, programming,
debugging, validation, benchmarking, source-audit, and cleanup helpers used by
Hazard3-Doom. This page describes the checked-in scripts by purpose and explains
which tools are authoritative for common maintenance tasks.

Most Bash scripts resolve the repository root from their own location. Unless a
script says otherwise, examples below assume the current directory is the
Hazard3-Doom repository root.

For the shorter directory-oriented summary, see ``scripts/README.md`` in the
repository. The separate ``bootloader/scripts/`` helpers include read-only
ULX5M-GS flash backup and JTAG SRAM programming tools:

``bootloader/scripts/dump-ulx5m-flash.sh``
   Read the 4 MiB AT25QL321 in 64 KiB JTAG chunks, retain chunks for resume,
   assemble the image, and write its SHA-256. A direct 4 MiB dump failed with a
   zero-byte output on the tested Windows loader; two chunked full backups
   were subsequently verified as identical.

``bootloader/scripts/read-ulx5m-flash.sh``
   Read a specified region of up to 64 KiB without overwriting an existing
   output file. Bounds and returned byte counts are checked.

``bootloader/scripts/load-ulx5m-sram.sh``
   Load a GateMate diagnostic bitstream into volatile SRAM through Tigard JTAG;
   configuration flash is not modified.

All three require the native Windows ``bin/openFPGALoader.exe`` from WSL and
use 100 kHz JTAG on the tested ULX5M-GS V005. After a JTAG failure, power
both devices off, then connect **Tigard first and ULX5M second**. See
:doc:`../user-guide/bootloader` for examples and validation details.

Complete board builds
---------------------

The complete board wrappers keep the monitor, FPGA design, Doom image, and SDRAM
memory map aligned.

``scripts/build-ulx3s-85f-doom.sh``
   Complete ULX3S 85F build. It builds the 25 MHz/64 MiB monitor by default, prepares the
   FPGA resident boot image, builds or reuses the 85F bitstream, builds the Doom
   image, and stages files used by the SD-card workflow. The 85F wrapper defaults
   to ``HAZARD3_HDMI_EXTENDED_MODES=0`` (320x200 framebuffer); set it to
   ``1`` only to evaluate optional extended framebuffer modes.

``scripts/build-ulx3s-12f-doom.sh``
   Complete ULX3S 12F compact build. The default is the 32 MiB memory profile at
   a 40 MHz Hazard3 system clock. The 64 MiB map is optional through
   ``HAZARD3_MEMORY_PROFILE=64m``. The compact target intentionally accepts only
   ``HAZARD3_DOOM_HDMI_RESOLUTION=320x200``. It builds a small UART bootstrap
   for the 1 KiB resident EBR window and the full monitor for external SDRAM.

``scripts/build-ulx4m-ld-doom.sh``
   Complete ULX4M-LD 85F build. It uses the 64 MiB software map at 40 MHz and
   checks the selected generated LiteDRAM sources before building the monitor,
   embedded boot image, FPGA bitstream, and Doom image. The release build uses
   the ULX4M-LD defaults from ``scripts/ecp5-board-defaults.sh`` and must close
   every required clock. The historical frozen 40 MHz Hazard3 / 60 MHz LiteDRAM
   seed-2
   checkpoint is hardware-qualified. A fresh complete build creates a new netlist
   and must be rerouted and hardware-qualified; do not assume the historical
   seed remains valid. ``ALLOW_TIMING_FAILURE=1`` is for explicit ULX4M-LD
   sweep experiments only.

Examples:

.. code-block:: bash

   ./scripts/build-ulx3s-12f-doom.sh
   ./scripts/build-ulx3s-85f-doom.sh
   ./scripts/build-ulx4m-ld-doom.sh

To test another Hazard3 checkout without changing the Hazard3-Doom gitlink:

.. code-block:: bash

   HAZARD3_ROOT=/mnt/c/workspace/Hazard3 \
       ./scripts/build-ulx3s-85f-doom.sh

Monitor and bitstream build helpers
-----------------------------------

``scripts/build.sh``
   Build the resident monitor firmware. The default is the 64 MiB memory map at
   50 MHz. Important overrides include ``HAZARD3_MEMORY_PROFILE``,
   ``HAZARD3_SYS_CLK_HZ``, ``HAZARD3_BUILD_DIR``, ``TOOLCHAIN_PREFIX``, and
   ``HAZARD3_MONITOR_LINKER_SCRIPT``. Outputs include
   ``hazard3-boot-monitor.elf``, ``.map``, and ``.bin`` in the selected build
   directory.

``scripts/build-ulx3s-85f-bitstream.sh``
   Board-specific ULX3S 85F entry point for the shared ECP5 flow.

``scripts/build-ulx3s-12f-bitstream.sh``
   Board-specific ULX3S 12F entry point for the shared ECP5 flow. Defaults to
   ``HAZARD3_MEMORY_PROFILE=32m``.

``scripts/build-ulx4m-ld-bitstream.sh``
   Board-specific ULX4M-LD 85F entry point for the shared ECP5 flow.

``scripts/build-ecp5-bitstream-common.sh``
   Internal shared synthesis/place-and-route implementation used by the three
   board-specific bitstream wrappers. It is not normally invoked directly.
   ``ALLOW_TIMING_FAILURE=1`` permits a bitstream to be generated while keeping
   timing misses visible as warnings. It is useful for exploratory routing but
   is not a substitute for the current timing-passing ULX4M-LD sweep settings or
   hardware qualification.

   Generated JSON, synthesis logs, profile stamps, routed outputs, and packaged
   bitstreams are kept under the main repository's ignored ``build/``
   directory. The Hazard3 submodule remains the source of Makefiles, RTL, and
   constraints; build output is not retained beneath the submodule.

``scripts/make-boot-hex.py``
   Convert a firmware binary into the hexadecimal initialization file consumed by
   FPGA boot memory. It is used for both the full resident monitor preload and
   the compact ULX3S 12F bootstrap.

``scripts/build-xpack.cmd``
   Native Windows monitor build using ``bin/riscv-gcc``. Its arguments are
   ``[build|clean|rebuild] [64m|32m] [50000000|40000000|25000000]``. With no
   arguments it builds the 64 MiB/50 MHz monitor.

Doom and Supercon build helpers
-------------------------------

``doom/build-doom-image.sh``
   Build and package the linked Doom application. The monitor and Doom image must
   use the same memory profile.

``scripts/build-doom-noncombat.sh``
   Build the dedicated Supercon noncombat image under
   ``build/doom-image-noncombat/``. The script applies the transform only to a
   prepared DoomGeneric copy and verifies marker symbols in the resulting object
   files.

``scripts/apply-doom-noncombat.py``
   Internal source transform used by the dedicated noncombat build. It does not
   modify the checked-out DoomGeneric submodule.

``scripts/build-supercon10-wad.py``
   Validate and merge the project Supercon PWAD with a local ``DOOM1.WAD``. By
   default the resulting combined image is ``wads/SUPERCON10.WAD``.

``scripts/cleanup-supercon-dev.py.bak``
   Retained backup of an older Supercon development cleanup helper. It is not
   part of the normal supported workflow.

Configurable ECP5 routing and video reports
-------------------------------------------

``scripts/ecp5-board-defaults.sh`` defines the nextpnr device arrays for
ULX3S 85F (``--85k --speed 6``), ULX3S 12F (``--12k --speed 6``), and
ULX4M-LD (``--um-85k --speed 8``), all in package ``CABGA381``.
``ECP5_PNR_SPEED_GRADE`` and ``ECP5_PNR_PACKAGE`` override these settings
for local builds and seed sweeps. The generated ``PNR_DEVICE_ARGS`` array is
consumed by the sourcing build or sweep script; it is not an exported process
environment variable.

``SWEEP_SYS_TARGET_MHZ``, ``SWEEP_VIDEO_TARGET_MHZ``,
``SWEEP_TMDS_TARGET_MHZ``, ``SWEEP_LITEDRAM_TARGET_MHZ``, and
``SWEEP_INIT_TARGET_MHZ`` affect only **reported** MHz targets.
``SWEEP_HDMI_OUTPUT_RESOLUTION`` validates the existing 640x480 or 1024x600
board output; it cannot generate a different raster. See
:doc:`timing-sweeps` for exact defaults, dropdown choices, and examples.

Placement and routed seed sweeps
--------------------------------

Placement-only sweeps rank candidates quickly. They are not final timing proof.
Use the routed sweep before selecting a production seed.

For the detailed sweep architecture, GitHub Actions parameters, frozen-netlist
model, live timing monitor, watchdogs, artifact layout, and A/B experiment
strategy, see :doc:`timing-sweeps`.

``scripts/sweep-peek.sh``
   ULX3S 85F placement-only nextpnr sweep. It stops before routing. With no seed
   argument it scans the configured range; an explicit seed limits the run.
   ``SWEEP_JOBS`` controls concurrent placements and
   ``HAZARD3_HDMI_EXTENDED_MODES`` selects the 85F video profile.

``scripts/sweep.sh``
   ULX3S 85F full place-and-route sweep. Accepts explicit seeds, comma-separated
   seeds, or ``--all``. ``SWEEP_JOBS`` controls concurrent routing jobs. Routed
   logs and bitstreams are retained in clock/profile-specific directories under
   ``build/``.

``scripts/sweep-peek-ulx3s-12f.sh``
   ULX3S 12F placement-only sweep. Accepts explicit seeds or ``--all``. Defaults
   to four concurrent jobs and the 32 MiB profile. Results are written under
   ``build/ulx3s-12f-placement-sweep/<profile>/``.

``scripts/sweep-ulx3s-12f.sh``
   ULX3S 12F full routed sweep. Accepts explicit seeds or ``--all``. Defaults to
   four concurrent routes and the 32 MiB profile. Routed logs, configuration,
   SVF, bitstreams, metadata, and CSV results are retained under
   ``build/ulx3s-12f-seed-sweep/<profile>/``.

``scripts/sweep-peek-ulx3s-12f-best-peek.sh``
   Convenience follow-up helper that launches a routed sweep for the strongest
   12F placement candidates.

``scripts/sweep-ulx4m-ld.sh``
   ULX4M-LD routed seed sweep. Accepts a single seed or a seed range and defaults
   to two concurrent jobs. Results are retained under
   ``build/ulx4m-ld-seed-sweep/<clock>-<cpu><tuning>/``.

``scripts/sweep-ecp5.sh``
   Shared target dispatcher used by local runs and GitHub Actions. It lists
   supported targets, prepares/fetches target paths, and invokes the
   target-specific routed sweep.

``scripts/ecp5-board-defaults.sh``
   Board-specific default seeds and HeAP timing weights shared by production
   builds and seed sweeps. Explicit environment overrides remain available.

``scripts/sweep-ecp5-common.sh``
   Shared nextpnr implementation. It validates placer/router controls, builds
   nextpnr arguments, applies per-route watchdogs, parses max-frequency results,
   and writes per-seed CSV/metadata used by the higher-level sweep tools.

``scripts/watch-ecp5-sweep-results.sh``
   GitHub live result collector. It watches completed seed-group artifacts,
   prints newly completed seed metrics, reports PASS/FAIL/TIMEOUT/OTHER counts,
   route-duration statistics, and the best observed max frequency per clock.

``scripts/summarize-ecp5-sweep.py``
   Final CI aggregation tool. It combines all seed-group results with the frozen
   sweep metadata/configuration, generates CSV and Markdown summaries, and
   checks sweep completeness.

``scripts/generate-ecp5-seed-matrix.py``
   Generate the grouped seed matrix used by GitHub Actions. Keeping this logic
   in a standalone script makes the same validation available locally and
   avoids embedding Python in workflow YAML.

Examples:

.. code-block:: bash

   SWEEP_JOBS=8 ./scripts/sweep-peek.sh
   SWEEP_JOBS=8 ./scripts/sweep.sh --all
   SWEEP_JOBS=30 ./scripts/sweep-peek-ulx3s-12f.sh --all
   SWEEP_JOBS=30 ./scripts/sweep-ulx3s-12f.sh --all
   ./scripts/sweep-ulx4m-ld.sh 1-32

A previously good seed is not guaranteed to remain good after a material RTL,
clock, cache, EBR, or framebuffer change.

Submodule initialization and local-state checks
-----------------------------------------------

``scripts/setup-submodules.sh``
   Initialize the build-required submodule set. The normal mode initializes
   top-level DoomGeneric and Hazard3, then Hazard3's nested ``scripts`` and
   ``example_soc/libfpga`` submodules. Set ``HAZARD3_INIT_ALL_SUBMODULES=1`` to
   initialize every recursive submodule instead.

``scripts/doomgeneric-version.sh``
   Define the DoomGeneric repository/commit expected by the Doom build helpers.

``scripts/setup-doomgeneric.sh``
   Validate the DoomGeneric checkout and required source files. Intentional dirty
   development builds require ``HAZARD3_DOOM_ALLOW_DIRTY_DOOMGENERIC=1``.

``scripts/hazard3-submodule.sh``
   Inspect or restore the Hazard3 submodule. ``status`` reports Hazard3 and
   DoomGeneric. ``diff`` and ``restore`` operate on Hazard3; restore returns it to
   the gitlink recorded by Hazard3-Doom HEAD and updates its nested submodules.

``scripts/update-hazard3-submodule.sh``
   Explicitly update, report, or restore the Hazard3 gitlink. It intentionally
   does not edit ``.gitmodules``. Commands are ``update``, ``status``, and
   ``restore``.

``scripts/check_submodules.bat``
   Windows local-state safety check. For each checked submodule it compares the
   checkout, parent index, parent HEAD gitlink, dirty state, and configured remote
   branch. The remote is selected by matching the URL from the appropriate
   ``.gitmodules`` instead of assuming that the correct remote is named
   ``origin``. In addition to the Hazard3-Doom top-level submodules, it checks the
   nested ``third_party/Hazard3/example_soc/libfpga`` gitlink against Hazard3's
   own index and HEAD.

The local submodule checker is deliberately conservative. A staged pointer,
unrecorded update, behind branch, divergent branch, or mismatched checkout is a
problem that should be understood before committing.

Fork and branch audit
---------------------

``scripts/hazard3-doom-source-status.sh``
   Comprehensive network-wide source-history report. The script does not depend
   on the remotes configured in the working tree. It creates temporary bare Git
   repositories, fetches every branch from each configured fork, discovers each
   repository's actual default branch from remote HEAD, and compares histories.

   Current source families are:

   * Hazard3-Doom: the current user's fork and ``ulx3s/Hazard3-Doom``.
   * DoomGeneric: the current user's fork, ``ulx3s/doomgeneric``, and
     ``ozkl/doomgeneric``.
   * Hazard3: the current user's fork, ``ulx3s/Hazard3``, and
     ``Wren6991/Hazard3``.
   * Hazard3-libfpga/libfpga: the current user's ``Hazard3-libfpga`` fork,
     ``ulx3s/Hazard3-libfpga``, and canonical ``Wren6991/libfpga``.

   For every branch, the report shows ahead/behind counts relative to that
   repository's own default branch and the canonical upstream default, along with
   commit date, SHA, and subject. It also performs default-to-default and
   same-named-branch comparisons across forks. ``UNRELATED`` means Git found no
   common merge base.

   Output is displayed live and simultaneously written to
   ``build/source_status.log``. The optional first argument selects the GitHub
   username; it defaults to ``gojimmypi``.

.. code-block:: bash

   ./scripts/hazard3-doom-source-status.sh
   ./scripts/hazard3-doom-source-status.sh gojimmypi

The distinction is important: ``check_submodules.bat`` validates the safety of
the local recorded submodule state, while ``hazard3-doom-source-status.sh``
compares the larger family of branches and forks on GitHub.

Programming and OpenOCD
-----------------------

``scripts/start-openocd.sh``
   Start OpenOCD from native Linux or WSL using the repository ULX3S
   configuration. Native Linux uses ``openocd`` from ``PATH``. WSL may use the
   bundled Windows ``openocd.exe`` for a Windows-mounted checkout when interop is
   available; otherwise it uses native Linux OpenOCD. When a Windows executable
   is selected, the script converts the configuration path to Windows syntax.
   The current ULX3S configuration supports the Ubuntu OpenOCD 0.12.0 release
   and the newer builds currently used by the project.

``scripts/start-openocd.bat``
   Native Windows OpenOCD launcher. An explicit OpenOCD executable may be passed
   as the first argument; otherwise the repository binary is used.

``scripts/load-firmware.sh``
   Load a monitor or compatible standalone ELF through a running OpenOCD GDB
   server, halt the target, load and compare sections, set ``$pc`` to ``_start``,
   resume, and disconnect. The
   script checks ``localhost:3333`` before starting GDB so a missing OpenOCD
   server cannot fall back to GDB's local ``exec`` target and produce misleading
   section comparisons. With no argument it uses the standalone
   ``build/hazard3-boot-monitor.elf`` output. Complete board builds should pass
   the board-specific ELF explicitly or use the matching
   ``scripts/gdb/load-*-monitor.gdb`` helper. Custom ELFs must provide
   ``_start`` and match the target memory map and ISA. See
   :ref:`load-custom-elf` and :doc:`../user-guide/coremark`.

``scripts/load-firmware-12f.sh``
   One-command second-stage loader for ULX3S 12F. After the compact bitstream has
   been programmed, it reuses OpenOCD on port 3333 or starts the project launcher
   automatically, waits for the GDB server, loads and verifies the SDRAM-resident
   monitor, and cleans up only the OpenOCD process it started.

``scripts/load-firmware.bat``
   Native Windows monitor loader using GDB and OpenOCD.

``scripts/load-fpga-bitstream.bat``
   Native Windows helper for loading a generated or prebuilt FPGA bitstream.

``scripts/flash-ulx3s-persistent.sh``
   Program ``build/fpga_ulx3s_85f.bit`` into ULX3S SPI flash for persistent cold
   boot. This is distinct from volatile SRAM programming.

UART control
------------

``scripts/return-to-monitor.py``
   Send Ctrl-X over the UART so a running Doom instance exits to the resident
   monitor, then release the serial port. Defaults are ``/dev/ttyS7`` and 115200
   baud.

``scripts/restart-from-monitor.py``
   Send monitor command ``j`` to launch an already validated Doom image/IWAD,
   then release the serial port. Defaults are ``/dev/ttyS7`` and 115200 baud.

GDB helpers
-----------

``scripts/hazard3-debug.gdb``
   Common Hazard3 GDB command definitions used by the project debug setup.

``scripts/gdb/load-ulx3s-85f-monitor.gdb``
   Load, verify, and run the monitor produced by the complete ULX3S 85F build at
   ``build/ulx3s-85f/monitor/hazard3-boot-monitor.elf``.

``scripts/gdb/load-ulx3s-12f-monitor.gdb``
   Load, verify, and run the SDRAM-resident monitor produced by the complete
   ULX3S 12F build at ``build/ulx3s-12f/monitor/hazard3-boot-monitor.elf``.

``scripts/gdb/load-ulx4m-ld-85f-monitor.gdb``
   Load, verify, and run the monitor produced by the complete ULX4M-LD 85F build
   at ``build/ulx4m-ld/monitor/hazard3-boot-monitor.elf``. Use the monitor from
   the same board build as the FPGA image so clock, memory-map, linker, and
   loader-protocol settings remain matched.

``scripts/gdb/sao-probe.gdb``
   Probe SAO bridge state from GDB.

``scripts/gdb/sao-scan.gdb``
   Exercise the SAO I2C scan path from GDB.

``scripts/gdb/sao-touchwheel-test.gdb``
   SAO touchwheel test/debug sequence.

``scripts/gdb/sao-touchwheel-led-off.gdb``
   Turn off the touchwheel LED through the GDB debug path.

CoreMark and ELF analysis
-------------------------

``scripts/build-coremark.sh``
   Build the Hazard3 CoreMark port. ``COREMARK_BUILD_PROFILE`` selects
   ``baseline`` or ``tuned``; iteration count, system clock, build directory,
   Hazard3 checkout, and toolchain prefix can also be overridden.

``scripts/run-coremark.sh``
   Run ``performance`` or ``validation`` CoreMark images, or use ``qualify`` to
   run both and summarize the result. A serial port may be supplied for automated
   UART capture. OpenOCD must already be running; ``qualify`` requires a serial
   port. See :doc:`../user-guide/coremark` for the complete procedure.

``scripts/peek-elf.sh``
   Inspect a RISC-V map/ELF, the selected GCC multilib, linked libgcc members,
   and final ISA attributes. With no arguments it examines the baseline CoreMark
   build under ``build/coremark/baseline/``.

``scripts/check-elf-segments.py``
   Validate one or more executable, little-endian RISC-V ELF32 files using
   Python 3 without third-party packages. The checker rejects writable and
   executable load segments (RWE), verifies that the entry point is in a
   file-backed executable segment, and checks allocated section coverage and
   permissions. An optional ``--baseline`` ELF may contain RWE segments;
   comparison requires the same entry point, allocated section names, virtual
   and physical addresses, sizes, flags, alignment, and file-backed section
   bytes. File offsets and inter-section padding bytes are not compared.
   Failures return a nonzero exit status. See :doc:`../architecture/memory-map`
   for the linker regions and expected permissions.

Run from the repository root after linking the firmware. For example, on
Linux or WSL:

.. code-block:: bash

   python3 scripts/check-elf-segments.py build/ulx3s-85f/doom-image/hazard3-doom.elf

On Windows PowerShell with Python 3 on PATH:

.. code-block:: powershell

   python scripts/check-elf-segments.py build/ulx3s-85f/doom-image/hazard3-doom.elf

To compare saved before/after ELF files built from the same firmware sources
and settings, supply their actual paths. For example, if saved in the
repository root as ``before.elf`` and ``after.elf``, use Linux or WSL:

.. code-block:: bash

   python3 scripts/check-elf-segments.py --baseline before.elf after.elf

On Windows PowerShell:

.. code-block:: powershell

   python scripts/check-elf-segments.py --baseline before.elf after.elf

The comparison is an ELF section-level regression check, not a hardware
runtime test or a comparison of complete packaged H3IMG files.

Repository hygiene and generated inventory
------------------------------------------

``scripts/test-scripts.sh``
   Run Bash syntax and ShellCheck validation, Python compilation, optional
   PowerShell parsing, generated seed-matrix checks, sweep-dispatch checks, and
   repository-policy checks. With no options it avoids builds and hardware.
   ``--integration`` additionally executes the complete builds and routed
   sample sweeps for all three ECP5 targets. The integration seed lists are
   defined in ``test-scripts.sh``; they are separate from the board build
   defaults in ``ecp5-board-defaults.sh``. Use the target-specific
   ``SCRIPT_TEST_*_SEEDS`` variables or ``SCRIPT_TEST_SWEEP_SEEDS`` to override
   all three lists; ``SCRIPT_TEST_SWEEP_JOBS`` controls concurrency. A sweep
   that completes without a timing-passing sampled seed is reported as a
   warning, or as a failure when ``SCRIPT_TEST_REQUIRE_TIMING_PASS=1``.
   Per-command logs are retained below
   ``build/script-tests/integration-logs/``. The runner compares tracked state
   before and after the integration run. Use
   ``--integration --dry-run`` to inspect the long-running commands first.
   Programming, OpenOCD, UART/GDB sessions, intentionally mutating checkout
   operations, and destructive cleanup remain excluded from this test mode.

.. code-block:: bash

   ./scripts/test-scripts.sh
   ./scripts/test-scripts.sh --integration --dry-run
   ./scripts/test-scripts.sh --integration

``scripts/check-executable.sh``
   Verify that tracked shell scripts changed in recent commits carry the Git
   executable bit. The default window is the five most recent commits.

``scripts/git-exe.sh``
   Mark one tracked file executable in the Git index and print the resulting
   index entry.

``scripts/check-nettype.sh``
   Validate ``default_nettype`` handling in Git-tracked project RTL beneath
   ``src/`` and ``tests/``. Vendored bootloader and submodule sources are not
   included.

``scripts/inventory.sh``
   Inventory Git-tracked files for the requested path and write deterministic
   Markdown, TSV, and SHA-256 reports. The script asks Git for tracked files
   instead of walking ignored/untracked toolchains.

``scripts/INVENTORY.md``
   Generated human-readable scripts-directory inventory.

``scripts/INVENTORY.tsv``
   Generated machine-readable scripts-directory inventory.

``scripts/INVENTORY.sha256``
   Generated SHA-256 inventory output.

``scripts/full-clean.sh``
   Clean supported FPGA synthesis targets and remove the Hazard3-Doom ``build/``
   tree. ``--dry-run`` previews the cleanup. Submodules, WAD files, and checked-in
   LiteDRAM sources are intentionally preserved.

VisualGDB and Windows toolchain validation
------------------------------------------

``scripts/check-windows-visualgdb.ps1``
   Validate the native-Windows VisualGDB/NMake project settings and expected
   xPack monitor build/clean commands.

``scripts/check-wsl-visualgdb.ps1``
   Validate the WSL VisualGDB bridge, expected WSL build/debug paths, and tracked
   shell-script line endings needed by Bash.

``scripts/setup-xpack-riscv-gcc.cmd``
   Install/configure xPack GNU RISC-V Embedded GCC under ``bin/riscv-gcc`` for
   the native Windows build flow.

.. note::

   Script behavior evolves faster than the architecture documentation. When an
   option is not documented here, use the checked-out script's usage/help text
   and environment-variable validation as the authoritative source.

Related links
-------------

* `RISC-V GCC XPACK <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_
