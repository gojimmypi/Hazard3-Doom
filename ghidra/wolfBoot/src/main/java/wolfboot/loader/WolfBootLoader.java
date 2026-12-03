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
import java.io.File;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.prefs.Preferences;
import wolfboot.io.WolfBootImportDefaults;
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

/** Ghidra loader adapter. No board-specific defaults and no cryptographic trust claims. */
public class WolfBootLoader extends AbstractProgramWrapperLoader {
    protected static final String HEADER = "Header size (bytes; auto for inspection)";
    protected static final String BASE = "Payload address (hex)";
    protected static final String ENTRY = "Entry address (hex; optional)";
    protected static final String EXEC = "Map raw payload as executable";
    protected static final String PUBLIC_KEY = "Trusted Ed25519 public key file (optional)";
    protected static final String REMEMBER = "Remember non-secret settings for this image";
    protected static final String MODE = "Encryption algorithm";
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
        return languageSpecs(discoveryDefaults(provider, false));
    }

    protected final Collection<LoadSpec> languageSpecs() { return languageSpecs(null); }

    protected final Collection<LoadSpec> languageSpecs(WolfBootImportDefaults defaults) {
        List<LoadSpec> specs = new ArrayList<>();
        for (var language : getLanguageService().getLanguageDescriptions(false)) {
            for (var compiler : language.getCompatibleCompilerSpecDescriptions()) {
                boolean preferred = defaults != null &&
                    language.getLanguageID().toString().equals(defaults.language()) &&
                    compiler.getCompilerSpecID().toString().equals(defaults.compiler());
                specs.add(new LoadSpec(this, 0, new LanguageCompilerSpecPair(
                    language.getLanguageID(), compiler.getCompilerSpecID()), preferred));
            }
        }
        if (defaults != null && !defaults.language().isEmpty() && specs.stream().noneMatch(LoadSpec::isPreferred)) {
            ghidra.util.Msg.warn(this, "Unknown Ghidra language/compiler in wolfBoot profile: " +
                defaults.language() + ":" + defaults.compiler());
        }
        return specs;
    }

    /** Read discovery hints before a LoadSpec has been chosen. Never read keys. */
    protected final WolfBootImportDefaults discoveryDefaults(ByteProvider provider, boolean encrypted) {
        if (!WolfBootOption.modernDefaults()) return null;
        File image = localFile(provider);
        if (image == null) return null;
        try {
            Path companion = WolfBootImportDefaults.companion(image.toPath());
            if (!Files.notExists(companion, LinkOption.NOFOLLOW_LINKS)) {
                return WolfBootImportDefaults.readFile(companion, encrypted);
            }
            String saved = preferences().get(selectionId(image), null);
            return saved == null ? null : WolfBootImportDefaults.parse(saved, encrypted);
        } catch (WolfBootImportDefaults.FormatMismatchException e) {
            return null;
        } catch (Exception e) {
            ghidra.util.Msg.warn(this, "Ignoring wolfBoot discovery profile: " + e.getMessage());
            return null;
        }
    }

    @Override
    public List<Option> getDefaultOptions(ByteProvider provider, LoadSpec spec,
            DomainObject object, boolean intoProgram, boolean mirrorFsLayout) {
        List<Option> options = new ArrayList<>(super.getDefaultOptions(provider, spec,
            object, intoProgram, mirrorFsLayout));
        boolean modern = WolfBootOption.modernDefaults();
        boolean encrypted = this instanceof WolfBootEncryptedLoader;
        var defaults = WolfBootImportDefaults.standard(modern && encrypted);
        boolean remembered = false;
        String error = null;
        File image = modern ? localFile(provider) : null;
        if (modern && image != null) {
            try {
                try {
                    String id = preferenceId(image, spec == null || spec.getLanguageCompilerSpec() == null ? "" :
                        spec.getLanguageCompilerSpec().languageID + ":" + spec.getLanguageCompilerSpec().getCompilerSpecID(), encrypted);
                    String saved = preferences().get(id, null);
                    if (saved != null) {
                        defaults = WolfBootImportDefaults.parse(saved, encrypted);
                        remembered = true;
                    }
                } catch (Exception e) {
                    ghidra.util.Msg.warn(this, "Ignoring unavailable or invalid remembered wolfBoot settings: " + e.getMessage());
                }
                if (!Files.notExists(WolfBootImportDefaults.companion(image.toPath()), LinkOption.NOFOLLOW_LINKS)) {
                    try {
                        defaults = WolfBootImportDefaults.read(image.toPath(), encrypted);
                    } catch (WolfBootImportDefaults.FormatMismatchException e) {
                        // Explicit selection of the other format ignores this companion.
                        defaults = WolfBootImportDefaults.standard(encrypted);
                    }
                }
            } catch (Exception e) {
                error = "Invalid Ghidra wolfBoot companion: " + e.getMessage();
                defaults = WolfBootImportDefaults.standard(encrypted);
                ghidra.util.Msg.warn(this, error);
            }
        }
        if (modern) {
            for (int i = 0; i < options.size(); i++) {
                Option option = options.get(i);
                if (option.getName().equals(APPLY_LABELS_OPTION_NAME)) option.setValue(defaults.applyProcessorLabels());
                if (option.getName().equals(ANCHOR_LABELS_OPTION_NAME)) {
                    // Ghidra 12.2 declares this argument without the required loader prefix.
                    // Keep the same option name/type used by Ghidra's label application code.
                    String arg = Loader.COMMAND_LINE_ARG_PREFIX + "-anchorLabels";
                    if (arg.equals(option.getArg())) option.setValue(defaults.anchorProcessorLabels());
                    else options.set(i, WolfBootOption.bool(ANCHOR_LABELS_OPTION_NAME, defaults.anchorProcessorLabels(), arg));
                }
            }
        }
        options.add(WolfBootOption.text(HEADER, error == null ? defaults.headerSize() : error,
            Loader.COMMAND_LINE_ARG_PREFIX + "-headerSize"));
        options.add(WolfBootOption.text(BASE, defaults.payloadAddress(),
            Loader.COMMAND_LINE_ARG_PREFIX + "-payloadAddress"));
        options.add(WolfBootOption.text(ENTRY, defaults.entryAddress(),
            Loader.COMMAND_LINE_ARG_PREFIX + "-entryAddress"));
        options.add(WolfBootOption.bool(EXEC, defaults.executable(),
            Loader.COMMAND_LINE_ARG_PREFIX + "-executable"));
        String publicPath = "", symmetricPath = "", exportPath = "";
        if (modern && image != null && error == null) {
            try {
                Path companion = WolfBootImportDefaults.companion(image.toPath());
                publicPath = WolfBootImportDefaults.resolveFilePath(companion, defaults.trustedPublicKeyFile());
                symmetricPath = WolfBootImportDefaults.resolveFilePath(companion, defaults.symmetricKeyFile());
                exportPath = WolfBootImportDefaults.resolveFilePath(companion, defaults.exportDecryptedImage());
            } catch (IOException e) {
                String message = "Invalid Ghidra wolfBoot companion: " + e.getMessage();
                ghidra.util.Msg.warn(this, message);
                // Do not silently turn a configured signature check into digest-only import.
                options.stream().filter(option -> option.getName().equals(HEADER)).findFirst().orElseThrow().setValue(message);
                publicPath = symmetricPath = exportPath = "";
            }
        }
        File directory = image == null ? null : image.getParentFile();
        options.add(modern ? new WolfBootFileOption(PUBLIC_KEY, publicPath, Loader.COMMAND_LINE_ARG_PREFIX + "-publicKey", false,
            directory) : WolfBootOption.text(PUBLIC_KEY, "", Loader.COMMAND_LINE_ARG_PREFIX + "-publicKey"));
        if (modern) {
            options.add(WolfBootOption.bool(REMEMBER, remembered, Loader.COMMAND_LINE_ARG_PREFIX + "-remember"));
            if (encrypted) {
                options.add(new WolfBootEncryptedLoader.ModeOption(defaults.encryptionAlgorithm()));
                options.add(new WolfBootFileOption(WolfBootEncryptedLoader.KEY, symmetricPath,
                    Loader.COMMAND_LINE_ARG_PREFIX + "-decryptKey", false, directory));
                options.add(new WolfBootFileOption(WolfBootEncryptedLoader.EXPORT, exportPath,
                    Loader.COMMAND_LINE_ARG_PREFIX + "-decryptedImage", true, directory));
            }
        }
        return options;
    }

    protected static File localFile(ByteProvider provider) {
        if (provider == null) return null;
        var fsrl = provider.getFSRL();
        // Do not associate archive members with a local cache file's sibling.
        if (fsrl != null && !"file".equals(fsrl.getFS().getProtocol())) return null;
        File file = provider.getFile();
        if (file == null && fsrl != null) file = new File(fsrl.getPath());
        return file != null && file.isFile() ? file.getAbsoluteFile() : null;
    }

    private static Preferences preferences() {
        return Preferences.userRoot().node("ghidra-wolfboot/12.2/imports");
    }

    private static String preferenceId(File file, String language, boolean encrypted) throws Exception {
        Path path = file.toPath().toRealPath();
        // Scope to this file revision, language and loader, not global last-used addresses.
        String identity = path + "\n" + Files.size(path) + "\n" + Files.getLastModifiedTime(path) + "\n" + language + "\n" + encrypted;
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(identity.getBytes(StandardCharsets.UTF_8)));
    }

    private static String selectionId(File file) throws Exception {
        return "selection-" + preferenceId(file, "", false);
    }

    protected final void rememberSuccessful(Program program, ImporterSettings settings, boolean encrypted) {
        if (!WolfBootOption.modernDefaults()) return;
        File file = localFile(settings.provider());
        if (file == null) return;
        try {
            String id = preferenceId(file, program.getLanguageID() + ":" + program.getCompilerSpec().getCompilerSpecID(), encrypted);
            if (!(Boolean) value(settings.options(), REMEMBER)) {
                // Unchecking clears a previously saved profile only after successful import.
                preferences().remove(id);
                String selection = preferences().get(selectionId(file), null);
                if (selection != null) {
                    try {
                        var saved = WolfBootImportDefaults.parse(selection, encrypted);
                        if (saved.language().equals(program.getLanguageID().toString()) &&
                                saved.compiler().equals(program.getCompilerSpec().getCompilerSpecID().toString())) {
                            preferences().remove(selectionId(file));
                        }
                    } catch (WolfBootImportDefaults.FormatMismatchException ignored) {
                        // Keep the remembered selection for the other loader.
                    }
                }
            } else {
                var options = settings.options();
                String serialized = nonSecretConfig(options, encrypted).withSelection(encrypted,
                    program.getLanguageID().toString(), program.getCompilerSpec().getCompilerSpecID().toString()).serialize();
                preferences().put(id, serialized);
                preferences().put(selectionId(file), serialized);
            }
            preferences().flush();
        } catch (Exception e) {
            settings.log().appendMsg("wolfBoot: could not update remembered import settings: " + e.getMessage());
        }
    }

    @Override public boolean supportsLoadIntoProgram(Program program) { return false; }

    protected static Object value(List<Option> options, String name) {
        return options.stream().filter(o -> o.getName().equals(name)).findFirst()
            .orElseThrow(() -> new IllegalArgumentException("Missing option: " + name)).getValue();
    }

    protected static WolfBootImportDefaults nonSecretConfig(List<Option> options, boolean encrypted) throws IOException {
        String header = ((String) value(options, HEADER)).trim();
        if (header.startsWith("Invalid Ghidra wolfBoot companion:")) throw new IOException(header);
        // Empty algorithm is invalid for encrypted input, not an implicit auto selection.
        String mode = encrypted ? ((String) value(options, MODE)).trim() : "";
        if (encrypted && mode.isEmpty()) throw new IOException("Select an encryption algorithm or auto");
        String base = ((String) value(options, BASE)).trim();
        String entry = ((String) value(options, ENTRY)).trim();
        for (String field : List.of(header, base, entry, mode)) {
            if (field.contains("\n") || field.contains("\r")) throw new IOException("Multiline import option is invalid");
        }
        var defaults = new WolfBootImportDefaults(header, base, entry, (Boolean) value(options, EXEC), mode)
            .withProcessorLabels((Boolean) value(options, APPLY_LABELS_OPTION_NAME),
                (Boolean) value(options, ANCHOR_LABELS_OPTION_NAME));
        return WolfBootImportDefaults.parse(defaults.serialize(), encrypted);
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
        if (WolfBootOption.modernDefaults()) {
            headerText = nonSecretConfig(options, options.stream().anyMatch(o -> o.getName().equals(MODE))).headerSize();
        }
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
        rememberSuccessful(program, settings, false);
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
            String labelOptions = WolfBootOption.modernDefaults() ? "Processor label options: apply=" +
                value(settings.options(), APPLY_LABELS_OPTION_NAME) + "; anchor=" +
                value(settings.options(), ANCHOR_LABELS_OPTION_NAME) : "";
            WolfBootMetadata.annotate(program, header.getStart(), image, digest, signature,
                coverage + (provenance.isEmpty() ? "" : "\n" + provenance) +
                (labelOptions.isEmpty() ? "" : "\n" + labelOptions), settings.monitor());
            if (cfg.entry() != null) {
                program.getSymbolTable().addExternalEntryPoint(cfg.entry());
            }
            for (String warning : image.warnings()) settings.log().appendMsg("wolfBoot: " + warning);
            settings.log().appendMsg("wolfBoot: header " + image.headerSize() + " bytes; payload " +
                image.payloadSize() + " bytes.");
            settings.log().appendMsg(digest.describe() + "\n" + signature.describe() + "\nBoot authorization: NOT CHECKED");
            settings.log().appendMsg(coverage);
            if (!provenance.isEmpty()) settings.log().appendMsg(provenance);
            if (!labelOptions.isEmpty()) settings.log().appendMsg(labelOptions);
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
