/* WolfBootFormat.java
 *
 * Define wolfBoot image format identifiers and parser resource limits.
 *
 * Copyright (C) 2026 gojimmypi
 *
 * This file is part of ghidra-wolfBoot.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * ghidra-wolfBoot is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 3 of the License, or
 * (at your option) any later version.
 *
 * ghidra-wolfBoot is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 */

package wolfboot.format;

import java.util.Map;

/** On-disk identifiers, independent of the payload processor. Baseline: wolfBoot v2.10.0. */
public final class WolfBootFormat {
    public static final int PREFIX_SIZE = 8;
    // Local resource limits, not wolfBoot format limits.
    public static final int MAX_HEADER_SIZE = 1024 * 1024;
    public static final int MAX_FIELDS = 16384;
    public static final int VERSION = 1;
    public static final int IMAGE_TYPE = 4;
    public static final int SIGNATURE = 0x20;
    private static final Map<Integer, String> TAGS = Map.ofEntries(
        Map.entry(1, "HDR_VERSION"), Map.entry(2, "HDR_TIMESTAMP"),
        Map.entry(3, "HDR_SHA256"), Map.entry(4, "HDR_IMG_TYPE"),
        Map.entry(5, "HDR_IMG_DELTA_BASE"), Map.entry(6, "HDR_IMG_DELTA_SIZE"),
        Map.entry(7, "HDR_IMG_DELTA_BASE_HASH"), Map.entry(0x10, "HDR_PUBKEY"),
        Map.entry(0x11, "HDR_SECONDARY_CIPHER"), Map.entry(0x12, "HDR_SECONDARY_PUBKEY"),
        Map.entry(0x13, "HDR_SHA3_384"), Map.entry(0x14, "HDR_SHA384"),
        Map.entry(0x15, "HDR_IMG_DELTA_INVERSE"), Map.entry(0x16, "HDR_IMG_DELTA_INVERSE_SIZE"),
        Map.entry(0x20, "HDR_SIGNATURE"), Map.entry(0x21, "HDR_POLICY_SIGNATURE"),
        Map.entry(0x22, "HDR_SECONDARY_SIGNATURE"), Map.entry(0x23, "HDR_CERT_CHAIN"),
        Map.entry(0x34, "HDR_CMDLINE"), Map.entry(0x35, "HDR_DEVICE_TREE_DIGEST"));
    private static final Map<Integer, String> AUTH = Map.ofEntries(
        Map.entry(1, "Ed25519"), Map.entry(2, "ECDSA P-256"), Map.entry(3, "RSA-2048"),
        Map.entry(4, "RSA-4096"), Map.entry(5, "Ed448"), Map.entry(6, "ECDSA P-384"),
        Map.entry(7, "ECDSA P-521"), Map.entry(8, "RSA-3072"), Map.entry(9, "LMS"),
        Map.entry(10, "XMSS"), Map.entry(11, "ML-DSA"), Map.entry(12, "RSA-PSS-2048"),
        Map.entry(13, "RSA-PSS-3072"), Map.entry(14, "RSA-PSS-4096"), Map.entry(255, "Unsigned"));

    private WolfBootFormat() { }

    public static int u16(byte[] bytes, int offset) {
        return (bytes[offset] & 255) | ((bytes[offset + 1] & 255) << 8);
    }

    public static long u32(byte[] bytes, int offset) {
        return u16(bytes, offset) | ((long) u16(bytes, offset + 2) << 16);
    }

    public static String tagName(int tag) {
        return TAGS.getOrDefault(tag, String.format("UNKNOWN_0x%04X", tag));
    }

    public static boolean knownTag(int tag) { return TAGS.containsKey(tag); }
    public static String authentication(int imageType) {
        return AUTH.getOrDefault(imageType >>> 8, "Unknown authentication");
    }
    public static int partition(int imageType) { return imageType & 15; }
    public static int features(int imageType) { return imageType & 0xf0; }
    public static boolean delta(int imageType) { return features(imageType) == 0xd0; }
    public static int expectedLength(int tag) {
        return switch (tag) {
            case 1, 5, 6, 0x15, 0x16 -> 4;
            case 2 -> 8;
            case 4 -> 2;
            case 3 -> 32;
            case 0x13, 0x14 -> 48;
            default -> -1;
        };
    }
}
