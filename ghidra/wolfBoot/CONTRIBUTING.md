<!--
CONTRIBUTING.md

Document contribution and validation requirements for the extension.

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

# Contributing

Use small, reviewable changes, preserve upstream format semantics, and include
regression tests. Keep `wolfboot.format` independent of Ghidra. Identify the exact
upstream revision and distinguish synthetic fixtures from upstream-generated
fixtures. Never commit signing secrets or production firmware. Use LF line endings
and UTF-8 without BOM. For executable Bash scripts, preserve Git mode 100755;
`gradlew` and `tools/test-parser.sh` are executable. From the Hazard3-Doom
repository root, use `git update-index --chmod=+x ghidra/wolfBoot/gradlew ghidra/wolfBoot/tools/test-parser.sh`
if necessary after staging files extracted from a ZIP. Run the parser tests
from `ghidra/wolfBoot`. Run ShellCheck and the parser tests before
submitting changes. Do not claim compatibility without testing it.
