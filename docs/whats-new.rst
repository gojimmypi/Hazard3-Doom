What's New
==========

Follow significant additions and updates to the Hazard3-Doom documentation.
The most recent entries appear first. Each entry links to the relevant page
in the selected documentation version. This is a documentation activity log,
not a list of software releases.

.. note::

   This activity log is maintained in English and shared by the English,
   French and Croatian documentation builds.

.. note::

   The retrospective entries through 2026-12-01 are provisional. Their
   dates are taken from the available documentation archive, not verified
   Git commits. A date identifies a recorded file timestamp, which may
   reflect a checkout or later edit rather than first publication. The
   descriptions summarize the available pages, not verified commit diffs.
   See the `documentation commit history
   <https://github.com/gojimmypi/Hazard3-Doom/commits/develop/docs>`_
   for the authoritative history.

2026-12-01
----------

* **Added:** :doc:`user-guide/ghidra-wolfboot` - Build and install the
  independent wolfBoot loader, generate and inspect a synthetic firmware
  image, and import it into Ghidra. Includes screenshots, manifest and
  payload memory mapping, and standalone CLI inspection and extraction.
  The documented initial loader does not establish cryptographic integrity,
  authenticity or boot authorization.
* **Updated:** :doc:`user-guide/ghidra` - Distinguishes the existing H3IMG
  extension from the independent wolfBoot loader and links to the new
  firmware analysis guide.
* **Updated:** :doc:`user-guide/index` - Adds the wolfBoot firmware analysis
  page to the debugging section alongside the H3IMG and JTAG guides.

2026-11-30
----------

* **Added:** :doc:`walkthroughs/index` - Introduces a dedicated collection
  of guided embedded systems exercises with prerequisites, commands,
  expected observations and completion criteria.
* **Added:** :doc:`walkthroughs/wolfboot-blinky` - A step-by-step exercise
  covering native Windows and WSL host builds, RISC-V cross-compilation,
  direct LED operation, development signing keys, authenticated execution,
  and rejection tests using OpenOCD and GDB on the ULX3S-85F. This is a
  volatile authenticated execution demonstration, not production secure boot.

2026-11-26
----------

* **Documented:** :doc:`reference/timing-sweeps` - Reproducible ECP5
  place-and-route experiments, board defaults, timing criteria, local
  seed sweeps and the GitHub Actions sweep workflow. Explains why timing
  results must be tied to the netlist, device and toolchain.
* **Documented:** :doc:`reference/board-profiles` - Board-specific memory,
  clock and routing settings, including the ULX3S-85F device-selection
  warning for release v0.2.0 and the distinction between timing results
  and hardware qualification.

2026-11-25
----------

* **Documented:** :doc:`hardware/ulx5m/serv-bootloader` - SERV DFU
  bootloader setup, startup modes, installation, backup, identity checks,
  secondary-image handling and recovery. Distinguishes verified operating
  profiles from procedures that still require hardware qualification.
* **Documented:** :doc:`hardware/ulx5m/index` and
  :doc:`hardware/ulx5m/bringup` - GateMate V005 board notes, carrier power,
  USB and JTAG behavior, SW1 boot selection and hardware bring-up records.
* **Documented:** :doc:`user-guide/bootloader` - DFU operation and recovery
  for the supported boards, including the experimental ULX5M-GS port.
* **Documented:** :doc:`getting-started/no-install` and
  :doc:`getting-started/build` - Browser-only operation with prebuilt
  files, build-from-source procedures and target-specific build settings.
* **Documented:** :doc:`architecture/video` - Indexed framebuffer and
  palette operation, board-specific HDMI output geometry and the Web
  Serial screen-snip path.
* **Documented:** :doc:`reference/scripts` - Board build scripts,
  configurable routing, seed sweeps, programming and debug helpers.
* **Documented:** :doc:`user-guide/sao` - SAO connector, monitor I2C
  commands, HDMI diagnostics and ESP32 sharing.

2026-11-11
----------

* **Documented:** :doc:`hardware/ulx5m/multiboot-v72` - The October 28
  hardware-verified GateMate runtime secondary boot, acceptance evidence
  and integration boundaries.
* **Documented:** :doc:`hardware/ulx3s/fpga-and-clocking` and
  :doc:`hardware/ulx3s/schematic-highlights` - FPGA clock domains,
  target-specific timing closure and schematic-level peripheral details.
* **Documented:** :doc:`user-guide/coremark` - Bare-metal CoreMark
  builds, benchmark profiles, UART result capture and qualification.
* **Documented:** :doc:`user-guide/jtag-debugging` - OpenOCD and GDB
  workflows, onboard and external JTAG adapters, ESP32 debugging and
  host-specific USB driver considerations.
* **Documented:** :doc:`user-guide/i2cdriver` - Interactive HDMI I2C
  diagnostics, address heatmap, transaction log, logical trace and bus
  recovery controls.
* **Documented:** :doc:`reference/h3img-format` - H3IMG executable
  container layout, header fields, compatibility and H3L UART upload.
* **Documented:** :doc:`user-guide/web-tool` - Browser Device Tool,
  optional local loader, FPGA programming and firmware/IWAD uploads.
* **Documented:** :doc:`troubleshooting` - Board power, USB driver,
  WebUSB, Web Serial and programming diagnostics.

2026-10-04
----------

The archive records this common timestamp for much of the earlier
manual. The following are baseline documentation topics, not claims
that all of these pages were introduced on this date.

* **Documented:** :doc:`architecture/hazard3/index` - Educational
  processor reference covering the RISC-V ISA, three-stage pipeline,
  bus interface, traps, interrupts, debug architecture, upstream RTL
  and a guided source-code tour.
* **Documented:** :doc:`architecture/system`,
  :doc:`architecture/memory-map` and :doc:`architecture/repositories` -
  SoC organization, software-visible memory and repository ownership.
* **Documented:** :doc:`hardware/ulx3s/index` and
  :doc:`hardware/ulx4m/index` - Board variants, FPGA and memory architecture,
  pin constraints, interfaces, storage and persistent configuration.
* **Documented:** :doc:`getting-started/quick-start` and
  :doc:`getting-started/programming` - Source builds, temporary FPGA
  programming, persistent boot and UART-based Doom loading.
* **Documented:** :doc:`getting-started/tiny-tapeout-ulx3s` - Tiny Tapeout
  FPGA builds for ULX3S, including local and GitHub Actions workflows.
* **Documented:** :doc:`user-guide/web-flasher` and
  :doc:`user-guide/web-serial` - Browser FPGA programming, USB ownership
  and host setup, UART console and indexed HDMI screenshot capture.
* **Documented:** :doc:`user-guide/monitor`, :doc:`user-guide/doom` and
  :doc:`user-guide/sd-card` - Resident monitor, Doom loading and controls,
  video operation and micro-SD cold boot.
* **Documented:** :doc:`user-guide/pinouts` and
  :doc:`reference/apb-peripherals` - Board wiring, custom pinout generation,
  memory-mapped peripherals and standalone APB examples.
