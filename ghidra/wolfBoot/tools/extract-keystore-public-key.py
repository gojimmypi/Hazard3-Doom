# extract-keystore-public-key.py
#
# Extract a raw public key from a single-slot wolfBoot public keystore.
#
# Copyright (C) 2026 gojimmypi
#
# This file is part of ghidra-wolfBoot.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#
# ghidra-wolfBoot is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# ghidra-wolfBoot is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

import argparse
import hashlib
import hmac
from pathlib import Path
import struct


def main():
    parser = argparse.ArgumentParser(description=(
        "Extract a raw Ed25519 public key from an ordinary 48-byte "
        "little-endian wolfBoot public keystore (not a private key)."))
    parser.add_argument("keystore", type=Path, help="public keystore.der")
    parser.add_argument("output", type=Path, help="new 32-byte public-key file")
    parser.add_argument("--expected-sha256", required=True,
                        help="expected SHA-256 of the raw public key (64 hex digits)")
    args = parser.parse_args()
    try:
        if len(args.expected_sha256) != 64:
            raise ValueError("Expected SHA-256 must contain 64 hex digits")
        expected = bytes.fromhex(args.expected_sha256)
        if len(expected) != 32:
            raise ValueError("Expected SHA-256 must contain 64 hex digits")
        if not args.keystore.is_file():
            raise ValueError("Input must be a regular public keystore file")
        # Read at most one extra byte to reject larger files and other layouts.
        with args.keystore.open("rb") as source:
            store = source.read(49)
        if len(store) != 48:
            raise ValueError("Expected one ordinary Ed25519 keystore slot (48 bytes)")
        slot, kind, _mask, size = struct.unpack_from("<4I", store)
        if (slot, kind, size) != (0, 1, 32):
            raise ValueError("Unexpected keystore slot layout")
        public = store[16:48]
        fingerprint = hashlib.sha256(public).digest()
        if not hmac.compare_digest(fingerprint, expected):
            raise ValueError("Public key does not match expected SHA-256")
        with args.output.open("xb") as destination:
            destination.write(public)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"PASS: exported 32-byte public key to {args.output}")
    print(f"Public key SHA-256: {fingerprint.hex()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
