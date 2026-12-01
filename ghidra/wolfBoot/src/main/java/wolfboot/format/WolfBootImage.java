/* WolfBootImage.java
 *
 * Represent parsed wolfBoot manifests, TLVs, and diagnostic information.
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

import java.util.HexFormat;
import java.util.List;
import java.util.Optional;

/** Immutable manifest model. Offsets refer to the original file, not runtime memory. */
public record WolfBootImage(int headerSize, long payloadSize, boolean inferredHeader,
        List<Tlv> fields, List<String> warnings, int endOffset) {
    public WolfBootImage {
        fields = List.copyOf(fields);
        warnings = List.copyOf(warnings);
    }

    public record Tlv(int type, int offset, byte[] value) {
        public Tlv { value = value.clone(); }
        @Override public byte[] value() { return value.clone(); }
        public int length() { return value.length; }
        public String name() { return WolfBootFormat.tagName(type); }
        public String description() {
            if (type == WolfBootFormat.VERSION && length() == 4) {
                return "version " + WolfBootFormat.u32(value, 0);
            }
            if (type == WolfBootFormat.IMAGE_TYPE && length() == 2) {
                int imageType = WolfBootFormat.u16(value, 0);
                return String.format("0x%04X; %s; partition %d; features 0x%02X", imageType,
                    WolfBootFormat.authentication(imageType), WolfBootFormat.partition(imageType),
                    WolfBootFormat.features(imageType));
            }
            if (type == 2 && length() == 8) {
                long seconds = WolfBootFormat.u32(value, 0) |
                    (WolfBootFormat.u32(value, 4) << 32);
                return Long.toUnsignedString(seconds) + " (raw timestamp seconds)";
            }
            if (length() <= 64) {
                return HexFormat.of().formatHex(value);
            }
            return length() + " bytes (raw value preserved)";
        }
    }

    public Optional<Tlv> first(int type) {
        return fields.stream().filter(field -> field.type() == type).findFirst();
    }

    public int imageType() {
        return WolfBootFormat.u16(first(WolfBootFormat.IMAGE_TYPE).orElseThrow().value(), 0);
    }

    /** Conservative gate for executable mapping, not a boot authorization decision. */
    public boolean allowsRawCode() {
        int features = WolfBootFormat.features(imageType());
        return (features == 0 || features == 0x80) && warnings.isEmpty() &&
            fields.stream().noneMatch(f -> (f.type() >= 5 && f.type() <= 10) ||
                f.type() == 0x15 || f.type() == 0x16);
    }
}
