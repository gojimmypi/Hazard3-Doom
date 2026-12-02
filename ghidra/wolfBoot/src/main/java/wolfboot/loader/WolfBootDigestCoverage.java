/* WolfBootDigestCoverage.java
 *
 * Map verified digest input ranges to persistent Listing background colors.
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

package wolfboot.loader;

import java.awt.Color;
import java.io.IOException;

import ghidra.app.util.viewer.listingpanel.PropertyBasedBackgroundColorModel;
import ghidra.program.database.IntRangeMap;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.address.AddressOverflowException;
import ghidra.program.model.listing.Program;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.util.exception.DuplicateNameException;
import wolfboot.format.WolfBootDigestVerifier;

/** Import-time coverage of original file bytes, not authentication or live memory verification. */
final class WolfBootDigestCoverage {
    private static final Color MATCH_COLOR = new Color(0xc9d8f5);
    private static final Color MISMATCH_COLOR = new Color(0xf5d7a3);

    private WolfBootDigestCoverage() { }

    static String apply(Program program, MemoryBlock header, MemoryBlock payload,
            WolfBootDigestVerifier.Result digest) throws IOException, AddressOverflowException,
            DuplicateNameException {
        Color color = switch (digest.status()) {
            case MATCH -> MATCH_COLOR;
            case MISMATCH -> MISMATCH_COLOR;
            case UNSUPPORTED, ERROR -> null;
        };
        if (color == null) {
            return "Digest coverage colors: none (no completed hash)";
        }

        // Convert half-open file ranges to inclusive Ghidra addresses. Validate all
        // ranges before writing the map. The manifest and payload are distinct spaces.
        long headerSize = header.getSize();
        long fileSize = Math.addExact(headerSize, payload.getSize());
        AddressSet covered = new AddressSet();
        long previousEnd = 0;
        for (var range : digest.ranges()) {
            long start = range.start();
            long end = range.end();
            if (start < previousEnd || end <= start || end > fileSize ||
                    (start < headerSize && end > headerSize)) {
                throw new IOException("Invalid digest coverage range");
            }
            MemoryBlock block = start < headerSize ? header : payload;
            long fileBase = block == header ? 0 : headerSize;
            covered.addRange(block.getStart().addNoWrap(start - fileBase),
                block.getStart().addNoWrap(end - fileBase - 1));
            previousEnd = end;
        }
        if (covered.isEmpty()) throw new IOException("Completed digest has no coverage ranges");

        // This is the same persistent range map used by Ghidra's ColorizingService.
        // No PluginTool or GUI service is available during a headless import.
        String property = PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME;
        IntRangeMap map = program.getIntRangeMap(property);
        if (map == null) map = program.createIntRangeMap(property);
        map.setValue(covered, color.getRGB());
        return "Digest coverage colors: " + (digest.status() == WolfBootDigestVerifier.Status.MATCH ?
            "blue (MATCH)" : "amber (MISMATCH)") +
            "\nColored bytes: original import-time hash input" +
            "\nUncolored bytes: outside digest coverage" +
            "\nColors do not establish authenticity or authorization" +
            "\nOriginal import only; not a live memory check";
    }
}
