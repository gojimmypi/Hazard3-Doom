What's New
==========

Follow significant additions and updates to the Hazard3-Doom documentation.
The most recent entries appear first. Each entry links to the relevant page
in the selected documentation version. This is a documentation activity log,
not a list of software releases.

.. note::

   This activity log is maintained in English and shared by the English,
   French and Croatian documentation builds.

Historical entries are based on the Git committer dates and file changes in
the `documentation commit history
<https://github.com/gojimmypi/Hazard3-Doom/commits/develop/docs>`_. Dates
identify commits, not necessarily publication dates. Descriptions summarize
significant changes rather than every commit; routine maintenance and
translation-only edits are generally omitted. Links lead to the current
pages in the selected documentation version, not historical snapshots.

2026-12-01
----------

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds explicit ChaCha20 and
  AES-CTR encrypted firmware inspection, key/IV formats, verified plaintext
  export, Ghidra import exercise and sensitive-data precautions.
* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds SHA-256 digest and
  Ed25519 signature verification, genuine upstream and independent signed
  fixture exercises, public-key selection, verification status explanations,
  digest coverage and cryptographic field color legends, negative test cases,
  and Windows/Linux automated regression instructions. Device boot
  authorization remains unchecked.
* **Added:** :doc:`user-guide/ghidra-wolfboot` - Build and install the
  independent wolfBoot loader, generate and inspect a synthetic firmware
  image, and import it into Ghidra. Includes screenshots, manifest and
  payload memory mapping, and standalone CLI inspection and extraction.
  This entry records the initial guide; the verification instructions are
  included in the update above.
* **Updated:** :doc:`user-guide/ghidra` - Distinguishes the existing H3IMG
  extension from the independent wolfBoot loader and links to the new
  firmware analysis guide.
* **Updated:** :doc:`user-guide/index` - Adds the wolfBoot firmware analysis
  page to the debugging section alongside the H3IMG and JTAG guides.

.. Historical source commits: ca0cf9f7, 57ac8584, fe75b7b9

2026-11-30
----------

* **Added:** :doc:`walkthroughs/index` and :doc:`walkthroughs/wolfboot-blinky`
  - Introduces educational walkthroughs and the authenticated Blinky exercise,
  covering host builds, RISC-V cross-compilation, signing, authenticated
  execution and rejection tests on ULX3S-85F. This is a volatile authenticated
  execution demonstration, not production secure boot.

.. Historical source commits: d435d9fe

2026-11-28
----------

* **Updated:** :doc:`reference/board-profiles` and
  :doc:`reference/timing-sweeps` - Generalizes ECP5 clock-name discovery for
  ULX3S and ULX4M timing analysis.

.. Historical source commits: 35a13c5d

2026-11-25
----------

* **Updated:** :doc:`hardware/ulx5m/serv-bootloader` - Records the initial
  working ULX5M bootloader milestone and updates its operating documentation.

.. Historical source commits: 74db4037

2026-11-19
----------

* **Updated:** :doc:`reference/board-profiles`, :doc:`reference/scripts`,
  :doc:`reference/timing-sweeps`, :doc:`getting-started/build` and
  :doc:`architecture/video` - Documents configurable FPGA device, package,
  speed grade and HDMI settings, with corresponding build and timing-sweep
  procedures.

.. Historical source commits: 1a4b257b

2026-11-04
----------

* **Updated:** :doc:`user-guide/sao` - Corrects SAO pinout information and
  adds ULX3S J1/J2 pin-1 illustrations.

.. Historical source commits: 1d2e5c5a

2026-11-03
----------

* **Updated:** :doc:`reference/board-profiles` and
  :doc:`getting-started/no-install` - Documents the reduced ULX3S default
  clock and ECP5 speed grade 6 for LFE5U-85F-6BG381C.

.. Historical source commits: 32b3fd7d

2026-10-31
----------

* **Updated:** :doc:`hardware/ulx5m/serv-bootloader` and
  :doc:`user-guide/bootloader` - Records the working ULX5M-GS seed-160
  bootloader and the accompanying regression-test milestone.

.. Historical source commits: 757c233e

2026-10-30
----------

* **Added:** :doc:`hardware/ulx5m/serv-bootloader` - Introduces the dedicated
  SERV bootloader guide during full-image update testing.
* **Updated:** :doc:`hardware/ulx5m/serv-bootloader`,
  :doc:`hardware/ulx5m/bringup` and :doc:`user-guide/bootloader` - Documents
  qualification of seed-160 FWTF DFU for the first guarded flash write, then
  still work in progress, and adds SW1 configuration imagery.

.. Historical source commits: 48de8198, d15db9c0

2026-10-29
----------

* **Added:** :doc:`hardware/ulx5m/multiboot-v72` - Records the GateMate v72
  multiboot work as testing moves toward v73 and a new timing sweep.

.. Historical source commits: b14c2251

2026-10-28
----------

* **Updated:** :doc:`hardware/ulx5m/bringup`, :doc:`hardware/ulx5m/index` and
  :doc:`user-guide/bootloader` - Expands ULX5M bootloader-mode and board
  configuration documentation. The same day also adds the ULX5M-GS v005
  schematic to the repository.
* **Updated:** :doc:`user-guide/i2cdriver` - Updates I2CDriver material
  alongside the ULX5M documentation; an HDMI I2CDriver example image is added
  the same day.

.. Historical source commits: 5780438e

2026-10-23
----------

* **Added:** :doc:`hardware/ulx3s/schematic-highlights` and
  :doc:`hardware/ulx5m/bringup` - Adds ULX3S schematic highlights and ULX5M
  hardware bring-up notes. Related hardware references are expanded.

.. Historical source commits: 3c73267d

2026-10-21
----------

* **Updated:** :doc:`hardware/ulx5m/index`, :doc:`hardware/index` and
  :doc:`troubleshooting` - Expands ULX5M hardware notes, carrier USB power
  illustrations, and troubleshooting alongside the bootloader seed sweep.

.. Historical source commits: 1ecf6d78

2026-10-20
----------

* **Added:** :doc:`hardware/ulx5m/index` - Introduces the ULX5M hardware
  documentation.

.. Historical source commits: f10cc3d5

2026-10-18
----------

* **Updated:** :doc:`user-guide/bootloader`, :doc:`troubleshooting` and
  :doc:`reference/scripts` - Records verified JEDEC diagnostics, flash read
  verification, recovery procedures and validated 4 MiB flash backups for
  ULX5M.

.. Historical source commits: ce91f794, 335aac58

2026-10-17
----------

* **Updated:** :doc:`user-guide/bootloader` and :doc:`troubleshooting` -
  Records the initial ULX5M bootloader timing pass at 48 MHz.

.. Historical source commits: 6c4bd02a

2026-10-12
----------

* **Added:** :doc:`user-guide/coremark` - Introduces CoreMark benchmark
  documentation.
* **Updated:** :doc:`user-guide/jtag-debugging` and :doc:`reference/scripts` -
  Updates debugging and script references alongside the CoreMark material.
* **Added:** :doc:`user-guide/ghidra` and :doc:`reference/h3img-format` -
  Introduces the H3IMG Ghidra extension and the executable-container format
  reference.
* **Updated:** :doc:`user-guide/web-tool` - Updates the browser Device Tool
  documentation alongside the H3IMG extension.

.. Historical source commits: 2ad8f5aa, ac9c6713

2026-10-11
----------

* **Updated:** :doc:`reference/board-profiles`,
  :doc:`reference/timing-sweeps`, :doc:`reference/scripts`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`getting-started/build` and
  :doc:`user-guide/build` - Documents improved ECP5 routing defaults and
  consistent seeds across board-specific build procedures.

.. Historical source commits: 9b646ec6

2026-10-05
----------

* **Updated:** :doc:`user-guide/jtag-debugging` and :doc:`troubleshooting` -
  Documents initial ULX4M-LD JTAG debugging with VisualGDB.

.. Historical source commits: 611c548f

2026-10-01
----------

* **Updated:** :doc:`getting-started/prerequisites`,
  :doc:`getting-started/quick-start`, :doc:`troubleshooting` and
  :doc:`reference/apb-peripherals` - Improves cross-platform toolchain
  discovery and installation instructions.

.. Historical source commits: 5db06b8f

2026-09-29
----------

* **Updated:** :doc:`getting-started/index`, :doc:`getting-started/build`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/programming` and
  :doc:`troubleshooting` - Clarifies Linux and OSS CAD Suite setup and
  synchronizes French and Croatian documentation.

.. Historical source commits: 3cecc3ee

2026-09-21
----------

* **Added:** :doc:`reference/apb-peripherals` - Introduces the memory-mapped
  APB peripherals reference.
* **Updated:** :doc:`architecture/memory-map`,
  :doc:`getting-started/no-install`, :doc:`user-guide/doom`,
  :doc:`user-guide/sd-card`, :doc:`user-guide/monitor`,
  :doc:`user-guide/web-tool` and :doc:`user-guide/bootloader` - Documents the
  migration from .h3d to .h3img across firmware loading, storage, browser
  tools and boot procedures.

.. Historical source commits: 4aa74893

2026-09-17
----------

* **Updated:** :doc:`user-guide/pinouts`, :doc:`user-guide/jtag-debugging`,
  :doc:`getting-started/no-install` and :doc:`user-guide/web-flasher` - Adds
  ULX3S JTAG and UART pinout illustrations and clarifies wiring and
  programming instructions.
* **Added:** :doc:`getting-started/no-install` - Introduces the browser-only
  getting started workflow using prebuilt files, FPGA programming, firmware
  upload and IWAD upload.

.. Historical source commits: 3268b225, 4a9888b5

2026-09-16
----------

* **Updated:** :doc:`user-guide/build` and :doc:`user-guide/bootloader` - Pins
  the documented OSS CAD Suite version to 2026-09-14; this records a
  historical toolchain selection, not a current recommendation.
* **Added:** :doc:`reference/figures` - Adds the documentation list of figures
  and associated figure references.

.. Historical source commits: f12d091b, b1ffe4a6

2026-09-15
----------

* **Added:** :doc:`user-guide/pinouts` - Introduces the dedicated board pinout
  guide.
* **Updated:** :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx4m/pinout-and-revisions`, :doc:`hardware/ulx4m/memory` and
  :doc:`user-guide/jtag-debugging` - Expands hardware, memory and debug
  illustrations and links, including ECP5 comparison and ULX4M-LD pinout
  imagery.

.. Historical source commits: 79c72de5

2026-09-14
----------

* **Updated:** :doc:`getting-started/quick-start` - Adds the system
  requirements checking script to the quick-start instructions.
* **Updated:** :doc:`user-guide/web-flasher` - Documents operating-system
  detection in the web flasher.
* **Updated:** :doc:`architecture/hazard3/index` and
  :doc:`architecture/hazard3/isa-and-configuration` - Integrates the upstream
  Hazard3 processor documentation into the project manual.

.. Historical source commits: 8374220e, 4b1ba1b2, 69ec9aee

2026-09-13
----------

* **Updated:** :doc:`user-guide/web-tool`, :doc:`user-guide/web-flasher`,
  :doc:`user-guide/web-serial`, :doc:`getting-started/quick-start` and
  :doc:`troubleshooting` - Updates the browser Device Tool operating
  instructions, related programming and serial workflows, and troubleshooting.
* **Updated:** :doc:`user-guide/web-serial` - Clarifies the H3SNIP1 protocol.

.. Historical source commits: 1656151a, fa0a249e

2026-09-12
----------

* **Updated:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/source-tour` and :doc:`architecture/repositories`
  - Parameterizes references to the Hazard3 submodule commit so the
  architectural guide can track the selected source revision.

.. Historical source commits: 97c1c426

2026-09-11
----------

* **Updated:** :doc:`troubleshooting`, :doc:`getting-started/vm-tips`,
  :doc:`getting-started/prerequisites`, :doc:`user-guide/jtag-debugging` and
  :doc:`user-guide/web-tool` - Expands USB troubleshooting and
  host/virtual-machine setup guidance.
* **Added:** :doc:`user-guide/build` - Introduces the dedicated user build
  guide.
* **Updated:** :doc:`user-guide/sao` and :doc:`getting-started/quick-start` -
  Improves I2C SAO documentation and related quick-start guidance.

.. Historical source commits: cee189cc, 0904edd0, a036d67c

2026-09-10
----------

* **Added:** :doc:`hardware/ulx3s/index`,
  :doc:`hardware/ulx3s/overview-and-variants`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`hardware/ulx3s/memory`,
  :doc:`hardware/ulx3s/boot-and-flash`, :doc:`hardware/ulx3s/interfaces`,
  :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx3s/video-and-storage` and :doc:`hardware/ulx3s/sources` -
  Introduces the comprehensive ULX3S hardware guide.
* **Added:** :doc:`getting-started/vm-tips` - Adds virtual-machine setup
  guidance.
* **Updated:** :doc:`getting-started/prerequisites`,
  :doc:`hardware/ulx4m/sources` and :doc:`troubleshooting` - Expands system
  requirements and hardware references, including ULX4M schematics.

.. Historical source commits: 8590e3a5, ff85eda0

2026-09-06
----------

* **Added:** :doc:`user-guide/web-tool` - Introduces the browser Device Tool
  guide and its integrated programming and serial workflows.
* **Updated:** :doc:`getting-started/build`, :doc:`reference/board-profiles`
  and :doc:`reference/scripts` - Updates build and board-specific seed
  guidance for the release.

.. Historical source commits: da2371a1, b0b51d47

2026-09-05
----------

* **Added:** :doc:`getting-started/tiny-tapeout-ulx3s` - Introduces the Tiny
  Tapeout FPGA workflow for ULX3S.
* **Added:** :doc:`hardware/index`, :doc:`hardware/ulx4m/index`,
  :doc:`hardware/ulx4m/overview-and-variants`,
  :doc:`hardware/ulx4m/fpga-and-clocking`, :doc:`hardware/ulx4m/memory`,
  :doc:`hardware/ulx4m/boot-and-flash`, :doc:`hardware/ulx4m/interfaces`,
  :doc:`hardware/ulx4m/pinout-and-revisions`,
  :doc:`hardware/ulx4m/video-and-storage` and :doc:`hardware/ulx4m/sources` -
  Introduces the hardware documentation section and comprehensive ULX4M
  hardware guide.

.. Historical source commits: 2989baf0, 2358e2ae

2026-09-03
----------

* **Added:** :doc:`user-guide/bootloader` - Introduces DFU bootloader
  documentation, with programming and debugging references.
* **Updated:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration`,
  :doc:`architecture/memory-map`, :doc:`reference/board-profiles` and
  :doc:`reference/timing-sweeps` - Expands the ULX4M DDR3 integration, memory
  map and board-specific reference material.

.. Historical source commits: 3292ae0c, cfa207e3

2026-09-02
----------

* **Updated:** :doc:`reference/timing-sweeps` - Refines timing sweep metrics
  and the use of passing seeds.

.. Historical source commits: f87f01a4

2026-08-31
----------

* **Added:** :doc:`reference/timing-sweeps` - Introduces timing sweep
  documentation for reproducible FPGA place-and-route experiments.

.. Historical source commits: 55f3bb61

2026-08-30
----------

* **Added:** :doc:`about/index` - Introduces the dedicated project overview.
* **Updated:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration` and
  :doc:`reference/board-profiles` - Updates processor integration and board
  profiles for ULX4M.

.. Historical source commits: bb47a4e5

2026-08-28
----------

* **Updated:** :doc:`getting-started/build`,
  :doc:`getting-started/quick-start`, :doc:`reference/board-profiles`,
  :doc:`reference/scripts` and :doc:`user-guide/web-flasher` - Synchronizes
  build, board and programming guidance with recent project changes.
* **Documentation:** French and Croatian localization work is recorded in
  the Git history on this date.

.. Historical source commits: 0e6cf996

2026-08-26
----------

* **Updated:** :doc:`reference/scripts`, :doc:`reference/board-profiles`,
  :doc:`getting-started/build` and :doc:`user-guide/web-flasher` - Updates
  script usage and related build and programming documentation.
* **Updated:** :doc:`faq` - Adds blank-display and target execution
  troubleshooting tips.

.. Historical source commits: fef116ed, e96e0a11

2026-08-22
----------

* **Updated:** :doc:`user-guide/web-flasher`, :doc:`user-guide/web-serial`,
  :doc:`troubleshooting` and :doc:`user-guide/jtag-debugging` - Expands
  WebUSB, Web Serial, WinUSB and USB driver guidance.

.. Historical source commits: 2e88d9fc

2026-08-21
----------

* **Added:** :doc:`user-guide/web-flasher` and :doc:`faq` - Introduces
  browser-based USB FPGA programming documentation and the FAQ.

.. Historical source commits: 8327d060

2026-08-20
----------

* **Added:** :doc:`user-guide/web-serial` - Introduces the browser-based UART
  console documentation.
* **Updated:** :doc:`architecture/video`, :doc:`user-guide/monitor`,
  :doc:`user-guide/doom`, :doc:`user-guide/i2cdriver` and
  :doc:`reference/commands` - Updates video, monitor and application
  documentation alongside Web Serial support.

.. Historical source commits: 04a2f615

2026-08-19
----------

* **Added:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/overview`,
  :doc:`architecture/hazard3/isa-and-configuration`,
  :doc:`architecture/hazard3/pipeline`,
  :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/traps-and-interrupts`,
  :doc:`architecture/hazard3/debug`,
  :doc:`architecture/hazard3/project-integration` and
  :doc:`architecture/hazard3/source-tour` - Introduces the detailed Hazard3
  processor architecture reference, including ISA, pipeline, bus, exceptions,
  debugging, integration and source tour.

.. Historical source commits: 8a18749e

2026-08-17
----------

* **Added:** :doc:`user-guide/i2cdriver` - Introduces I2CDriver documentation
  and interactive I2C diagnostic features.
* **Updated:** :doc:`user-guide/sao`, :doc:`user-guide/monitor`,
  :doc:`architecture/video` and :doc:`reference/commands` - Updates
  I2C-related monitor commands, SAO and video documentation.
* **Added:** :doc:`index`, :doc:`getting-started/index`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/quick-start`,
  :doc:`getting-started/build` and :doc:`getting-started/programming` -
  Initial Read the Docs manual, with prerequisites, getting started, build and
  programming instructions.
* **Added:** :doc:`architecture/index`, :doc:`architecture/system`,
  :doc:`architecture/memory-map`, :doc:`architecture/repositories` and
  :doc:`architecture/video` - Initial system architecture, memory map,
  repository and video documentation.
* **Added:** :doc:`user-guide/index`, :doc:`user-guide/doom`,
  :doc:`user-guide/monitor`, :doc:`user-guide/jtag-debugging`,
  :doc:`user-guide/sao` and :doc:`user-guide/sd-card` - Initial user guide for
  Doom, monitor operation, JTAG debugging, SAO and SD-card support.
* **Added:** :doc:`reference/index`, :doc:`reference/board-profiles`,
  :doc:`reference/commands`, :doc:`reference/scripts`, :doc:`troubleshooting`
  and :doc:`contributing` - Initial board profiles, monitor commands, scripts,
  troubleshooting and contribution instructions.

.. Historical source commits: 776cac75, 8f265a41
