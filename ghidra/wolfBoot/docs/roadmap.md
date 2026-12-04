<!--
roadmap.md

Describe planned extension development milestones and scope.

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

# Roadmap

1. Initial standalone parser, CLI, Ghidra loader and documentation (current source).
2. Compile and package against pinned Ghidra 12.1.3; native Windows GUI import,
   overlay, address mapping and disassembly of the synthetic fixture passed.
   Native Windows headless import and Linux headless CI passed. Additional
   architecture regression cases passed in native Windows and Linux CI
   at the December 1, 2026 baseline. Native Windows Ghidra 12.2 support
   was subsequently added and validated with JDK 25.
3. Genuine Ed25519/SHA-256 signed RISC-V firmware generated with pinned
   wolfBoot v2.10.0 keytools: parser, extraction and native Windows Ghidra
   import passed. Expand upstream-generated fixtures for other algorithms,
   large headers, custom TLVs and special image types. See item 6 for signature
   verification.
4. Publish v0.1.0 only after the above acceptance tests pass.
5. Implement SHA-256 digest consistency checking using existing Java APIs
   (validated on Windows and Linux at commit
   `a9c3119c2b8e081a221540e3fe9125b7946abe81`). Digest ranges are not
   authenticated ranges. Digest coverage coloring passed Windows GUI/headless
   and Linux CI at commit `0a03ddc6e345273b6c9c55d007060419f73f513e`.
   Additional hash algorithms remain deferred.
6. Implement Ed25519/SHA-256 signature verification with an explicit trusted
   public-key input, shared CLI/loader verification and negative regression
   cases. Standalone tests pass with independent OpenSSL and genuine upstream
   vectors. Windows Ghidra GUI/headless tests passed for the OpenSSL vector;
   the recovered upstream key is included in the expanded headless suite.
   All 134 standalone checks and ten headless imports passed on Windows and
   Linux at commit `b05be1b3d9d6354090acbe83908dbe4fdc228c10`.
   Milestone 6.1 value-only digest and signature coloring passed native Windows
   GUI/headless and Linux CI at `ca0cf9f723abbc5291fc8479e1f8f33413d4942a` (134 checks, eleven imports).
   Other conventional and post-quantum algorithms and upstream library-mode
   comparison remain future work.
7. Implement explicit offline decryption of ordinary complete encrypted update
   packages (ChaCha20, AES-128-CTR and AES-256-CTR), followed by verification and
   import of a new signed plaintext image. Independent OpenSSL ciphertext
   vectors, Windows/WSL standalone tests, Windows GUI import of recovered plaintext
   and twelve Windows headless imports pass; genuine upstream encryption output
   and expanded Linux CI acceptance remain pending.
   Milestone 7.1 adds native, explicitly selected encrypted import, browsable
   key files, optional plaintext export, provenance and fail-closed verification.
   Native Windows Ghidra imports passed; expanded CI and genuine upstream
   encryption interoperability remain to be confirmed. Ghidra 12.2 supports
   explicitly configured companion-driven selection, not arbitrary ciphertext
   detection. Hardware-specific encrypted partitions are outside scope.
8. Extend to flash dumps, partition trailers, nested formats, delta reconstruction,
   compression and optional board profiles. Keep all board examples independent.

9. Dockable [wolfBoot Security Inspector](security-inspector.md): implemented.
   Windows Ghidra 12.2 build, 377 standalone checks, 16 headless snapshot
   cases and signed Blinky GUI demonstration passed on December 3, 2026.
   Complete GUI acceptance (including encrypted notice, program switching,
   reopen and theme behavior), Ghidra 12.1.3 and Linux validation remain open.
   Live verification and device authorization are outside the current scope.

Publication remains a separate release decision.
