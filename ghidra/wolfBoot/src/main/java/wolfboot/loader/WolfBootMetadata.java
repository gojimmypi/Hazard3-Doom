/* WolfBootMetadata.java
 *
 * Annotate wolfBoot manifest fields in Ghidra without target-endian
 * assumptions.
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

import ghidra.program.model.address.Address;
import ghidra.program.model.data.ArrayDataType;
import ghidra.program.model.data.ByteDataType;
import ghidra.program.model.listing.CommentType;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.listing.Program;
import ghidra.util.task.TaskMonitor;
import wolfboot.format.WolfBootDigestVerifier;
import wolfboot.format.WolfBootImage;
import wolfboot.format.WolfBootSignatureVerifier;

/** Manifest annotations deliberately use bytes, not target-native-endian integers. */
final class WolfBootMetadata {
    private WolfBootMetadata() { }

    static void annotate(Program program, Address start, WolfBootImage image,
            WolfBootDigestVerifier.Result digest, WolfBootSignatureVerifier.Result signature,
            String coverage, TaskMonitor monitor)
            throws Exception {
        Listing listing = program.getListing();
        annotateField(listing, start, 0, 4, "wolfBoot magic: WOLF");
        annotateField(listing, start, 4, 4, "Payload length (LE32): " + image.payloadSize());
        listing.setComment(start, CommentType.PLATE, "wolfBoot manifest (file offsets)\nHeader size: " +
            image.headerSize() + (image.inferredHeader() ? " (inferred)" : " (explicit)") +
            "\n" + digest.describe() + "\n" + signature.describe() + "\nBoot authorization: NOT CHECKED" +
            "\n" + coverage);
        for (WolfBootImage.Tlv field : image.fields()) {
            monitor.checkCancelled();
            annotateField(listing, start, field.offset(), 2,
                String.format("%s (LE16 0x%04X)", field.name(), field.type()));
            annotateField(listing, start, field.offset() + 2, 2,
                "Value length (LE16): " + field.length());
            if (field.length() != 0) {
                annotateField(listing, start, field.offset() + 4, field.length(), field.description());
            }
        }
        if (image.endOffset() >= 0) {
            annotateField(listing, start, image.endOffset(), 2, "HDR_END");
        }
    }

    private static void annotateField(Listing listing, Address start, int offset, int count,
            String comment) throws Exception {
        Address address = start.addNoWrap(offset);
        listing.createData(address, new ArrayDataType(ByteDataType.dataType, count, 1));
        listing.setComment(address, CommentType.EOL, comment);
    }
}
