What's New
==========

Follow significant additions and updates to the Hazard3-Doom documentation.
The most recent entries appear first. Each entry links to the relevant page
in the selected documentation version. This is a documentation activity log,
not a list of software releases.

2026-12-04
----------

* **Added:** :doc:`walkthroughs/renode` - Hardware-free RISC-V instruction,
  CPU and virtual GPIO exercises, installation, deterministic builds, regression
  reports and CI; corresponding glossary entries in all three languages.

* **Updated:** :doc:`index` - Light, Dark and System appearance controls,
  localized copy-code buttons, and presentation regression tests.

2026-12-03
----------

* **Added:** :doc:`user-guide/ghidra-wolfboot-inspector` - Dockable security
  inspector, four tabs, bidirectional navigation, row status colors, security
  notice and 85 model/16 headless snapshot checks.
* **Added:** :doc:`user-guide/ghidra-wolfboot-import` - Companion configuration,
  automatic cipher selection, remembered settings, file paths, processor labels,
  explicit CLI alternatives and signed Hazard3 blinky analysis.
* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Shared rebuild defaults,
  Gradle native access, archive hash checks and regression instructions.
* **Updated:** :doc:`walkthroughs/wolfboot-blinky` - Signed-image analysis exercise.

2026-12-02
----------

* **Updated:** :doc:`user-guide/ghidra-wolfboot` and :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 and 12.2/JDK 25 on Windows; separate build
  archives, API adapters, program database compatibility, explicit JDK
  selection, and the two-version GitHub Actions test matrix.
* **Updated:** :doc:`user-guide/ghidra` - Ghidra downloads, Windows and
  Linux/WSL installation, JDK 21 and 25 selection, side-by-side installations
  and troubleshooting; linked from the wolfBoot guide.
* **Added:** :doc:`glossary` - Terminology reference and automatic first-
  occurrence glossary links with local hover and keyboard previews.
* **Updated:** :doc:`user-guide/ghidra-wolfboot` - Adds direct encrypted
  firmware import in Ghidra, explicit cipher selection, key-file Browse
  controls, optional verified plaintext export, ciphertext provenance,
  and expanded regression and sensitive-data handling instructions.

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
