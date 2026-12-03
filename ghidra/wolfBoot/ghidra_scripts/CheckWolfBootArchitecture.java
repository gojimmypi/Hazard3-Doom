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
        if (args.length == 7 && args[0].equals("compiled")) {
            checkCompiled(Path.of(args[1]), Path.of(args[2]), Path.of(args[3]), Path.of(args[4]), args[5], args[6]);
            return;
        }
        if (args.length == 3 && args[0].equals("discovery")) {
            checkDiscovery(Path.of(args[1]), Path.of(args[2]));
            return;
        }
        require(args.length == 5 || args.length == 7 || args.length == 9 || args.length == 10,
            "Expected fixture, language, base, payload hex, first instruction length, optional authenticity and fingerprint, optional cipher and ciphertext");
        boolean signatureTest = args.length >= 7;
        boolean encryptedTest = args.length >= 9;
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
            String format = currentProgram.getExecutableFormat();
            String expectedFormat = args.length == 10 ? "wolfBoot Encrypted Firmware Image (configured)" : "wolfBoot Encrypted Firmware Image";
            require(expectedFormat.equals(format) &&
                ciphertextHash.equalsIgnoreCase(currentProgram.getExecutableSHA256()),
                "Encrypted source provenance mismatch");
            if (args.length == 10) require(args[9].equals(currentProgram.getCompilerSpec().getCompilerSpecID().toString()), "Unexpected discovered compiler");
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

    // Use the same ordered LoaderMap that drives the initial GUI dialog.
    // The one-argument LoaderService overload exists on both supported releases.
    @SuppressWarnings("removal")
    private void checkDiscovery(Path encryptedFixture, Path clearedImage) throws Exception {
        require(currentProgram.getCompilerSpec().getCompilerSpecID().toString().equals("gcc"),
            "Unexpected discovered plaintext compiler");
        require(currentProgram.getExecutableFormat().equals("wolfBoot Firmware Image"),
            "Unexpected discovered plaintext format");
        checkCompanionEditors(encryptedFixture);
        Path directory = Files.createTempDirectory(clearedImage.getParent(), "discovery-");
        Path image = directory.resolve("ciphertext.bin");
        Path profile = image.resolveSibling(image.getFileName() + ".ghidra-wolfboot.properties");
        String valid = "format=encrypted\nlanguage=RISCV:LE:32:default\ncompiler=gcc\n";
        try {
            Files.copy(encryptedFixture, image);
            checkDiscoveryMap(image, false, false);
            checkDiscoveryMap(clearedImage, false, false); // remember=false removed discovery index
            for (String invalid : java.util.List.of(
                    "headerSize=256\n", valid.replace("encrypted", "plaintext"),
                    valid.replace("encrypted", "invalid"), valid.replace("RISCV:LE:32:default", "invalid"),
                    valid.replace("compiler=gcc", "compiler=invalid"), valid + "unknown=1\n")) {
                Files.writeString(profile, invalid);
                checkDiscoveryMap(image, false, false);
            }
            Files.writeString(profile, valid + "applyProcessorLabels=true\nanchorProcessorLabels=false\n");
            checkDiscoveryMap(image, true, true);
            try (var provider = new ghidra.app.util.bin.FileByteProvider(image.toFile(), null, java.nio.file.AccessMode.READ)) {
                var map = ghidra.app.util.opinion.LoaderService.getAllSupportedLoadSpecs(provider);
                var loader = map.firstKey();
                var spec = map.get(loader).stream().filter(ghidra.app.util.opinion.LoadSpec::isPreferred).findFirst().orElseThrow();
                var options = loader.getDefaultOptions(provider, spec, null, false, false);
                var apply = options.stream().filter(o -> o.getName().equals("Apply Processor Defined Labels")).findFirst().orElseThrow();
                var anchor = options.stream().filter(o -> o.getName().equals("Anchor Processor Defined Labels")).findFirst().orElseThrow();
                require(Boolean.TRUE.equals(apply.getValue()) && Boolean.FALSE.equals(anchor.getValue()), "Companion label options not applied");
                require("-loader-applyLabels".equals(apply.getArg()) && "-loader-anchorLabels".equals(anchor.getArg()) &&
                    apply.copy().parseAndSetValueByType("false", null) && anchor.copy().parseAndSetValueByType("true", null),
                    "Processor label CLI override rejected");
            }
            Files.writeString(profile, "format=encrypted\n");
            checkDiscoveryMap(image, true, false);
            Files.writeString(profile, valid);
            byte[] fakeElf = new byte[272];
            fakeElf[0] = 0x7f; fakeElf[1] = 'E'; fakeElf[2] = 'L'; fakeElf[3] = 'F';
            Files.write(image, fakeElf);
            checkDiscoveryMap(image, false, false);
        } finally {
            Files.deleteIfExists(profile);
            Files.deleteIfExists(image);
            Files.deleteIfExists(directory);
        }
        println("PASS: wolfBoot configured loader discovery, fallback and manual override");
    }

    private void checkCompiled(Path signed, Path raw, Path encrypted, Path publicKey, String apply, String anchor) throws Exception {
        byte[] fixture = Files.readAllBytes(signed);
        byte[] expected = Files.readAllBytes(raw);
        require(fixture.length == 256 + expected.length && expected.length >= 256,
            "Unexpected compiled image size");
        require(Arrays.equals(Arrays.copyOfRange(fixture, 256, fixture.length), expected), "Fixture payload mismatch");
        var memory = currentProgram.getMemory();
        var payload = memory.getBlock("wolfboot_payload");
        var manifest = memory.getBlock("wolfboot_manifest");
        require(payload != null && manifest != null && payload.getSize() == expected.length &&
            manifest.getSize() == 256 && payload.isExecute() && !manifest.isExecute() &&
            payload.getStart().getOffset() == 0x10000, "Compiled mapping mismatch");
        require(currentProgram.getLanguageID().toString().equals("RISCV:LE:32:default") &&
            currentProgram.getCompilerSpec().getCompilerSpecID().toString().equals("gcc") &&
            currentProgram.getExecutableFormat().equals("wolfBoot Encrypted Firmware Image (configured)"), "Compiled loader selection mismatch");
        byte[] actual = new byte[expected.length];
        require(memory.getBytes(payload.getStart(), actual) == actual.length && Arrays.equals(actual, expected),
            "Compiled payload bytes mismatch");
        String fingerprint = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(publicKey)));
        String ciphertextHash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(encrypted)));
        require(ciphertextHash.equalsIgnoreCase(currentProgram.getExecutableSHA256()), "Compiled ciphertext provenance mismatch");
        String plate = currentProgram.getListing().getComment(CommentType.PLATE, manifest.getStart());
        require(plate != null && plate.contains("Authenticity: VERIFIED (Ed25519/SHA-256)") &&
            plate.contains("Integrity: MATCH (SHA-256)") && plate.contains("Decryption: COMPLETED (aes256)") &&
            plate.contains("Supplied public key SHA-256: " + fingerprint) &&
            plate.contains("Boot authorization: NOT CHECKED"), "Compiled verification mismatch");
        require(plate.contains("Processor label options: apply=" + apply + "; anchor=" + anchor), "Compiled processor label options mismatch");
        var colors = currentProgram.getIntRangeMap(PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME);
        require(colors != null && colors.getAddressSet(0xffc9d8f5).contains(payload.getStart(), payload.getEnd()),
            "Compiled payload coverage mismatch");
        require(currentProgram.getSymbolTable().isExternalEntryPoint(payload.getStart()), "Missing compiled entry");
        require(disassemble(payload.getStart()) && currentProgram.getListing().getInstructionAt(payload.getStart()) != null,
            "Compiled startup disassembly failed");
        println("PASS: wolfBoot compiled RISC-V encrypted firmware");
    }

    @SuppressWarnings("removal")
    private void checkCompanionEditors(Path image) throws Exception {
        // Use the same fully qualified local provider as ImporterUtilities.showImportSingleFileDialog.
        var fs = ghidra.formats.gfilesystem.FileSystemService.getInstance();
        try (var provider = fs.getByteProvider(fs.getLocalFSRL(image.toFile()), true, monitor)) {
            var map = ghidra.app.util.opinion.LoaderService.getAllSupportedLoadSpecs(provider);
            var loader = map.firstKey();
            var spec = map.get(loader).stream().filter(ghidra.app.util.opinion.LoadSpec::isPreferred).findFirst().orElseThrow();
            var defaults = loader.getDefaultOptions(provider, spec, null, false, false);
            var copies = defaults.stream().map(ghidra.app.util.Option::copy).toList();
            var publicKey = copies.stream().filter(o -> "-loader-publicKey".equals(o.getArg())).findFirst().orElseThrow();
            var secret = copies.stream().filter(o -> "-loader-decryptKey".equals(o.getArg())).findFirst().orElseThrow();
            String expectedKey = image.toAbsolutePath().getParent().resolve("riscv32-signed-public.bin").toString();
            String expectedSecret = image.toAbsolutePath().getParent().resolve("aes256-test-key.bin").toString();
            require(expectedKey.equals(publicKey.getValue()) && expectedSecret.equals(secret.getValue()), "Missing default key paths");
            Runnable editorTest = () -> {
                new ghidra.app.util.OptionsEditorPanel(copies, null);
                require(expectedKey.equals(publicKey.getValue()) && expectedSecret.equals(secret.getValue()),
                    "Opening the options editor changed companion key values");
            };
            if (javax.swing.SwingUtilities.isEventDispatchThread()) editorTest.run();
            else javax.swing.SwingUtilities.invokeAndWait(editorTest);
            require(loader.validateOptions(provider, spec, copies, null) == null, "Companion editor options failed validation");
            require(expectedKey.equals(publicKey.copy().getValue()) && expectedSecret.equals(secret.copy().getValue()),
                "Copying edited options lost key paths");
        }
        println("PASS: wolfBoot companion key defaults survive Options editor");
    }

    @SuppressWarnings("removal")
    private void checkDiscoveryMap(Path image, boolean configured, boolean preferred) throws Exception {
        try (var provider = new ghidra.app.util.bin.FileByteProvider(image.toFile(), null,
                java.nio.file.AccessMode.READ)) {
            var map = ghidra.app.util.opinion.LoaderService.getAllSupportedLoadSpecs(provider);
            var candidates = map.keySet().stream().filter(l ->
                l.getName().equals("wolfBoot Encrypted Firmware Image (configured)")).toList();
            require(candidates.size() == (configured ? 1 : 0), "Unexpected configured loader: " + image);
            require(map.keySet().stream().anyMatch(l -> l.getName().equals("Raw Binary")), "Raw Binary unavailable");
            require(map.keySet().stream().anyMatch(l -> l.getName().equals("wolfBoot Encrypted Firmware Image")),
                "Manual encrypted loader unavailable");
            if (configured) {
                var loader = candidates.get(0);
                require(map.firstKey().equals(loader), "Configured format is not first in the importer");
                var specs = map.get(loader);
                var preferredSpecs = specs.stream().filter(ghidra.app.util.opinion.LoadSpec::isPreferred).toList();
                require(preferredSpecs.size() == (preferred ? 1 : 0), "Unexpected preferred language count");
                require(specs.stream().anyMatch(spec -> spec.getLanguageCompilerSpec().languageID.toString().equals("ARM:LE:32:Cortex")),
                    "Manual language override unavailable");
                if (preferred) {
                    var pair = preferredSpecs.get(0).getLanguageCompilerSpec();
                    require(pair.languageID.toString().equals("RISCV:LE:32:default") &&
                        pair.getCompilerSpecID().toString().equals("gcc"), "Incorrect preferred language/compiler");
                }
            }
        }
    }

}
