/* CheckWolfBootArchitecture.java
 *
 * Validate architecture-specific wolfBoot imports and manifest annotations.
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
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;

import ghidra.app.script.GhidraScript;
import ghidra.app.util.viewer.listingpanel.PropertyBasedBackgroundColorModel;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.CommentType;
import ghidra.program.model.mem.MemoryBlock;

public class CheckWolfBootArchitecture extends GhidraScript {
    private void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
    }

    @Override public void run() throws Exception {
        String[] args = getScriptArgs();
        require(args.length == 5 || args.length == 7 || args.length == 9,
            "Expected fixture, language, base, payload hex, first instruction length, optional authenticity and fingerprint, optional cipher and ciphertext");
        boolean signatureTest = args.length >= 7;
        boolean encryptedTest = args.length == 9;
        byte[] fixture = Files.readAllBytes(Path.of(args[0]));
        String language = args[1];
        long base = Long.decode(args[2]);
        byte[] expected = HexFormat.of().parseHex(args[3]);
        int firstLength = Integer.parseInt(args[4]);
        require(fixture.length == 256 + expected.length, "Fixture size mismatch");
        require(currentProgram.getLanguageID().toString().equals(language), "Unexpected language");

        var memory = currentProgram.getMemory();
        MemoryBlock manifest = memory.getBlock("wolfboot_manifest");
        MemoryBlock payload = memory.getBlock("wolfboot_payload");
        require(manifest != null && payload != null, "Missing wolfBoot blocks");
        require(manifest.getSize() == 256 && payload.getSize() == expected.length,
            "Unexpected memory block sizes");
        require(manifest.isRead() && !manifest.isWrite() && !manifest.isExecute() &&
            manifest.getStart().getAddressSpace().isOverlaySpace() && manifest.getStart().getOffset() == 0,
            "Unexpected manifest mapping");
        require(payload.isRead() && !payload.isWrite() && payload.isExecute() &&
            !payload.getStart().getAddressSpace().isOverlaySpace() && payload.getStart().getOffset() == base,
            "Unexpected payload mapping");
        Address entry = payload.getStart();
        require(currentProgram.getSymbolTable().isExternalEntryPoint(entry), "Missing entry point");
        byte[] actual = new byte[expected.length];
        require(memory.getBytes(entry, actual) == actual.length && Arrays.equals(actual, expected),
            "Payload bytes mismatch");
        byte[] header = new byte[256];
        require(memory.getBytes(manifest.getStart(), header) == header.length &&
            Arrays.equals(header, Arrays.copyOf(fixture, 256)), "Manifest bytes mismatch");

        var listing = currentProgram.getListing();
        Address start = manifest.getStart();
        require(("Payload length (LE32): " + expected.length).equals(
            listing.getComment(CommentType.EOL, start.addNoWrap(4))), "Payload length annotation mismatch");
        require("version 1".equals(listing.getComment(CommentType.EOL, start.addNoWrap(12))),
            "Little-endian version annotation mismatch");
        String plate = listing.getComment(CommentType.PLATE, start);
        boolean genuine = !Path.of(args[0]).getFileName().toString().endsWith("-synthetic.bin");
        boolean digestMatch = genuine && (!signatureTest || !args[5].equals("INTEGRITY_FAILED"));
        String authenticity = signatureTest && !args[5].equals("NOT CHECKED") ?
            args[5] + " (Ed25519/SHA-256)" : "NOT CHECKED";
        require(plate != null && plate.contains(digestMatch ? "Integrity: MATCH (SHA-256)" :
            "Integrity: MISMATCH (SHA-256)") && plate.contains("Authenticity: " + authenticity) &&
            plate.contains("Boot authorization: NOT CHECKED"), "Unexpected verification status");
        if (signatureTest) {
            require(plate.contains("Digest range: [0x0, 0x54)") &&
                plate.contains("Digest range: [0x100, 0x108)"), "Unexpected signature test digest ranges");
            if (args[6].equals("none")) {
                require(!plate.contains("Supplied public key SHA-256:"), "Unexpected key fingerprint");
            } else {
                require(plate.contains("Supplied public key SHA-256: " + args[6]), "Wrong public key fingerprint");
            }
            require(payload.getComment().contains("Authenticity: " + authenticity), "Payload authenticity annotation mismatch");
        }

        if (!signatureTest && language.equals("RISCV:LE:32:default")) {
            require(plate.contains("Digest range: [0x0, 0x54)") &&
                plate.contains("Digest range: [0x100, 0x108)") &&
                plate.contains("Computed digest: 7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae"),
                "Unexpected genuine digest metadata");
        }

        if (encryptedTest) {
            byte[] ciphertext = Files.readAllBytes(Path.of(args[8]));
            String ciphertextHash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(ciphertext));
            require("wolfBoot Encrypted Firmware Image".equals(currentProgram.getExecutableFormat()) &&
                ciphertextHash.equalsIgnoreCase(currentProgram.getExecutableSHA256()),
                "Encrypted source provenance mismatch");
            require(plate.contains("Decryption: COMPLETED (" + args[7] + ")") &&
                plate.contains("Ciphertext: " + ciphertext.length + " bytes; plaintext: " + fixture.length + " bytes") &&
                plate.contains("Digest ranges and mapped file bytes refer to decrypted plaintext"),
                "Missing decrypted plaintext provenance");
            var files = memory.getAllFileBytes();
            require(files.size() == 1 && files.get(0).getSize() == fixture.length,
                "Expected only decrypted signed image file bytes");
            byte[] storedFile = new byte[fixture.length];
            require(files.get(0).getOriginalBytes(0, storedFile) == storedFile.length &&
                Arrays.equals(storedFile, fixture), "Decrypted file-byte snapshot mismatch");
        }

        // Check the persistent Listing range map, not transient GUI selection state.
        // Both the fixed and optional genuine fixtures use the pinned signer layout.
        int digestOffset = genuine ? 0x54 : 0x22;
        int rgb = digestMatch ? 0xffc9d8f5 : 0xfff5d7a3;
        var colors = currentProgram.getIntRangeMap(PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME);
        require(colors != null, "Missing digest coverage colors");
        var covered = colors.getAddressSet(rgb);
        require(covered.contains(start, start.addNoWrap(digestOffset - 1)) &&
            covered.contains(entry, payload.getEnd()) &&
            covered.getNumAddresses() == digestOffset + expected.length,
            "Digest coverage address set mismatch");
        require(colors.getValue(start.addNoWrap(digestOffset)) == null &&
            colors.getValue(manifest.getEnd()) == null &&
            plate.contains(digestMatch ? "Digest coverage colors: blue (MATCH)" :
                "Digest coverage colors: amber (MISMATCH)"), "Unexpected excluded bytes or coverage legend");

        // Independent fixture offsets: value bytes only, not type/length or padding.
        long coloredCount = covered.getNumAddresses();
        var stored = colors.getAddressSet(0xffdccef3);
        require(stored.getNumAddresses() == (digestMatch ? 32 : 0), "Stored digest color size mismatch");
        if (digestMatch) {
            require(stored.contains(start.addNoWrap(0x58), start.addNoWrap(0x77)),
                "Stored digest value color range mismatch");
            coloredCount += 32;
        }
        boolean verified = signatureTest && args[5].equals("VERIFIED");
        boolean invalid = signatureTest && args[5].equals("INVALID_SIGNATURE");
        var validSignature = colors.getAddressSet(0xffc4e5cf);
        var invalidSignature = colors.getAddressSet(0xfff4c4c4);
        require(validSignature.getNumAddresses() == (verified ? 64 : 0) &&
            invalidSignature.getNumAddresses() == (invalid ? 64 : 0), "Signature color size mismatch");
        if (verified || invalid) {
            require((verified ? validSignature : invalidSignature).contains(
                start.addNoWrap(0x80), start.addNoWrap(0xbf)), "Signature value color range mismatch");
            coloredCount += 64;
        }
        require(colors.getAddressSet().getNumAddresses() == coloredCount,
            "Unexpected color outside checked ranges");
        require(plate.contains("Stored digest value color: " + (digestMatch ? "lavender (MATCH)" : "none")) &&
            plate.contains("Signature value color: " + (verified ? "green (VERIFIED)" :
                invalid ? "red (INVALID_SIGNATURE)" : "none")), "Unexpected cryptographic field legend");

        // Decode the two instructions without relying on automatic analysis.
        require(disassemble(entry), "Disassembly failed");
        var first = listing.getInstructionAt(entry);
        Address secondAddress = entry.addNoWrap(firstLength);
        var second = listing.getInstructionAt(secondAddress);
        require(first != null && first.getLength() == firstLength && second != null &&
            second.getLength() == expected.length - firstLength, "Unexpected instruction boundaries");
        require(Arrays.asList(second.getFlows()).contains(secondAddress), "Expected self-branch");
        if (encryptedTest) println("PASS: wolfBoot native encrypted import " + args[7] + " " + args[5]);
        if (signatureTest) println("PASS: wolfBoot signature import " + args[5]);
        println("PASS: wolfBoot architecture import " + language);
    }
}
