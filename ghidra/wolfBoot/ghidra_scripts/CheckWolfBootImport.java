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
import ghidra.app.util.viewer.listingpanel.PropertyBasedBackgroundColorModel;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.listing.CommentType;

public class CheckWolfBootImport extends GhidraScript {
    @Override public void run() throws Exception {
        String[] args = getScriptArgs();
        boolean unsupported = args.length == 1 && args[0].equals("unsupported");
        if (args.length != 0 && !unsupported) throw new IllegalArgumentException("Unexpected script arguments");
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
        if (plate == null || !plate.contains(unsupported ? "Integrity: UNSUPPORTED (SHA-384)" : "Integrity: MISMATCH (SHA-256)") ||
                !plate.contains("Authenticity: NOT CHECKED") || !plate.contains("Boot authorization: NOT CHECKED")) {
            throw new IllegalStateException("Unexpected synthetic digest metadata");
        }
        if (!plate.contains("Stored digest value color: none") ||
                !plate.contains("Signature value color: none")) {
            throw new IllegalStateException("Unexpected cryptographic field legend");
        }
        var colors = currentProgram.getIntRangeMap(PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME);
        if (unsupported) {
            if ((colors != null && !colors.getAddressSet().isEmpty()) ||
                    !plate.contains("Digest coverage colors: none (no completed hash)")) {
                throw new IllegalStateException("Unsupported digest must not have coverage colors");
            }
            println("PASS: wolfBoot unsupported digest has no coverage colors");
            return;
        }
        int rgb = 0xfff5d7a3;
        if (colors == null) throw new IllegalStateException("Missing digest coverage colors");
        var covered = colors.getAddressSet(rgb);
        if (!covered.contains(manifest.getStart(), manifest.getStart().addNoWrap(0x21)) ||
                !covered.contains(payload.getStart(), payload.getEnd()) ||
                covered.getNumAddresses() != 0x22 + 8 ||
                colors.getAddressSet().getNumAddresses() != covered.getNumAddresses() ||
                colors.getValue(manifest.getStart().addNoWrap(0x22)) != null ||
                !plate.contains("Digest coverage colors: amber (MISMATCH)")) {
            throw new IllegalStateException("Unexpected synthetic digest coverage colors");
        }
        println("PASS: wolfBoot synthetic fixture layout and payload");
    }
}
