What's New
==========

Follow significant additions and updates to the Hazard3-Doom documentation.
The most recent entries appear first. Each entry links to the relevant page
in the selected documentation version. This is a documentation activity log,
not a list of software releases.

Historical entries are based on the Git committer dates and file changes in
the `documentation commit history
<https://github.com/gojimmypi/Hazard3-Doom/commits/develop/docs>`_. Dates
identify documentation commits, not necessarily publication dates. Descriptions
summarize significant changes rather than every commit; routine maintenance
and translation-only edits are generally omitted. Links lead to current pages
in the selected documentation version, not historical snapshots.

.. _whats-new-2026-12-22:

2026-12-22
----------

.. _whats-new-2026-12-22-01:

ULX5M-GS JP1 and POR_EN probe
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/por-probe` - SRAM-only diagnostic walkthrough,
  verified JP1 open and closed LED observations, and a separate cold-start
  screening procedure.

.. _whats-new-2026-12-10:

2026-12-10
----------

.. _whats-new-2026-12-10-01:

Video demonstrations
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`video-demos` - Links to the two Hazard3-Doom video demonstrations.

.. _whats-new-2026-12-04:

2026-12-04
----------

.. _whats-new-2026-12-04-01:

Renode simulation
~~~~~~~~~~~~~~~~~

* **Added:** :doc:`walkthroughs/renode` - Hardware-free RISC-V instruction,
  CPU and virtual GPIO exercises, installation, deterministic builds, regression
  reports and CI; corresponding glossary entries in all three languages.

.. _whats-new-2026-12-04-02:

Appearance and code copying
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`index` - Light, Dark and System appearance controls,
  localized copy-code buttons, and presentation regression tests.

.. _whats-new-2026-12-03:

2026-12-03
----------

.. _whats-new-2026-12-03-01:

wolfBoot Security Inspector
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/ghidra-wolfboot-inspector` - Dockable security
  inspector, four tabs, bidirectional navigation, row status colors, security
  notice and 85 model/16 headless snapshot checks.

.. _whats-new-2026-12-03-02:

wolfBoot import options
~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/ghidra-wolfboot-import` - Companion configuration,
  automatic cipher selection, remembered settings, file paths, processor labels,
  explicit CLI alternatives and signed Hazard3 blinky analysis.

.. _whats-new-2026-12-03-03:

wolfBoot build and tests
~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Shared rebuild defaults,
  Gradle native access, archive hash checks and regression instructions.

.. _whats-new-2026-12-03-04:

Signed Blinky analysis
~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`walkthroughs/wolfboot-blinky` - Signed-image analysis exercise.

.. _whats-new-2026-12-02:

2026-12-02
----------

.. _whats-new-2026-12-02-01:

Ghidra 12.2 support
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra-wolfboot` and :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 and 12.2/JDK 25 on Windows; separate build
  archives, API adapters, program database compatibility, explicit JDK
  selection, and the two-version GitHub Actions test matrix.

.. _whats-new-2026-12-02-02:

Ghidra installation
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra` - Ghidra downloads, Windows and
  Linux/WSL installation, JDK 21 and 25 selection, side-by-side installations
  and troubleshooting; linked from the wolfBoot guide.

.. _whats-new-2026-12-02-03:

Interactive glossary
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`glossary` - Terminology reference and automatic first-
  occurrence glossary links with local hover and keyboard previews.

.. _whats-new-2026-12-02-04:

Encrypted firmware import
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds direct encrypted
  firmware import in Ghidra, explicit cipher selection, key-file Browse
  controls, optional verified plaintext export, ciphertext provenance,
  and expanded regression and sensitive-data handling instructions.

.. _whats-new-2026-12-01:

2026-12-01
----------

.. _whats-new-2026-12-01-01:

Encrypted firmware inspection
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds explicit ChaCha20 and
  AES-CTR encrypted firmware inspection, key/IV formats, verified plaintext
  export, Ghidra import exercise and sensitive-data precautions.

.. _whats-new-2026-12-01-02:

Digest and signature verification
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds SHA-256 digest and
  Ed25519 signature verification, genuine upstream and independent signed
  fixture exercises, public-key selection, verification status explanations,
  digest coverage and cryptographic field color legends, negative test cases,
  and Windows/Linux automated regression instructions. Device boot
  authorization remains unchecked.

* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Documents cryptographic
  field highlighting in the wolfBoot firmware loader. Highlighting alone does
  not establish signature validity or boot authorization.

.. _whats-new-2026-12-01-03:

wolfBoot Ghidra extension
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/ghidra-wolfboot` - Build and install the
  independent wolfBoot loader for Ghidra 12.1.3, generate and inspect a synthetic firmware
  image, and import it into Ghidra. Includes screenshots, manifest and
  payload memory mapping, and standalone CLI inspection and extraction.
  This entry records the initial guide; the verification instructions are
  included in the update above.

.. _whats-new-2026-12-01-04:

Ghidra and User Guide links
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/ghidra` - Distinguishes the existing H3IMG
  extension from the independent wolfBoot loader and links to the new
  firmware analysis guide.

* **Updated:** :doc:`user-guide/index` - Adds the wolfBoot firmware analysis
  page to the debugging section alongside the H3IMG and JTAG guides.

.. _whats-new-2026-12-01-05:

Documentation activity log
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`whats-new` - Introduces this reverse chronological
  documentation activity log.

.. _whats-new-2026-12-01-06:

Contributor guidance
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`contributing` - Adds guidance for maintaining the
  documentation activity log.

.. Historical source commits: ca0cf9f7, 57ac8584, fe75b7b9

.. _whats-new-2026-11-30:

2026-11-30
----------

.. _whats-new-2026-11-30-01:

Educational walkthroughs
~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`walkthroughs/index` - Introduces a dedicated collection
  of guided embedded systems exercises with prerequisites, commands,
  expected observations and completion criteria.

.. _whats-new-2026-11-30-02:

Authenticated Blinky
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`walkthroughs/wolfboot-blinky` - A step-by-step exercise
  covering native Windows and WSL host builds, RISC-V cross-compilation,
  direct LED operation, development signing keys, authenticated execution,
  and rejection tests using OpenOCD and GDB on the ULX3S-85F. This is a
  volatile authenticated execution demonstration, not production secure boot.


.. Historical source commits: d435d9fe

.. _whats-new-2026-11-28:

2026-11-28
----------

.. _whats-new-2026-11-28-01:

ECP5 clock discovery
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/board-profiles` and
  :doc:`reference/timing-sweeps` - Generalizes ECP5 clock-name discovery for
  ULX3S and ULX4M timing analysis.

.. Historical source commits: 35a13c5d

.. _whats-new-2026-11-25:

2026-11-25
----------

.. _whats-new-2026-11-25-01:

ULX5M bootloader
~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx5m/serv-bootloader` - Records the initial
  working ULX5M bootloader milestone and updates its operating documentation.

.. Historical source commits: 74db4037

.. _whats-new-2026-11-19:

2026-11-19
----------

.. _whats-new-2026-11-19-01:

FPGA and HDMI settings
~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/board-profiles`, :doc:`reference/scripts`,
  :doc:`reference/timing-sweeps`, :doc:`getting-started/build` and
  :doc:`architecture/video` - Documents configurable FPGA device, package,
  speed grade and HDMI settings, with corresponding build and timing-sweep
  procedures.

.. Historical source commits: 1a4b257b

.. _whats-new-2026-11-04:

2026-11-04
----------

.. _whats-new-2026-11-04-01:

SAO pinouts
~~~~~~~~~~~

* **Updated:** :doc:`user-guide/sao` - Corrects SAO pinout information and
  adds ULX3S J1/J2 pin-1 illustrations.

.. Historical source commits: 1d2e5c5a

.. _whats-new-2026-11-03:

2026-11-03
----------

.. _whats-new-2026-11-03-01:

ULX3S clock defaults
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/board-profiles` and
  :doc:`getting-started/no-install` - Documents the reduced ULX3S default
  clock and ECP5 speed grade 6 for LFE5U-85F-6BG381C.

.. Historical source commits: 32b3fd7d

.. _whats-new-2026-10-31:

2026-10-31
----------

.. _whats-new-2026-10-31-01:

Seed-160 bootloader
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx5m/serv-bootloader` and
  :doc:`user-guide/bootloader` - Records the working ULX5M-GS seed-160
  bootloader and the accompanying regression-test milestone.

.. Historical source commits: 757c233e

.. _whats-new-2026-10-30:

2026-10-30
----------

.. _whats-new-2026-10-30-01:

SERV bootloader guide
~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/serv-bootloader` - Introduces the dedicated
  SERV bootloader guide during full-image update testing.

.. _whats-new-2026-10-30-02:

Guarded DFU flash write
~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx5m/serv-bootloader`,
  :doc:`hardware/ulx5m/bringup` and :doc:`user-guide/bootloader` - Documents
  qualification of seed-160 FWTF DFU for the first guarded flash write, then
  still work in progress, and adds SW1 configuration imagery.

.. Historical source commits: 48de8198, d15db9c0

.. _whats-new-2026-10-29:

2026-10-29
----------

.. _whats-new-2026-10-29-01:

GateMate multiboot v72
~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/multiboot-v72` - Records the GateMate v72
  multiboot work as testing moves toward v73 and a new timing sweep.

.. Historical source commits: b14c2251

.. _whats-new-2026-10-28:

2026-10-28
----------

.. _whats-new-2026-10-28-01:

ULX5M configuration
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx5m/bringup`, :doc:`hardware/ulx5m/index` and
  :doc:`user-guide/bootloader` - Expands ULX5M bootloader-mode and board
  configuration documentation. The same day also adds the ULX5M-GS v005
  schematic to the repository.

.. _whats-new-2026-10-28-02:

HDMI I2CDriver
~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/i2cdriver` - Updates I2CDriver material
  alongside the ULX5M documentation; an HDMI I2CDriver example image is added
  the same day.

.. Historical source commits: 5780438e

.. _whats-new-2026-10-23:

2026-10-23
----------

.. _whats-new-2026-10-23-01:

Hardware bring-up
~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx3s/schematic-highlights` and
  :doc:`hardware/ulx5m/bringup` - Adds ULX3S schematic highlights and ULX5M
  hardware bring-up notes. Related hardware references are expanded.

.. Historical source commits: 3c73267d

.. _whats-new-2026-10-21:

2026-10-21
----------

.. _whats-new-2026-10-21-01:

ULX5M power and troubleshooting
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx5m/index`, :doc:`hardware/index` and
  :doc:`troubleshooting` - Expands ULX5M hardware notes, carrier USB power
  illustrations, and troubleshooting alongside the bootloader seed sweep.

.. Historical source commits: 1ecf6d78

.. _whats-new-2026-10-20:

2026-10-20
----------

.. _whats-new-2026-10-20-01:

ULX5M hardware guide
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/index` - Introduces the ULX5M hardware
  documentation.

.. Historical source commits: f10cc3d5

.. _whats-new-2026-10-18:

2026-10-18
----------

.. _whats-new-2026-10-18-01:

Flash recovery and backups
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/bootloader`, :doc:`troubleshooting` and
  :doc:`reference/scripts` - Records verified JEDEC diagnostics, flash read
  verification, recovery procedures and validated 4 MiB flash backups for
  ULX5M.

.. Historical source commits: ce91f794, 335aac58

.. _whats-new-2026-10-17:

2026-10-17
----------

.. _whats-new-2026-10-17-01:

48 MHz bootloader timing
~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/bootloader` and :doc:`troubleshooting` -
  Records the initial ULX5M bootloader timing pass at 48 MHz.

.. Historical source commits: 6c4bd02a

.. _whats-new-2026-10-12:

2026-10-12
----------

.. _whats-new-2026-10-12-01:

CoreMark
~~~~~~~~

* **Added:** :doc:`user-guide/coremark` - Introduces CoreMark benchmark
  documentation.

.. _whats-new-2026-10-12-02:

Debugging and scripts
~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/jtag-debugging` and :doc:`reference/scripts` -
  Updates debugging and script references alongside the CoreMark material.

.. _whats-new-2026-10-12-03:

Ghidra H3IMG extension
~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/ghidra` and :doc:`reference/h3img-format` -
  Introduces the H3IMG Ghidra extension and the executable-container format
  reference.

.. _whats-new-2026-10-12-04:

Browser Device Tool
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/web-tool` - Updates the browser Device Tool
  documentation alongside the H3IMG extension.

.. Historical source commits: 2ad8f5aa, ac9c6713

.. _whats-new-2026-10-11:

2026-10-11
----------

.. _whats-new-2026-10-11-01:

ECP5 routing and seeds
~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/board-profiles`,
  :doc:`reference/timing-sweeps`, :doc:`reference/scripts`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`getting-started/build` and
  :doc:`user-guide/build` - Documents improved ECP5 routing defaults and
  consistent seeds across board-specific build procedures.

.. Historical source commits: 9b646ec6

.. _whats-new-2026-10-05:

2026-10-05
----------

.. _whats-new-2026-10-05-01:

ULX4M JTAG debugging
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/jtag-debugging` and :doc:`troubleshooting` -
  Documents initial ULX4M-LD JTAG debugging with VisualGDB.

.. Historical source commits: 611c548f

.. _whats-new-2026-10-01:

2026-10-01
----------

.. _whats-new-2026-10-01-01:

Cross-platform toolchains
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/prerequisites`,
  :doc:`getting-started/quick-start`, :doc:`troubleshooting` and
  :doc:`reference/apb-peripherals` - Improves cross-platform toolchain
  discovery and installation instructions.

.. Historical source commits: 5db06b8f

.. _whats-new-2026-09-29:

2026-09-29
----------

.. _whats-new-2026-09-29-01:

Linux and OSS CAD Suite
~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/index`, :doc:`getting-started/build`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/programming` and
  :doc:`troubleshooting` - Clarifies Linux and OSS CAD Suite setup and
  synchronizes French and Croatian documentation.

.. Historical source commits: 3cecc3ee

.. _whats-new-2026-09-21:

2026-09-21
----------

.. _whats-new-2026-09-21-01:

APB peripherals
~~~~~~~~~~~~~~~

* **Added:** :doc:`reference/apb-peripherals` - Introduces the memory-mapped
  APB peripherals reference.

.. _whats-new-2026-09-21-02:

H3IMG migration
~~~~~~~~~~~~~~~

* **Updated:** :doc:`architecture/memory-map`,
  :doc:`getting-started/no-install`, :doc:`user-guide/doom`,
  :doc:`user-guide/sd-card`, :doc:`user-guide/monitor`,
  :doc:`user-guide/web-tool` and :doc:`user-guide/bootloader` - Documents the
  migration from .h3d to .h3img across firmware loading, storage, browser
  tools and boot procedures.

.. Historical source commits: 4aa74893

.. _whats-new-2026-09-17:

2026-09-17
----------

.. _whats-new-2026-09-17-01:

JTAG and UART pinouts
~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/pinouts`, :doc:`user-guide/jtag-debugging`,
  :doc:`getting-started/no-install` and :doc:`user-guide/web-flasher` - Adds
  ULX3S JTAG and UART pinout illustrations and clarifies wiring and
  programming instructions.

.. _whats-new-2026-09-17-02:

Browser-only quick start
~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`getting-started/no-install` - Introduces the browser-only
  getting started workflow using prebuilt files, FPGA programming, firmware
  upload and IWAD upload.

.. Historical source commits: 3268b225, 4a9888b5

.. _whats-new-2026-09-16:

2026-09-16
----------

.. _whats-new-2026-09-16-01:

OSS CAD Suite version
~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/build` and :doc:`user-guide/bootloader` - Pins
  the documented OSS CAD Suite version to 2026-09-14; this records a
  historical toolchain selection, not a current recommendation.

.. _whats-new-2026-09-16-02:

List of figures
~~~~~~~~~~~~~~~

* **Added:** :doc:`reference/figures` - Adds the documentation list of figures
  and associated figure references.

.. Historical source commits: f12d091b, b1ffe4a6

.. _whats-new-2026-09-15:

2026-09-15
----------

.. _whats-new-2026-09-15-01:

Board pinout guide
~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/pinouts` - Introduces the dedicated board pinout
  guide.

.. _whats-new-2026-09-15-02:

Hardware illustrations
~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx4m/pinout-and-revisions`, :doc:`hardware/ulx4m/memory` and
  :doc:`user-guide/jtag-debugging` - Expands hardware, memory and debug
  illustrations and links, including ECP5 comparison and ULX4M-LD pinout
  imagery.

.. Historical source commits: 79c72de5

.. _whats-new-2026-09-14:

2026-09-14
----------

.. _whats-new-2026-09-14-01:

System requirements check
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/quick-start` - Adds the system
  requirements checking script to the quick-start instructions.

.. _whats-new-2026-09-14-02:

Web flasher OS detection
~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/web-flasher` - Documents operating-system
  detection in the web flasher.

.. _whats-new-2026-09-14-03:

Upstream Hazard3 manual
~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`architecture/hazard3/index` and
  :doc:`architecture/hazard3/isa-and-configuration` - Integrates the upstream
  Hazard3 processor documentation into the project manual.

.. Historical source commits: 8374220e, 4b1ba1b2, 69ec9aee

.. _whats-new-2026-09-13:

2026-09-13
----------

.. _whats-new-2026-09-13-01:

Browser tools and troubleshooting
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/web-tool`, :doc:`user-guide/web-flasher`,
  :doc:`user-guide/web-serial`, :doc:`getting-started/quick-start` and
  :doc:`troubleshooting` - Updates the browser Device Tool operating
  instructions, related programming and serial workflows, and troubleshooting.

.. _whats-new-2026-09-13-02:

H3SNIP1 protocol
~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/web-serial` - Clarifies the H3SNIP1 protocol.

.. Historical source commits: 1656151a, fa0a249e

.. _whats-new-2026-09-12:

2026-09-12
----------

.. _whats-new-2026-09-12-01:

Hazard3 source revision
~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/source-tour` and :doc:`architecture/repositories`
  - Parameterizes references to the Hazard3 submodule commit so the
  architectural guide can track the selected source revision.

.. Historical source commits: 97c1c426

.. _whats-new-2026-09-11:

2026-09-11
----------

.. _whats-new-2026-09-11-01:

USB and VM troubleshooting
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`troubleshooting`, :doc:`getting-started/vm-tips`,
  :doc:`getting-started/prerequisites`, :doc:`user-guide/jtag-debugging` and
  :doc:`user-guide/web-tool` - Expands USB troubleshooting and
  host/virtual-machine setup guidance.

.. _whats-new-2026-09-11-02:

User build guide
~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/build` - Introduces the dedicated user build
  guide.

.. _whats-new-2026-09-11-03:

I2C SAO
~~~~~~~

* **Updated:** :doc:`user-guide/sao` and :doc:`getting-started/quick-start` -
  Improves I2C SAO documentation and related quick-start guidance.

.. Historical source commits: cee189cc, 0904edd0, a036d67c

.. _whats-new-2026-09-10:

2026-09-10
----------

.. _whats-new-2026-09-10-01:

ULX3S hardware guide
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx3s/index`,
  :doc:`hardware/ulx3s/overview-and-variants`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`hardware/ulx3s/memory`,
  :doc:`hardware/ulx3s/boot-and-flash`, :doc:`hardware/ulx3s/interfaces`,
  :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx3s/video-and-storage` and :doc:`hardware/ulx3s/sources` -
  Introduces the comprehensive ULX3S hardware guide.

.. _whats-new-2026-09-10-02:

Virtual machines
~~~~~~~~~~~~~~~~

* **Added:** :doc:`getting-started/vm-tips` - Adds virtual-machine setup
  guidance.

.. _whats-new-2026-09-10-03:

Requirements and schematics
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/prerequisites`,
  :doc:`hardware/ulx4m/sources` and :doc:`troubleshooting` - Expands system
  requirements and hardware references, including ULX4M schematics.

.. Historical source commits: 8590e3a5, ff85eda0

.. _whats-new-2026-09-06:

2026-09-06
----------

.. _whats-new-2026-09-06-01:

Browser Device Tool guide
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/web-tool` - Introduces the browser Device Tool
  guide and its integrated programming and serial workflows.

.. _whats-new-2026-09-06-02:

Release build seeds
~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/build`, :doc:`reference/board-profiles`
  and :doc:`reference/scripts` - Updates build and board-specific seed
  guidance for the release.

.. Historical source commits: da2371a1, b0b51d47

.. _whats-new-2026-09-05:

2026-09-05
----------

.. _whats-new-2026-09-05-01:

Tiny Tapeout
~~~~~~~~~~~~

* **Added:** :doc:`getting-started/tiny-tapeout-ulx3s` - Introduces the Tiny
  Tapeout FPGA workflow for ULX3S.

.. _whats-new-2026-09-05-02:

ULX4M hardware guide
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/index`, :doc:`hardware/ulx4m/index`,
  :doc:`hardware/ulx4m/overview-and-variants`,
  :doc:`hardware/ulx4m/fpga-and-clocking`, :doc:`hardware/ulx4m/memory`,
  :doc:`hardware/ulx4m/boot-and-flash`, :doc:`hardware/ulx4m/interfaces`,
  :doc:`hardware/ulx4m/pinout-and-revisions`,
  :doc:`hardware/ulx4m/video-and-storage` and :doc:`hardware/ulx4m/sources` -
  Introduces the hardware documentation section and comprehensive ULX4M
  hardware guide.

.. Historical source commits: 2989baf0, 2358e2ae

.. _whats-new-2026-09-03:

2026-09-03
----------

.. _whats-new-2026-09-03-01:

DFU bootloader
~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/bootloader` - Introduces DFU bootloader
  documentation, with programming and debugging references.

.. _whats-new-2026-09-03-02:

ULX4M DDR3
~~~~~~~~~~

* **Updated:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration`,
  :doc:`architecture/memory-map`, :doc:`reference/board-profiles` and
  :doc:`reference/timing-sweeps` - Expands the ULX4M DDR3 integration, memory
  map and board-specific reference material.

.. Historical source commits: 3292ae0c, cfa207e3

.. _whats-new-2026-09-02:

2026-09-02
----------

.. _whats-new-2026-09-02-01:

Timing sweep metrics
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/timing-sweeps` - Refines timing sweep metrics
  and the use of passing seeds.

.. Historical source commits: f87f01a4

.. _whats-new-2026-08-31:

2026-08-31
----------

.. _whats-new-2026-08-31-01:

Timing and seed sweeps
~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`reference/timing-sweeps` - Introduces timing sweep
  documentation for reproducible FPGA place-and-route experiments.

.. Historical source commits: 55f3bb61

.. _whats-new-2026-08-30:

2026-08-30
----------

.. _whats-new-2026-08-30-01:

Project overview
~~~~~~~~~~~~~~~~

* **Added:** :doc:`about/index` - Introduces the dedicated project overview.

.. _whats-new-2026-08-30-02:

ULX4M integration
~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration` and
  :doc:`reference/board-profiles` - Updates processor integration and board
  profiles for ULX4M.

.. Historical source commits: bb47a4e5

.. _whats-new-2026-08-28:

2026-08-28
----------

.. _whats-new-2026-08-28-01:

Build and programming
~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`getting-started/build`,
  :doc:`getting-started/quick-start`, :doc:`reference/board-profiles`,
  :doc:`reference/scripts` and :doc:`user-guide/web-flasher` - Synchronizes
  build, board and programming guidance with recent project changes.

.. _whats-new-2026-08-28-02:

French and Croatian localization
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Documentation:** French and Croatian localization work is recorded in
  the Git history on this date.

.. Historical source commits: 0e6cf996

.. _whats-new-2026-08-26:

2026-08-26
----------

.. _whats-new-2026-08-26-01:

Build script usage
~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`reference/scripts`, :doc:`reference/board-profiles`,
  :doc:`getting-started/build` and :doc:`user-guide/web-flasher` - Updates
  script usage and related build and programming documentation.

.. _whats-new-2026-08-26-02:

Blank display troubleshooting
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`faq` - Adds blank-display and target execution
  troubleshooting tips.

.. Historical source commits: fef116ed, e96e0a11

.. _whats-new-2026-08-22:

2026-08-22
----------

.. _whats-new-2026-08-22-01:

USB drivers and serial
~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/web-flasher`, :doc:`user-guide/web-serial`,
  :doc:`troubleshooting` and :doc:`user-guide/jtag-debugging` - Expands
  WebUSB, Web Serial, WinUSB and USB driver guidance.

.. Historical source commits: 2e88d9fc

.. _whats-new-2026-08-21:

2026-08-21
----------

.. _whats-new-2026-08-21-01:

Web FPGA programming
~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/web-flasher` and :doc:`faq` - Introduces
  browser-based USB FPGA programming documentation and the FAQ.

.. Historical source commits: 8327d060

.. _whats-new-2026-08-20:

2026-08-20
----------

.. _whats-new-2026-08-20-01:

Web Serial console
~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/web-serial` - Introduces the browser-based UART
  console documentation.

.. _whats-new-2026-08-20-02:

Video and monitor commands
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`architecture/video`, :doc:`user-guide/monitor`,
  :doc:`user-guide/doom`, :doc:`user-guide/i2cdriver` and
  :doc:`reference/commands` - Updates video, monitor and application
  documentation alongside Web Serial support.

.. Historical source commits: 04a2f615

.. _whats-new-2026-08-19:

2026-08-19
----------

.. _whats-new-2026-08-19-01:

Hazard3 architecture
~~~~~~~~~~~~~~~~~~~~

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

.. _whats-new-2026-08-17:

2026-08-17
----------

.. _whats-new-2026-08-17-01:

I2CDriver
~~~~~~~~~

* **Added:** :doc:`user-guide/i2cdriver` - Introduces I2CDriver documentation
  and interactive I2C diagnostic features.

.. _whats-new-2026-08-17-02:

I2C monitor commands
~~~~~~~~~~~~~~~~~~~~

* **Updated:** :doc:`user-guide/sao`, :doc:`user-guide/monitor`,
  :doc:`architecture/video` and :doc:`reference/commands` - Updates
  I2C-related monitor commands, SAO and video documentation.

.. _whats-new-2026-08-17-03:

Initial Read the Docs manual
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`index`, :doc:`getting-started/index`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/quick-start`,
  :doc:`getting-started/build` and :doc:`getting-started/programming` -
  Initial Read the Docs manual, with prerequisites, getting started, build and
  programming instructions.

.. _whats-new-2026-08-17-04:

System architecture
~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`architecture/index`, :doc:`architecture/system`,
  :doc:`architecture/memory-map`, :doc:`architecture/repositories` and
  :doc:`architecture/video` - Initial system architecture, memory map,
  repository and video documentation.

.. _whats-new-2026-08-17-05:

Initial user guide
~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`user-guide/index`, :doc:`user-guide/doom`,
  :doc:`user-guide/monitor`, :doc:`user-guide/jtag-debugging`,
  :doc:`user-guide/sao` and :doc:`user-guide/sd-card` - Initial user guide for
  Doom, monitor operation, JTAG debugging, SAO and SD-card support.

.. _whats-new-2026-08-17-06:

Initial reference manual
~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`reference/index`, :doc:`reference/board-profiles`,
  :doc:`reference/commands`, :doc:`reference/scripts`, :doc:`troubleshooting`
  and :doc:`contributing` - Initial board profiles, monitor commands, scripts,
  troubleshooting and contribution instructions.

.. Historical source commits: 776cac75, 8f265a41
