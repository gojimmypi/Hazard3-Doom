/* WolfBootLoader.java
 *
 * Import wolfBoot firmware into Ghidra and map manifest and payload memory.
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

import java.io.IOException;
import java.math.BigInteger;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

import ghidra.app.util.MemoryBlockUtils;
import ghidra.app.util.Option;
import ghidra.app.util.bin.ByteProvider;
import ghidra.app.util.opinion.AbstractProgramWrapperLoader;
import ghidra.app.util.opinion.LoadSpec;
import ghidra.app.util.opinion.Loader;
import ghidra.framework.model.DomainObject;
import ghidra.program.database.mem.FileBytes;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.lang.LanguageCompilerSpecPair;
import ghidra.program.model.listing.CommentType;
import ghidra.program.model.listing.Program;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.util.exception.CancelledException;
import wolfboot.format.WolfBootDigestVerifier;
import wolfboot.format.WolfBootImage;
import wolfboot.format.WolfBootParser;
import wolfboot.format.WolfBootSignatureVerifier;

/** Ghidra 12.1.3 adapter. No board-specific defaults and no cryptographic trust claims. */
public class WolfBootLoader extends AbstractProgramWrapperLoader {
    protected static final String HEADER = "Header size (bytes; auto for inspection)";
    protected static final String BASE = "Payload address (hex)";
    protected static final String ENTRY = "Entry address (hex; optional)";
    protected static final String EXEC = "Map raw payload as executable";
    protected static final String PUBLIC_KEY = "Trusted Ed25519 public key file (optional)";
    public static final String HEADER_BLOCK = "wolfboot_manifest";
    public static final String PAYLOAD_BLOCK = "wolfboot_payload";

    @Override public String getName() { return "wolfBoot Firmware Image"; }

    private static WolfBootParser.Source source(ByteProvider provider) {
        return new WolfBootParser.Source() {
            @Override public long length() throws IOException { return provider.length(); }
            @Override public byte[] read(long offset, int length) throws IOException {
                return provider.readBytes(offset, length);
            }
        };
    }

    @Override
    public Collection<LoadSpec> findSupportedLoadSpecs(ByteProvider provider) throws IOException {
        try {
            WolfBootParser.parse(source(provider), 0);
        } catch (WolfBootParser.FormatException e) {
            return List.of();
        }
        return languageSpecs();
    }

    protected final Collection<LoadSpec> languageSpecs() {
        List<LoadSpec> specs = new ArrayList<>();
        for (var language : getLanguageService().getLanguageDescriptions(false)) {
            for (var compiler : language.getCompatibleCompilerSpecDescriptions()) {
                specs.add(new LoadSpec(this, 0, new LanguageCompilerSpecPair(
                    language.getLanguageID(), compiler.getCompilerSpecID()), false));
            }
        }
        return specs;
    }

    @Override
    public List<Option> getDefaultOptions(ByteProvider provider, LoadSpec spec,
            DomainObject object, boolean intoProgram, boolean mirrorFsLayout) {
        List<Option> options = new ArrayList<>(super.getDefaultOptions(provider, spec,
            object, intoProgram, mirrorFsLayout));
        options.add(new Option(HEADER, "auto", String.class,
            Loader.COMMAND_LINE_ARG_PREFIX + "-headerSize"));
        options.add(new Option(BASE, "", String.class,
            Loader.COMMAND_LINE_ARG_PREFIX + "-payloadAddress"));
        options.add(new Option(ENTRY, "", String.class,
            Loader.COMMAND_LINE_ARG_PREFIX + "-entryAddress"));
        options.add(new Option(EXEC, false, Boolean.class,
            Loader.COMMAND_LINE_ARG_PREFIX + "-executable"));
        options.add(new Option(PUBLIC_KEY, "", String.class,
            Loader.COMMAND_LINE_ARG_PREFIX + "-publicKey"));
        return options;
    }

    @Override public boolean supportsLoadIntoProgram(Program program) { return false; }

    protected static Object value(List<Option> options, String name) {
        return options.stream().filter(o -> o.getName().equals(name)).findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Missing option: " + name)).getValue();
    }

    private record ImportConfig(WolfBootImage image, Address base, Address entry, boolean executable, Path publicKey) { }

    protected static Address address(AddressSpace space, String text) {
        String digits = text.trim().replaceFirst("^0[xX]", "");
        if (!digits.matches("[0-9a-fA-F]{1,16}")) {
            throw new IllegalArgumentException("Invalid hexadecimal address: " + text);
        }
        BigInteger offset = new BigInteger(digits, 16);
        if (offset.bitLength() > space.getSize()) {
            throw new IllegalArgumentException("Address exceeds selected address space: " + text);
        }
        return space.getAddress(offset.longValue());
    }

    private static ImportConfig config(ByteProvider provider, List<Option> options,
            AddressSpace space) throws IOException {
        String headerText = ((String) value(options, HEADER)).trim();
        int requested = 0;
        if (!headerText.equalsIgnoreCase("auto")) {
            requested = Integer.decode(headerText);
            if (requested <= 0) throw new IllegalArgumentException("Header size must be positive");
        }
        WolfBootImage image = WolfBootParser.parse(source(provider), requested);
        boolean executable = (Boolean) value(options, EXEC);
        String baseText = ((String) value(options, BASE)).trim();
        String entryText = ((String) value(options, ENTRY)).trim();
        if (space.getAddressableUnitSize() != 1) {
            throw new IllegalArgumentException("This initial loader supports byte-addressed spaces only");
        }
        if (executable && (image.inferredHeader() || baseText.isEmpty())) {
            throw new IllegalArgumentException("Executable import requires explicit header size and payload address");
        }
        if (executable && !image.allowsRawCode()) {
            throw new IllegalArgumentException("Ambiguous or transformed payload: import as data only");
        }
        if (!executable && !entryText.isEmpty()) {
            throw new IllegalArgumentException("Entry point requires executable import");
        }
        Address base = address(space, baseText.isEmpty() ? "0" : baseText);
        Address entry = entryText.isEmpty() ? null : address(space, entryText);
        try {
            Address end = base.addNoWrap(image.payloadSize() - 1);
            if (entry != null && (entry.compareTo(base) < 0 || entry.compareTo(end) > 0)) {
                throw new IllegalArgumentException("Entry address is outside the payload");
            }
        } catch (ghidra.program.model.address.AddressOverflowException e) {
            throw new IOException("Payload does not fit selected address space", e);
        }
        String keyText = (String) value(options, PUBLIC_KEY);
        Path publicKey = keyText.isBlank() ? null : Path.of(keyText);
        return new ImportConfig(image, base, entry, executable, publicKey);
    }

    @Override
    public String validateOptions(ByteProvider provider, LoadSpec spec, List<Option> options,
            Program program) {
        try {
            if (spec.getLanguageCompilerSpec() != null) {
                AddressSpace space = getLanguageService().getLanguage(
                    spec.getLanguageCompilerSpec().languageID).getAddressFactory().getDefaultAddressSpace();
                config(provider, options, space);
            }
            return validateCommonOptions(provider, spec, options, program);
        } catch (Exception e) {
            return "wolfBoot: " + e.getMessage();
        }
    }

    protected final String validateCommonOptions(ByteProvider provider, LoadSpec spec,
            List<Option> options, Program program) {
        return super.validateOptions(provider, spec, options, program);
    }

    @Override
    protected void load(Program program, ImporterSettings settings) throws IOException, CancelledException {
        loadPlaintext(program, settings, settings.provider(), false, "");
    }

    /** Map and verify a plaintext snapshot; encrypted imports must fail closed. */
    protected final void loadPlaintext(Program program, ImporterSettings settings,
            ByteProvider plaintext, boolean requireVerified, String provenance) throws IOException, CancelledException {
        ImportConfig cfg = config(plaintext, settings.options(),
            program.getAddressFactory().getDefaultAddressSpace());
        WolfBootImage image = cfg.image();
        settings.monitor().checkCancelled();
        FileBytes file = MemoryBlockUtils.createFileBytes(program, plaintext, settings.monitor());
        try {
            // Verify the original bytes stored in the database, not mutable mapped memory.
            var verification = WolfBootSignatureVerifier.verify(new WolfBootParser.Source() {
                @Override public long length() { return file.getSize(); }
                @Override public byte[] read(long offset, int length) throws IOException {
                    if (settings.monitor().isCancelled()) throw new IOException("Verification cancelled");
                    byte[] bytes = new byte[length];
                    if (file.getOriginalBytes(offset, bytes) != length) {
                        throw new IOException("Short read from imported file bytes");
                    }
                    return bytes;
                }
            }, image, cfg.publicKey());
            var digest = verification.digest();
            var signature = verification.signature();
            settings.monitor().checkCancelled();
            if (requireVerified && (digest.status() != WolfBootDigestVerifier.Status.MATCH ||
                    (cfg.publicKey() != null && signature.status() != WolfBootSignatureVerifier.Status.VERIFIED))) {
                throw new IOException("Decrypted snapshot verification failed: " + digest.describe() + "\n" + signature.describe());
            }
            // Use direct memory API: never silently fall back to a runtime overlay on conflict.
            if (program.getMemory().intersects(cfg.base(), cfg.base().addNoWrap(image.payloadSize() - 1))) {
                throw new IOException("Payload overlaps existing memory");
            }
            if (!(cfg.base() instanceof ghidra.program.model.address.SegmentedAddress)) {
                program.setImageBase(cfg.base(), true);
            }
            MemoryBlock payload = program.getMemory().createInitializedBlock(PAYLOAD_BLOCK,
                cfg.base(), file, image.headerSize(), image.payloadSize(), false);
            payload.setRead(true);
            payload.setWrite(false);
            payload.setExecute(cfg.executable());
            payload.setComment("Original wolfBoot payload; " + signature.describe().split("\n", 2)[0] +
                "; boot authorization NOT CHECKED");
            // OTHER is not a target execution address. Overlay preserves file-relative offsets.
            MemoryBlock header = program.getMemory().createInitializedBlock(HEADER_BLOCK,
                AddressSpace.OTHER_SPACE.getAddress(0), file, 0, image.headerSize(), true);
            header.setRead(true);
            header.setWrite(false);
            header.setExecute(false);
            header.setComment("wolfBoot manifest; file offsets, not runtime addresses");
            String coverage = WolfBootDigestCoverage.apply(program, header, payload, image, digest, signature);
            WolfBootMetadata.annotate(program, header.getStart(), image, digest, signature,
                coverage + (provenance.isEmpty() ? "" : "\n" + provenance), settings.monitor());
            if (cfg.entry() != null) {
                program.getSymbolTable().addExternalEntryPoint(cfg.entry());
            }
            for (String warning : image.warnings()) settings.log().appendMsg("wolfBoot: " + warning);
            settings.log().appendMsg("wolfBoot: header " + image.headerSize() + " bytes; payload " +
                image.payloadSize() + " bytes.");
            settings.log().appendMsg(digest.describe() + "\n" + signature.describe() + "\nBoot authorization: NOT CHECKED");
            settings.log().appendMsg(coverage);
            if (!provenance.isEmpty()) settings.log().appendMsg(provenance);
            if (image.inferredHeader()) settings.log().appendMsg(
                "Header size inferred under standalone-file assumption; confirm with signer configuration.");
            if (!cfg.executable()) settings.log().appendMsg("Payload imported as non-executable data.");
        } catch (CancelledException e) {
            throw e;
        } catch (Exception e) {
            throw new IOException("wolfBoot import failed: " + e.getMessage(), e);
        }
    }
}
