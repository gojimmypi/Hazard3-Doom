/* WolfBootEncryptedLoader.java
 *
 * Explicitly decrypt standalone wolfBoot updates before importing them.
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

import java.awt.Component;
import java.io.IOException;
import java.nio.file.AccessMode;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.Collection;
import java.util.List;

import javax.swing.JComboBox;

import ghidra.app.util.Option;
import ghidra.app.util.bin.ByteProvider;
import ghidra.app.util.bin.FileByteProvider;
import ghidra.app.util.opinion.LoadSpec;
import ghidra.app.util.opinion.Loader;
import ghidra.app.util.opinion.LoaderTier;
import ghidra.framework.model.DomainObject;
import ghidra.program.model.listing.Program;
import ghidra.util.exception.CancelledException;
import wolfboot.format.WolfBootParser;
import wolfboot.io.WolfBootDecrypt;

/** Explicit fallback only: ciphertext has no reliable format magic. */
public final class WolfBootEncryptedLoader extends WolfBootLoader {
    private static final String MODE = "Encryption algorithm";
    private static final String KEY = "Symmetric key and nonce/IV file";
    private static final String EXPORT = "Export decrypted image (optional new file)";

    @Override public String getName() { return "wolfBoot Encrypted Firmware Image"; }
    @Override public LoaderTier getTier() { return LoaderTier.UNTARGETED_LOADER; }
    // Ghidra's Raw Binary loader is priority 100. Never displace it.
    @Override public int getTierPriority() { return 101; }

    @Override
    public Collection<LoadSpec> findSupportedLoadSpecs(ByteProvider provider) throws IOException {
        // Do not claim recognition. Advertise only a manual fallback for plausible sizes.
        long size = provider.length();
        if (size <= 8 || size > 0xffffffffL + 15) return List.of();
        return languageSpecs();
    }

    @Override
    public List<Option> getDefaultOptions(ByteProvider provider, LoadSpec spec,
            DomainObject object, boolean intoProgram, boolean mirrorFsLayout) {
        List<Option> options = super.getDefaultOptions(provider, spec, object, intoProgram, mirrorFsLayout);
        options.replaceAll(option -> option.getName().equals(PUBLIC_KEY) ?
            new WolfBootFileOption(PUBLIC_KEY, "", option.getArg(), false) : option);
        options.add(new ModeOption(""));
        options.add(new WolfBootFileOption(KEY, "", Loader.COMMAND_LINE_ARG_PREFIX + "-decryptKey", false));
        options.add(new WolfBootFileOption(EXPORT, "", Loader.COMMAND_LINE_ARG_PREFIX + "-decryptedImage", true));
        return options;
    }

    private static final class ModeOption extends Option {
        ModeOption(String selected) {
            super(MODE, selected, String.class, Loader.COMMAND_LINE_ARG_PREFIX + "-decryptMode");
        }
        @Override public Option copy() { return new ModeOption((String) getValue()); }
        @Override public Component getCustomEditorComponent() {
            JComboBox<String> modes = new JComboBox<>(new String[] { "", "chacha20", "aes128", "aes256" });
            modes.setSelectedItem(getValue());
            modes.addActionListener(event -> setValue(modes.getSelectedItem()));
            return modes;
        }
    }

    private record EncryptionConfig(WolfBootDecrypt.Mode mode, int headerSize,
            Path secret, Path publicKey, Path output) { }

    private static EncryptionConfig encryptionConfig(ByteProvider provider, List<Option> options)
            throws IOException {
        var mode = WolfBootDecrypt.Mode.parse(((String) value(options, MODE)).trim());
        String header = ((String) value(options, HEADER)).trim();
        if (header.equalsIgnoreCase("auto") || header.isEmpty()) {
            throw new IllegalArgumentException("Encrypted import requires an explicit header size");
        }
        int size = Integer.decode(header);
        if (size < 8 || size > 65535 || provider.length() <= size) {
            throw new IllegalArgumentException("Invalid explicit header size for encrypted input");
        }
        Path secret = optionalPath(options, KEY);
        if (secret == null || !Files.isRegularFile(secret) || !Files.isReadable(secret)) {
            throw new IllegalArgumentException("Select a readable symmetric key/IV file");
        }
        if (Files.size(secret) != mode.keyMaterialSize()) {
            throw new IllegalArgumentException("Wrong encryption key/IV file length for " + mode);
        }
        if (mode != WolfBootDecrypt.Mode.CHACHA20 && provider.length() % 16 != 0) {
            throw new IllegalArgumentException("AES ciphertext length must be a multiple of 16");
        }
        Path publicKey = optionalPath(options, PUBLIC_KEY);
        if (publicKey != null && (!Files.isRegularFile(publicKey) || !Files.isReadable(publicKey))) {
            throw new IllegalArgumentException("Select a readable signing public key file");
        }
        Path output = optionalPath(options, EXPORT);
        if (output != null && (Files.exists(output, LinkOption.NOFOLLOW_LINKS) ||
                !Files.isDirectory(output.getParent()))) {
            throw new IllegalArgumentException("Plaintext export requires a new file in an existing directory");
        }
        return new EncryptionConfig(mode, size, secret, publicKey, output);
    }

    private static Path optionalPath(List<Option> options, String name) {
        String text = (String) value(options, name);
        return text.isBlank() ? null : Path.of(text).toAbsolutePath();
    }

    @Override
    public String validateOptions(ByteProvider provider, LoadSpec spec, List<Option> options,
            Program program) {
        try {
            encryptionConfig(provider, options);
            boolean executable = (Boolean) value(options, EXEC);
            String base = ((String) value(options, BASE)).trim();
            String entry = ((String) value(options, ENTRY)).trim();
            if (executable && base.isEmpty()) throw new IllegalArgumentException("Executable import requires a payload address");
            if (!executable && !entry.isEmpty()) throw new IllegalArgumentException("Entry point requires executable import");
            if (spec.getLanguageCompilerSpec() != null) {
                var space = getLanguageService().getLanguage(spec.getLanguageCompilerSpec().languageID)
                    .getAddressFactory().getDefaultAddressSpace();
                if (space.getAddressableUnitSize() != 1) throw new IllegalArgumentException("Byte-addressed spaces only");
                address(space, base.isEmpty() ? "0" : base);
                if (!entry.isEmpty()) address(space, entry);
            }
            // No decryption, key contents or large I/O on the options-dialog thread.
            return validateCommonOptions(provider, spec, options, program);
        } catch (Exception e) {
            return "wolfBoot encrypted import: " + e.getMessage();
        }
    }

    private static Path privateDirectory(Path parent) throws IOException {
        if (Files.getFileStore(parent).supportsFileAttributeView("posix")) {
            return Files.createTempDirectory(parent, "wolfboot-import-",
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        }
        // On Windows the directory inherits the user's temporary directory ACL.
        return Files.createTempDirectory(parent, "wolfboot-import-");
    }

    @Override
    protected void load(Program program, ImporterSettings settings) throws IOException, CancelledException {
        EncryptionConfig cfg = encryptionConfig(settings.provider(), settings.options());
        settings.monitor().checkCancelled();
        Path directory = privateDirectory(Path.of(System.getProperty("java.io.tmpdir")));
        Path plaintext = directory.resolve("wolfboot-decrypted.bin");
        try {
            settings.monitor().setMessage("Decrypting and verifying wolfBoot firmware");
            WolfBootParser.Source input = new WolfBootParser.Source() {
                private void check() throws IOException {
                    if (settings.monitor().isCancelled()) throw new IOException("Decryption cancelled");
                }
                @Override public long length() throws IOException {
                    check();
                    return settings.provider().length();
                }
                @Override public byte[] read(long offset, int length) throws IOException {
                    check();
                    return settings.provider().readBytes(offset, length);
                }
            };
            var result = WolfBootDecrypt.decrypt(input, cfg.mode(), cfg.secret(), cfg.headerSize(),
                cfg.publicKey(), plaintext);
            settings.monitor().checkCancelled();
            String provenance = "Decryption: COMPLETED (" + result.mode() + ")\n" +
                "Ciphertext: " + result.ciphertextSize() + " bytes; plaintext: " + result.plaintextSize() + " bytes\n" +
                "Digest ranges and mapped file bytes refer to decrypted plaintext\n" +
                "Executable SHA-256 and source path refer to original ciphertext";
            try (var provider = new FileByteProvider(plaintext.toFile(), null, AccessMode.READ)) {
                loadPlaintext(program, settings, provider, true, provenance);
            }
            settings.monitor().checkCancelled();
            if (cfg.output() != null) {
                // Publish only a fully verified snapshot; never overwrite an existing path.
                exportPlaintext(plaintext, cfg.output(), settings);
                settings.log().appendMsg("Decrypted signed image exported.");
            }
        } catch (IOException e) {
            settings.monitor().checkCancelled();
            throw e;
        } finally {
            try {
                Files.deleteIfExists(plaintext);
            } finally {
                Files.deleteIfExists(directory);
            }
        }
    }

    private static void exportPlaintext(Path source, Path target, ImporterSettings settings)
            throws IOException, CancelledException {
        Path directory = privateDirectory(target.getParent());
        Path staged = directory.resolve("wolfboot-decrypted.bin");
        try {
            if (Files.getFileStore(directory).supportsFileAttributeView("posix")) {
                Files.createFile(staged, PosixFilePermissions.asFileAttribute(
                    PosixFilePermissions.fromString("rw-------")));
            } else {
                Files.createFile(staged);
            }
            byte[] buffer = new byte[65536];
            try (var in = Files.newInputStream(source); var out = Files.newOutputStream(staged)) {
                int count;
                while ((count = in.read(buffer)) != -1) {
                    settings.monitor().checkCancelled();
                    out.write(buffer, 0, count);
                }
            } finally {
                Arrays.fill(buffer, (byte) 0);
            }
            settings.monitor().checkCancelled();
            Files.move(staged, target);
        } finally {
            try {
                Files.deleteIfExists(staged);
            } finally {
                Files.deleteIfExists(directory);
            }
        }
    }
}
