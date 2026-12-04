/* WolfBootInspectorModelTest.java
 *
 * Exercise inspector field ranges, historical records, and sensitive-data handling.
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

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import wolfboot.format.WolfBootInspectorModel.Row;
import wolfboot.format.WolfBootInspectorModel.Tab;

/** Standalone regression. Does not require Ghidra or a display. */
public final class WolfBootInspectorModelTest {
    private static int checks;
    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
        checks++;
    }
    private static Row row(List<Row> rows, Tab tab, String name) {
        return rows.stream().filter(r -> r.tab() == tab && r.name().equals(name)).findFirst().orElseThrow();
    }
    public static void main(String[] args) throws Exception {
        Path fixture = args.length == 0 ? Path.of("src/test/fixtures/riscv32-signed.bin") : Path.of(args[0]);
        byte[] bytes = Files.readAllBytes(fixture);
        var source = new WolfBootParser.Source() {
            @Override public long length() { return bytes.length; }
            @Override public byte[] read(long offset, int size) { return Arrays.copyOfRange(bytes, (int) offset, (int) offset + size); }
        };
        var image = WolfBootParser.parse(source, 0);
        var digest = WolfBootDigestVerifier.verify(source, image);
        require(digest.status() == WolfBootDigestVerifier.Status.MATCH, "fixture digest");
        String record = digest.describe() + "\nAuthenticity: VERIFIED (Ed25519/SHA-256)";
        var rows = WolfBootInspectorModel.rows(image, record, false);
        var version = image.first(WolfBootFormat.VERSION).orElseThrow();
        var versionRow = row(rows, Tab.OVERVIEW, "Firmware version");
        require(versionRow.offset() == version.offset() + 4 && versionRow.length() == 4, "version value mapping");
        require(row(rows, Tab.OVERVIEW, "Recorded integrity").value().equals("MATCH"), "recorded integrity");
        require(row(rows, Tab.SECURITY, "Recorded authenticity").value().equals("VERIFIED"), "recorded signature");
        require(row(rows, Tab.SECURITY, "Device boot authorization").value().equals("NOT CHECKED"), "authorization boundary");
        require(!row(rows, Tab.SECURITY, "Device boot authorization").mapped(), "no authorization bytes");
        var prefix = row(rows, Tab.SECURITY, "Recorded hash input: header prefix");
        require(prefix.offset() == 0 && prefix.length() == digest.ranges().getFirst().end(), "header coverage");
        var payload = row(rows, Tab.SECURITY, "Recorded hash input: payload");
        require(payload.offset() == image.headerSize() && payload.length() == image.payloadSize(), "payload coverage");
        long end = 0;
        for (Row r : rows) {
            if (r.mapped()) require(r.offset() >= 0 && r.offset() + r.length() <= bytes.length &&
                (r.offset() >= image.headerSize() || r.offset() + r.length() <= image.headerSize()), "row bounds: " + r.name());
            if (r.tab() == Tab.HEADER) {
                require(r.offset() == end, "header gap/overlap");
                end += r.length();
            }
        }
        require(end == image.headerSize(), "header fully partitioned");
        var missing = WolfBootInspectorModel.rows(image, null, false);
        require(row(missing, Tab.SECURITY, "Recorded integrity").value().equals("UNAVAILABLE"), "missing record");
        require(row(missing, Tab.SECURITY, "Recorded authenticity").value().equals("UNAVAILABLE"), "missing signature record");
        var duplicate = WolfBootInspectorModel.rows(image, record + "\nIntegrity: MISMATCH", false);
        require(row(duplicate, Tab.SECURITY, "Recorded integrity").value().equals("UNAVAILABLE"), "ambiguous record");
        require(duplicate.stream().noneMatch(r -> r.name().startsWith("Recorded hash input")), "no ambiguous coverage");
        var malformed = WolfBootInspectorModel.rows(image, record + "\nDigest range: [0x0, 0xFFFFFFFF)", false);
        require(malformed.stream().noneMatch(r -> r.name().startsWith("Recorded hash input")), "no malformed coverage");
        var encrypted = WolfBootInspectorModel.rows(image, record + "\nDecryption: COMPLETED (AES256)\nSecret: do-not-display", true);
        require(row(encrypted, Tab.OVERVIEW, "Encryption provenance").value().contains("AES256"), "encrypted provenance");
        require(row(encrypted, Tab.SECURITY, "Sensitive data").value().contains("plaintext"), "encrypted notice");
        require(encrypted.stream().noneMatch(r -> r.value().contains("do-not-display")), "arbitrary comment not copied");
        require(row(rows, Tab.OVERVIEW, "Encryption provenance").value().contains("unknown"), "no unsupported encryption assertion");
        System.out.println("PASS: " + checks + " wolfBoot inspector model checks");
    }
}
