/* WolfBootParser.java
 *
 * Parse and validate standalone plaintext wolfBoot firmware manifests.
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

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Strict standalone plaintext image parser. Never reads the payload into memory. */
public final class WolfBootParser {
    public interface Source {
        long length() throws IOException;
        byte[] read(long offset, int length) throws IOException;
    }

    public static final class FormatException extends IOException {
        private static final long serialVersionUID = 1L;
        public FormatException(String message) { super(message); }
    }

    private WolfBootParser() { }

    /** A zero header size requests inference under the standalone-file assumption. */
    public static WolfBootImage parse(Source source, int requestedHeader) throws IOException {
        long size = source.length();
        if (size < 8) {
            throw new FormatException("Truncated fixed prefix");
        }
        byte[] prefix = read(source, 0, 8);
        if (prefix[0] != 'W' || prefix[1] != 'O' || prefix[2] != 'L' || prefix[3] != 'F') {
            throw new FormatException("Missing WOLF magic");
        }
        long payload = WolfBootFormat.u32(prefix, 4);
        if (payload == 0 || payload > size - 8) {
            throw new FormatException("Invalid or truncated payload");
        }
        long candidate = size - payload;
        if (requestedHeader != 0 && requestedHeader != candidate) {
            throw new FormatException("Header plus payload must equal file size; trailers/dumps unsupported");
        }
        if (candidate < 8 || candidate > WolfBootFormat.MAX_HEADER_SIZE) {
            throw new FormatException("Header size outside local parser limits");
        }
        int header = (int) candidate;
        byte[] bytes = read(source, 0, header);
        if (!java.util.Arrays.equals(prefix, java.util.Arrays.copyOf(bytes, 8))) {
            throw new FormatException("Input changed while reading header");
        }
        List<WolfBootImage.Tlv> fields = new ArrayList<>();
        List<String> warnings = new ArrayList<>();
        Set<Integer> seen = new HashSet<>();
        int end = -1;
        int p = 8;
        while (header - p >= 4) {
            int type = WolfBootFormat.u16(bytes, p);
            if (type == 0) {
                end = p;
                p += 2;
                break;
            }
            if ((bytes[p] & 255) == 255 || (p & 1) != 0) {
                if ((bytes[p] & 255) != 255) {
                    warnings.add("Non-FF alignment byte at " + p);
                }
                p++;
                continue;
            }
            int len = WolfBootFormat.u16(bytes, p + 2);
            if (len > header - p - 4) {
                throw new FormatException("TLV crosses header boundary at " + p);
            }
            if (fields.size() >= WolfBootFormat.MAX_FIELDS) {
                throw new FormatException("Too many TLVs (local resource limit)");
            }
            if (!seen.add(type)) {
                warnings.add(String.format("Duplicate tag 0x%04X at %d; first occurrence retained for lookup", type, p));
            }
            int expected = WolfBootFormat.expectedLength(type);
            if (expected >= 0 && expected != len) {
                throw new FormatException("Unexpected length for " + WolfBootFormat.tagName(type));
            }
            fields.add(new WolfBootImage.Tlv(type, p,
                java.util.Arrays.copyOfRange(bytes, p + 4, p + 4 + len)));
            p += 4 + len;
        }
        // Require ordinary erased padding after the last field (or zero end marker).
        // This is stricter than a target lookup and helps reject incorrect inferred boundaries.
        for (; p < header; p++) {
            int b = bytes[p] & 255;
            if (b != 255 && !(end >= 0 && b == 0)) {
                throw new FormatException("Unexpected bytes after manifest at " + p);
            }
        }
        if (!seen.contains(WolfBootFormat.VERSION) || !seen.contains(WolfBootFormat.IMAGE_TYPE)) {
            throw new FormatException("Missing version or image type TLV");
        }
        int digestCount = (seen.contains(3) ? 1 : 0) + (seen.contains(0x13) ? 1 : 0) +
            (seen.contains(0x14) ? 1 : 0);
        if (digestCount != 1) {
            throw new FormatException("Expected exactly one supported digest tag");
        }
        int imageType = fields.stream().filter(f -> f.type() == WolfBootFormat.IMAGE_TYPE)
            .mapToInt(f -> WolfBootFormat.u16(f.value(), 0)).findFirst().orElseThrow();
        if ((imageType >>> 8) != 255 && fields.stream().noneMatch(f ->
                f.type() == WolfBootFormat.SIGNATURE && f.length() > 0)) {
            throw new FormatException("Signed image has no nonempty signature");
        }
        if (WolfBootFormat.authentication(imageType).startsWith("Unknown")) {
            warnings.add("Unknown authentication identifier");
        }
        return new WolfBootImage(header, payload, requestedHeader == 0, fields, warnings, end);
    }

    private static byte[] read(Source source, long offset, int length) throws IOException {
        byte[] bytes = source.read(offset, length);
        if (bytes.length != length) {
            throw new FormatException("Short read at " + offset);
        }
        return bytes;
    }
}
