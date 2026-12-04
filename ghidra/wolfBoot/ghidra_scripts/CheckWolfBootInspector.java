/* CheckWolfBootInspector.java
 *
 * Verify read-only inspector mapping in an imported Ghidra program.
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

// @category wolfBoot
import ghidra.app.script.GhidraScript;
import wolfboot.format.WolfBootInspectorModel.Row;
import ghidra.program.model.address.AddressRange;
import wolfboot.format.WolfBootInspectorModel.Tab;
import wolfboot.inspector.WolfBootInspectorSnapshot;

public class CheckWolfBootInspector extends GhidraScript {
    @Override public void run() throws Exception {
        String[] args = getScriptArgs();
        require(args.length == 0 || args.length == 3,
            "Expected optional integrity, authenticity and encryption provenance (plaintext/encrypted)");
        if (!WolfBootInspectorSnapshot.supports(currentProgram)) {
            require(args.length == 0, "Expected a wolfBoot import");
            println("PASS: inspector ignores non-wolfBoot programs");
            return;
        }
        var snapshot = WolfBootInspectorSnapshot.read(currentProgram);
        require(snapshot.mappingStillValid(currentProgram), "snapshot mapping invalid");
        require(!snapshot.rows().isEmpty(), "empty inspector snapshot");
        for (Tab tab : Tab.values()) {
            require(snapshot.rows().stream().anyMatch(r -> r.tab() == tab), "missing tab: " + tab);
        }
        if (args.length == 3) {
            require(args[2].equals("plaintext") || args[2].equals("encrypted"), "invalid provenance argument");
            require(snapshot.encrypted() == args[2].equals("encrypted"), "incorrect encryption provenance");
            for (Tab tab : new Tab[] {Tab.OVERVIEW, Tab.SECURITY}) {
                checkValue(snapshot, tab, "Recorded integrity", args[0]);
                checkValue(snapshot, tab, "Recorded authenticity", args[1]);
            }
        }
        for (var row : snapshot.rows()) {
            AddressRange range = snapshot.range(row);
            if (!row.mapped()) { require(range == null, "unmapped row has address"); continue; }
            require(range != null, "missing address range: " + row.name());
            var header = row.offset() < snapshot.headerSize();
            var block = currentProgram.getMemory().getBlock(header ? "wolfboot_manifest" : "wolfboot_payload");
            long relative = row.offset() - (header ? 0 : snapshot.headerSize());
            require(range.getMinAddress().equals(block.getStart().addNoWrap(relative)), "incorrect start");
            require(range.getMaxAddress().equals(block.getStart().addNoWrap(relative + row.length() - 1)), "incorrect end");
            require(block.contains(range.getMinAddress()) && block.contains(range.getMaxAddress()), "cross-block range");
        }
        require(snapshot.rows().stream().anyMatch(r -> r.tab() == Tab.SECURITY && r.name().equals("Device boot authorization") &&
            r.value().equals("NOT CHECKED") && !r.mapped()), "boot authorization boundary");
        if (snapshot.encrypted()) require(snapshot.rows().stream().anyMatch(r -> r.name().equals("Sensitive data")), "missing decrypted warning");
        println("PASS: wolfBoot inspector snapshot, security metadata and address mappings");
    }
    private static void checkValue(WolfBootInspectorSnapshot snapshot, Tab tab, String name, String expected) {
        var matches = snapshot.rows().stream().filter(r -> r.tab() == tab && r.name().equals(name)).toList();
        require(matches.size() == 1, "missing or duplicate " + tab + ": " + name);
        Row row = matches.getFirst();
        require(row.value().equals(expected), tab + ": " + name + ": expected " + expected + ", got " + row.value());
    }
    private static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
    }
}
