/* CheckWolfBootImport.java
 *
 * Validate the synthetic wolfBoot fixture memory layout and payload in
 * Ghidra.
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

// Verify the synthetic fixture import; not a cryptographic verification script.
// @category wolfBoot
import ghidra.app.script.GhidraScript;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.listing.CommentType;

public class CheckWolfBootImport extends GhidraScript {
    @Override public void run() throws Exception {
        MemoryBlock manifest = currentProgram.getMemory().getBlock("wolfboot_manifest");
        MemoryBlock payload = currentProgram.getMemory().getBlock("wolfboot_payload");
        if (manifest == null || payload == null || manifest.getSize() != 256 ||
                payload.getSize() != 8 || manifest.isExecute() || !payload.isExecute() ||
                !manifest.getStart().getAddressSpace().isOverlaySpace() ||
                payload.getStart().getOffset() != 0x10000L) {
            throw new IllegalStateException("Unexpected wolfBoot memory layout");
        }
        byte[] actual = new byte[8];
        currentProgram.getMemory().getBytes(payload.getStart(), actual);
        if (!java.util.Arrays.equals(actual, new byte[] {0x13,0,0,0,0x6f,0,0,0})) {
            throw new IllegalStateException("Payload does not match fixture");
        }
        String plate = currentProgram.getListing().getComment(CommentType.PLATE, manifest.getStart());
        if (plate == null || !plate.contains("Integrity: MISMATCH (SHA-256)") ||
                !plate.contains("Authenticity: NOT CHECKED") || !plate.contains("Boot authorization: NOT CHECKED")) {
            throw new IllegalStateException("Unexpected synthetic digest metadata");
        }
        println("PASS: wolfBoot synthetic fixture layout and payload");
    }
}
