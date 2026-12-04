/* WolfBootInspectorModel.java
 *
 * Build read-only inspector rows from the original manifest and import record.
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

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** File-relative, architecture-independent inspector data. No keys or live verification. */
public final class WolfBootInspectorModel {
    public enum Tab { OVERVIEW, HEADER, SECURITY, MEMORY }

    /** Negative offset means there is no associated firmware byte range. */
    public record Row(Tab tab, String name, String value, long offset, long length) {
        public boolean mapped() { return offset >= 0 && length > 0; }
    }

    private static final Pattern RANGE = Pattern.compile("Digest range: \\[0x([0-9A-Fa-f]+), 0x([0-9A-Fa-f]+)\\)");
    private static final Pattern DIGEST = Pattern.compile("[0-9A-Fa-f]{64}|[0-9A-Fa-f]{96}");
    private WolfBootInspectorModel() { }

    /**
     * The plate comment is an editable historical record, not a security proof.
     * Accept only known status/value formats. Do not copy arbitrary comment text.
     */
    public static List<Row> rows(WolfBootImage image, String plate, boolean encrypted) {
        List<Row> rows = new ArrayList<>();
        var version = image.first(WolfBootFormat.VERSION).orElseThrow();
        var type = image.first(WolfBootFormat.IMAGE_TYPE).orElseThrow();
        var digest = image.fields().stream().filter(f -> f.type() == 3 || f.type() == 0x13 ||
            f.type() == 0x14).findFirst().orElseThrow();
        var signature = image.first(WolfBootFormat.SIGNATURE).orElse(null);
        var key = image.first(0x10).orElse(null);
        String algorithm = switch (digest.type()) {
            case 3 -> "SHA-256";
            case 0x13 -> "SHA3-384";
            case 0x14 -> "SHA-384";
            default -> throw new IllegalArgumentException("Unsupported digest tag");
        };
        String integrity = status(plate, "Integrity: ", "MATCH", "MISMATCH", "UNSUPPORTED", "ERROR");
        String authenticity = status(plate, "Authenticity: ", "NOT CHECKED", "VERIFIED",
            "KEY_MISMATCH", "INVALID_SIGNATURE", "INTEGRITY_FAILED", "UNSUPPORTED", "ERROR");
        String encryption = encrypted ? "Decrypted import (plaintext stored)" : "Plaintext import; prior encryption unknown";
        if (encrypted) {
            String mode = uniqueLine(plate, "Decryption: COMPLETED (");
            if (mode != null && mode.matches("[A-Za-z0-9_-]{1,32}\\)")) {
                encryption = "Decrypted import: " + mode.substring(0, mode.length() - 1);
            }
        }
        field(rows, Tab.OVERVIEW, "Firmware version", Long.toString(WolfBootFormat.u32(version.value(), 0)), version);
        rows.add(new Row(Tab.OVERVIEW, "Header size", image.headerSize() + " bytes", 0, image.headerSize()));
        rows.add(new Row(Tab.OVERVIEW, "Payload size", image.payloadSize() + " bytes", 4, 4));
        field(rows, Tab.OVERVIEW, "Partition ID", Integer.toString(WolfBootFormat.partition(image.imageType())), type);
        field(rows, Tab.OVERVIEW, "Signature algorithm (declared)", WolfBootFormat.authentication(image.imageType()), type);
        field(rows, Tab.OVERVIEW, "Digest algorithm (declared)", algorithm, digest);
        info(rows, Tab.OVERVIEW, "Encryption provenance", encryption);
        field(rows, Tab.OVERVIEW, "Recorded integrity", integrity, digest);
        field(rows, Tab.OVERVIEW, "Recorded authenticity", authenticity, signature);
        info(rows, Tab.OVERVIEW, "Device boot authorization", "NOT CHECKED");
        info(rows, Tab.OVERVIEW, "Parser warnings", Integer.toString(image.warnings().size()));

        rows.add(new Row(Tab.HEADER, "Magic", "WOLF", 0, 4));
        rows.add(new Row(Tab.HEADER, "Payload length (LE32)", Long.toString(image.payloadSize()), 4, 4));
        int cursor = 8;
        for (var f : image.fields()) {
            if (f.offset() > cursor) rows.add(new Row(Tab.HEADER, "Padding/alignment", "", cursor, f.offset() - cursor));
            rows.add(new Row(Tab.HEADER, f.name() + " type (LE16)", String.format("0x%04X", f.type()), f.offset(), 2));
            rows.add(new Row(Tab.HEADER, f.name() + " length (LE16)", Integer.toString(f.length()), f.offset() + 2L, 2));
            if (f.length() > 0) {
                // Do not display arbitrary TLV contents in the inspector.
                String value = switch (f.type()) {
                    case 1, 2, 4 -> f.description();
                    default -> f.length() + " bytes (navigate to inspect)";
                };
                field(rows, Tab.HEADER, f.name() + " value", value, f);
            }
            cursor = f.offset() + 4 + f.length();
        }
        if (image.endOffset() >= 0) {
            if (image.endOffset() > cursor) rows.add(new Row(Tab.HEADER, "Padding/alignment", "", cursor, image.endOffset() - cursor));
            rows.add(new Row(Tab.HEADER, "HDR_END", "End marker", image.endOffset(), 2));
            cursor = image.endOffset() + 2;
        }
        if (cursor < image.headerSize()) rows.add(new Row(Tab.HEADER, "Trailing padding", "", cursor, image.headerSize() - cursor));

        field(rows, Tab.SECURITY, "Recorded integrity", integrity, digest);
        field(rows, Tab.SECURITY, "Recorded authenticity", authenticity, signature);
        info(rows, Tab.SECURITY, "Device boot authorization", "NOT CHECKED");
        info(rows, Tab.SECURITY, "Evidence scope", "Editable import record; original bytes, not current memory");
        info(rows, Tab.SECURITY, "Trust", "MATCH is not authenticity; supplied key trust is not established");
        field(rows, Tab.SECURITY, "Embedded digest", digest.description(), digest);
        String computed = uniqueLine(plate, "Computed digest: ");
        if (computed != null && DIGEST.matcher(computed).matches()) info(rows, Tab.SECURITY, "Recorded computed digest", computed);
        if (key != null) field(rows, Tab.SECURITY, "Embedded public-key digest", key.length() + " bytes", key);
        String keyDigest = uniqueLine(plate, "Supplied public key SHA-256: ");
        if (keyDigest != null && keyDigest.matches("[0-9A-Fa-f]{64}")) info(rows, Tab.SECURITY, "Recorded supplied public-key SHA-256", keyDigest);
        if (signature != null) field(rows, Tab.SECURITY, "Signature bytes", signature.length() + " bytes", signature);
        addRanges(rows, image, digest, plate, integrity);
        info(rows, Tab.SECURITY, "Encryption provenance", encryption);
        if (encrypted) info(rows, Tab.SECURITY, "Sensitive data", "Ghidra stores decrypted plaintext even without export");
        for (String warning : image.warnings()) info(rows, Tab.SECURITY, "Parser warning", warning);

        rows.add(new Row(Tab.MEMORY, "Manifest (file offsets)", image.headerSize() + " bytes", 0, image.headerSize()));
        rows.add(new Row(Tab.MEMORY, "Payload (runtime mapping)", image.payloadSize() + " bytes", image.headerSize(), image.payloadSize()));
        return List.copyOf(rows);
    }

    private static void field(List<Row> rows, Tab tab, String name, String value, WolfBootImage.Tlv f) {
        if (f == null || f.length() == 0) info(rows, tab, name, value);
        else rows.add(new Row(tab, name, value, f.offset() + 4L, f.length()));
    }

    private static void info(List<Row> rows, Tab tab, String name, String value) {
        rows.add(new Row(tab, name, value, -1, 0));
    }

    private static String uniqueLine(String plate, String prefix) {
        if (plate == null || plate.length() > 65536) return null;
        String found = null;
        for (String line : plate.split("\\R")) {
            if (line.startsWith(prefix)) {
                if (found != null) return null;
                found = line.substring(prefix.length());
            }
        }
        return found;
    }

    private static String status(String plate, String prefix, String... allowed) {
        String recorded = uniqueLine(plate, prefix);
        if (recorded != null) {
            for (String s : allowed) {
                if (recorded.equals(s) || recorded.matches(Pattern.quote(s) + " \\([A-Za-z0-9/-]{1,32}\\)")) return s;
            }
        }
        return "UNAVAILABLE";
    }

    private static void addRanges(List<Row> rows, WolfBootImage image, WolfBootImage.Tlv digest,
            String plate, String integrity) {
        if (plate == null || plate.length() > 65536 ||
                !(integrity.equals("MATCH") || integrity.equals("MISMATCH"))) return;
        List<long[]> ranges = new ArrayList<>();
        for (String line : plate.split("\\R")) {
            if (!line.startsWith("Digest range: ")) continue;
            var m = RANGE.matcher(line);
            if (!m.matches() || ranges.size() == 2) return;
            try {
                ranges.add(new long[] {Long.parseLong(m.group(1), 16), Long.parseLong(m.group(2), 16)});
            } catch (NumberFormatException e) { return; }
        }
        long header = image.headerSize();
        // Only the existing verifier's ordinary two-range coverage is supported.
        if (digest.type() != 3 || ranges.size() != 2 ||
                ranges.get(0)[0] != 0 || ranges.get(0)[1] != digest.offset() ||
                ranges.get(1)[0] != header || ranges.get(1)[1] != header + image.payloadSize()) return;
        rows.add(new Row(Tab.SECURITY, "Recorded hash input: header prefix", "Excludes digest TLV and later header bytes", 0, digest.offset()));
        rows.add(new Row(Tab.SECURITY, "Recorded hash input: payload", "Entire original payload", header, image.payloadSize()));
    }
}
