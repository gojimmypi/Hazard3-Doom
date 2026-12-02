<!--
SECURITY.md

Document security limitations and vulnerability reporting guidance.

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

# Security

Treat input images as untrusted data. Report parser bounds violations and other
security issues privately to the project maintainer once a repository and private
reporting channel exist. Do not publish secrets or sensitive firmware in issues.

This extension is an inspection tool, not a boot authorization or secure boot
implementation. SHA-256 digest verification checks consistency with an untrusted
embedded value, not authenticity. Anyone able to change an image can replace
both the covered bytes and the stored digest. Signature authenticity and boot
authorization remain NOT CHECKED, including for genuine signed fixtures. Digest
results do not change executable mapping permissions. Listing background colors
record original import-time hash coverage and result only; they do not establish
trust or verify subsequent memory edits. Treat imported code as untrusted. See docs/digest-verification.md for scope and limitations.
