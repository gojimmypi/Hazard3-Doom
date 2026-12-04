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
both the covered bytes and the stored digest. Ed25519/SHA-256 signature
verification requires an explicitly supplied public key from a trusted source.
VERIFIED establishes a valid signature for the checked digest against that key;
it does not establish the key's provenance, device authorization, rollback
policy, or safety of the code. Never select a key merely because an untrusted
image advertises its digest. No key is selected by generic defaults; Ghidra 12.2
can pre-populate key paths from a local companion file. Only use companions
you trust and verify the signing key independently. Never supply a
private key; a raw 32-byte private seed cannot be distinguished by length alone.
Boot authorization remains NOT CHECKED. Verification results do not change
executable mapping permissions. Listing background colors distinguish digest
input ranges from checked digest and signature values. Green means the signature
verified against the supplied key; red means that signature verification failed
with a matching key hint and firmware digest. Neither color establishes key
provenance or device authorization. Import results refer to original file
bytes, not subsequent memory edits. Keep input and key files stable during
verification. Treat imported code as untrusted. See docs/digest-verification.md
and docs/signature-verification.md for scope and limitations.

The dockable [Security Inspector](docs/security-inspector.md) displays
original stored bytes and editable historical verification records; its
status tints do not provide new verification. Refresh is not a recheck.
The inspector itself reads no key files and exports no data. The notice
reminds users that encrypted-loader imports retain plaintext in the project.

For encrypted firmware, use a private output directory with restricted access.
The standalone tool stages decrypted bytes, verifies the supported SHA-256
manifest and any explicitly requested Ed25519 signature before exporting.
A failed digest or requested signature check prevents normal output publication.
The ciphers are not authenticated encryption; a matching digest alone does not
authenticate ciphertext or plaintext. Supply a trusted public key for authenticity.
The native encrypted loader reads the symmetric material only during import;
it does not intentionally save key bytes, IVs or key paths in program metadata
or persistent option state. Paths may be visible in dialogs, headless command
lines or OS/Ghidra diagnostics. The Java cryptographic provider and OS may retain
copies in memory, swap or crash dumps. Native import temporarily stages decrypted
bytes under the Java temporary directory, verifies before mapping, and removes
its staging directory on normal success/failure/cancellation. Export is unset
by default but can be configured by a companion file or explicit option.
Ghidra 12.2 GUI and headless imports use companion paths without a separate
approval step. Review companion files before importing, particularly export
destinations. Existing output files are not overwritten.
Use restricted ACLs for the temporary, project and optional export directories.
Staging, output, Ghidra projects, backups and crash remnants may contain sensitive plaintext.
Normal staging cleanup is not secure erasure; interrupted operations may leave
files. Never commit real keys or use public test-only material in production.
See [encrypted firmware inspection](docs/encrypted-firmware.md).
