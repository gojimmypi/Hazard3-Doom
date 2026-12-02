/* WolfBootDigestCoverage.java
 *
 * Map digest input ranges and checked cryptographic values to Listing colors.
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
import wolfboot.format.WolfBootFormat;
import wolfboot.format.WolfBootImage;
import wolfboot.format.WolfBootSignatureVerifier;

/** Import-time results for original file bytes, not boot authorization or live memory verification. */
final class WolfBootDigestCoverage {
    private static final Color MATCH_COLOR = new Color(0xc9d8f5);
    private static final Color MISMATCH_COLOR = new Color(0xf5d7a3);
    private static final Color DIGEST_VALUE_COLOR = new Color(0xdccef3);
    private static final Color VERIFIED_SIGNATURE_COLOR = new Color(0xc4e5cf);
    private static final Color INVALID_SIGNATURE_COLOR = new Color(0xf4c4c4);

    private WolfBootDigestCoverage() { }

    static String apply(Program program, MemoryBlock header, MemoryBlock payload,
            WolfBootImage image, WolfBootDigestVerifier.Result digest,
            WolfBootSignatureVerifier.Result signature) throws IOException, AddressOverflowException,
            DuplicateNameException {
        Color color = switch (digest.status()) {
            case MATCH -> MATCH_COLOR;
            case MISMATCH -> MISMATCH_COLOR;
            case UNSUPPORTED, ERROR -> null;
        };
        if (color == null) {
            return "Digest coverage colors: none (no completed hash)" +
                "\nStored digest value color: none" +
                "\nSignature value color: none" +
                "\nOriginal import only; not a live memory check";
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

        // A successful hash comparison checks the stored value, not its TLV
        // framing. Only an actual signature verification gives a signature color.
        AddressSet digestValue = new AddressSet();
        AddressSet signatureValue = new AddressSet();
        Color signatureColor = null;
        String signatureLegend = "none";
        if (digest.status() == WolfBootDigestVerifier.Status.MATCH) {
            var field = image.first(3).orElseThrow(() -> new IOException("Missing SHA-256 field"));
            long prefixEnd = digest.ranges().getFirst().end();
            if (field.offset() != prefixEnd) throw new IOException("Digest TLV does not follow covered prefix");
            digestValue = valueRange(header, field, 32, prefixEnd);
            switch (signature.status()) {
                case VERIFIED -> {
                    signatureColor = VERIFIED_SIGNATURE_COLOR;
                    signatureLegend = "green (VERIFIED)";
                }
                case INVALID_SIGNATURE -> {
                    signatureColor = INVALID_SIGNATURE_COLOR;
                    signatureLegend = "red (INVALID_SIGNATURE)";
                }
                default -> { } // Wrong key, unchecked, unsupported or failed checks.
            }
            if (signatureColor != null) {
                var sig = image.first(WolfBootFormat.SIGNATURE).orElseThrow(
                    () -> new IOException("Missing Ed25519 signature field"));
                signatureValue = valueRange(header, sig, 64, (long) field.offset() + 4 + field.length());
            }
        }

        // This is the same persistent range map used by Ghidra's ColorizingService.
        // No PluginTool or GUI service is available during a headless import.
        String property = PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME;
        IntRangeMap map = program.getIntRangeMap(property);
        if (map == null) map = program.createIntRangeMap(property);
        map.setValue(covered, color.getRGB());
        if (!digestValue.isEmpty()) map.setValue(digestValue, DIGEST_VALUE_COLOR.getRGB());
        if (signatureColor != null) map.setValue(signatureValue, signatureColor.getRGB());
        return "Digest coverage colors: " + (digest.status() == WolfBootDigestVerifier.Status.MATCH ?
            "blue (MATCH)" : "amber (MISMATCH)") +
            "\nStored digest value color: " + (digestValue.isEmpty() ? "none" : "lavender (MATCH)") +
            "\nSignature value color: " + signatureLegend +
            "\nBlue/amber: original import-time hash input" +
            "\nField colors: checked values only, not hash input" +
            "\nColors do not establish key trust or boot authorization" +
            "\nOriginal import only; not a live memory check";
    }

    private static AddressSet valueRange(MemoryBlock header, WolfBootImage.Tlv field,
            int expectedLength, long minimumTlvOffset) throws IOException, AddressOverflowException {
        long start = (long) field.offset() + 4;
        long end = start + field.length();
        if (field.offset() < minimumTlvOffset || field.length() != expectedLength || end > header.getSize()) {
            throw new IOException("Invalid cryptographic field color range");
        }
        AddressSet value = new AddressSet();
        value.addRange(header.getStart().addNoWrap(start), header.getStart().addNoWrap(end - 1));
        return value;
    }
}
