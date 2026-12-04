<!--
CHANGELOG.md

Record changes to the wolfBoot Ghidra extension.

Copyright (C) 2026 gojimmypi

This file is part of ghidra-wolfBoot.

SPDX-License-Identifier: GPL-3.0-or-later

ghidra-wolfBoot is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3 of the License, or
(at your option) any later version.

ghidra-wolfBoot is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
-->

# Changelog

## 0.1.0-dev (unreleased)

- Add a dockable wolfBoot Security Inspector with Overview, Header, Security
  and Memory tabs, bidirectional Listing navigation, first-use auto-open,
  status row tints, tooltips and wrapped sensitive-data notice. Display
  original imported bytes and editable historical verification records;
  never infer device boot authorization. Add 85 standalone model checks
  (377 total) and 16 headless snapshot cases. Windows Ghidra 12.2 validated;
  broader GUI and 12.1.3/Linux inspector validation remain pending.

- Ghidra 12.2: companion and remembered processor label defaults, headless
  label overrides, explicit effective label options in import metadata and
  full-path tooltips. Explain skipped signature verification and prevent
  invalid companion paths from silently clearing configured signing keys.
  Add real-provider option editor regressions and an independently compiled,
  OpenSSL-signed and encrypted RV32 firmware fixture (292 standalone checks).
- Windows installation status: select the latest dated archive for the
  exact Ghidra release, compare hashes, and preserve explicit archive override.

- Local rebuild helpers: shared JDK 24+ Gradle launcher native-access
  authorization (JEP 472), preserving existing JVM options and restoring the
  environment after Gradle. No change to JDK 21 or Ghidra runtime settings.

- Ghidra 12.2: optional companion public-key, symmetric key/IV and decrypted
  export paths, with portable relative paths and no persistence of key paths.
  Remove the extra approval checkbox and its import gate, restoring Ghidra
  single-column options. Standalone CLI opt-in and no-overwrite regression tests.

- Ghidra 12.2: companion and remembered format/language/compiler discovery,
  opt-in configured encrypted loader with priority above Raw Binary, and
  automatic headless selection regression tests. Keep manual fallback and
  12.1.x behavior unchanged.

- Ghidra 12.2: numeric encrypted header default, collision-safe auto cipher
  selection, registry-generated choices, image-directory key browsing, strict
  `.ghidra-wolfboot.properties` companion profiles, opt-in non-secret remembered
  settings, and shared standalone CLI configuration. Retain 12.1.x manual
  importer behavior. Add parser, option editor and version-gated headless tests.

- Adopt GPL-3.0-or-later for project-authored extension files in preparation
  for a possible upstream contribution; retain third-party licensing and add
  wolfSSL product attribution. No functional changes.

- Initial standalone plaintext manifest parser and payload inspector.
- Initial Ghidra loader and non-executable manifest annotations.
- Target Ghidra 12.1.3 using its native loader option API; 12.2 support deferred.
- Synthetic regression harness, build configuration, and testing instructions.
- Native Windows clean build and packaging; synthetic GUI import, memory map,
  disassembly and decompilation verified with Ghidra 12.1.3.
- Source organized under `ghidra/wolfBoot`; repository CI moved to
  `.github/workflows/ghidra-wolfboot.yml` and user guide added to the main docs.
- Document extension removal and clean reinstall; add a Windows rebuild helper
  that packages the extension and regenerates and compares synthetic payloads.
- Linux headless CI and native Windows import of genuine wolfBoot v2.10.0
  Ed25519/SHA-256 signed RISC-V firmware validated.
- Add a recorded upstream-signed fixture with provenance, 11 standalone
  regression checks, and headless ARM Thumb, x86-64 and big-endian PowerPC
  regression cases. All four architecture cases passed on Windows and Linux
  before the digest verification update.
- Add shared streaming SHA-256 digest verification, CLI opt-in, and import-time
  Ghidra metadata with explicit digest ranges and results. Preserve mapping
  behavior and report authenticity and boot authorization as NOT CHECKED.
  Additional hash algorithms and special image classes remain unsupported.
  Windows/WSL standalone, Windows and Linux headless, and native Windows GUI
  digest verification passed at commit a9c3119c2b8e081a221540e3fe9125b7946abe81.
- Add persistent Listing background colors for completed digest input ranges,
  with distinct MATCH/MISMATCH colors, no coloring for unsupported or failed
  calculations, a manifest legend and exact-range headless regression checks.
  Windows GUI/headless and Linux CI passed at commit
  0a03ddc6e345273b6c9c55d007060419f73f513e.
- Add shared Ed25519/SHA-256 signature verification with explicit external
  public-key selection, raw-key hint matching, CLI and Ghidra metadata, and
  independent OpenSSL signed fixture plus positive and negative tests. Boot
  authorization and digest coverage coloring semantics are unchanged.
  Windows/WSL standalone tests and native Windows Ghidra GUI/headless tests
  passed with the independent vector. Genuine upstream CLI verification passed
  after recovery of the original public key.
- Add the recovered upstream public key, 9 standalone interoperability checks,
  a fifth keyed headless import on Windows/Linux, and an optional public
  keystore extraction utility. No CI workflow change or private key required.
  All 134 standalone checks and ten headless imports passed on Windows and
  Linux at commit b05be1b3d9d6354090acbe83908dbe4fdc228c10.
- Add separate persistent Listing colors for matching stored SHA-256 digest
  values and verified/invalid Ed25519 signature values, without changing hash
  coverage colors or trust policy. Extend exact-range headless assertions and
  automate the unsupported SHA-384 no-color import in both wrappers. Ghidra
  acceptance passed at `ca0cf9f723abbc5291fc8479e1f8f33413d4942a`.

- Add explicit offline ChaCha20, AES-128-CTR and AES-256-CTR decryption of
  ordinary sign-tool packages using supplied key/IV material and header size.
  Validate exact padding, SHA-256 and optional Ed25519 authenticity before
  publishing a new signed plaintext file for Ghidra import. Add public test-only
  OpenSSL ciphertext vectors, 65 standalone checks and a decrypt/import headless
  regression. Genuine upstream encryption and updated Ghidra CI acceptance
  remain pending.

- Add milestone 7.1 native encrypted Ghidra import for ChaCha20 and AES-CTR.
  Require explicit cipher, key/IV and header size, use browsable key paths,
  preserve ciphertext provenance and share verified plaintext mapping. Add
  optional verified plaintext export, source-adapter checks and native
  positive and rejection headless imports. Ghidra acceptance pending.
