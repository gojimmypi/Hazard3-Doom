/* WolfBootImportDefaults.java
 *
 * Read import defaults from an optional local companion file.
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

package wolfboot.io;

import java.io.IOException;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/** Untrusted analysis hints and optional file references; never a source of cryptographic trust. */
public record WolfBootImportDefaults(String headerSize, String payloadAddress,
        String entryAddress, boolean executable, String encryptionAlgorithm,
        String format, String language, String compiler, String trustedPublicKeyFile,
        String symmetricKeyFile, String exportDecryptedImage,
        boolean applyProcessorLabels, boolean anchorProcessorLabels) {
    public WolfBootImportDefaults(String headerSize, String payloadAddress, String entryAddress,
            boolean executable, String encryptionAlgorithm) {
        this(headerSize, payloadAddress, entryAddress, executable, encryptionAlgorithm, "", "", "", "", "", "", false, true);
    }

    public WolfBootImportDefaults withSelection(boolean encrypted, String language, String compiler) {
        return new WolfBootImportDefaults(headerSize, payloadAddress, entryAddress, executable,
            encryptionAlgorithm, encrypted ? "encrypted" : "plaintext", language, compiler, "", "", "", applyProcessorLabels, anchorProcessorLabels);
    }

    public WolfBootImportDefaults withProcessorLabels(boolean apply, boolean anchor) {
        return new WolfBootImportDefaults(headerSize, payloadAddress, entryAddress, executable,
            encryptionAlgorithm, format, language, compiler, trustedPublicKeyFile, symmetricKeyFile,
            exportDecryptedImage, apply, anchor);
    }

    /** A valid profile for the other loader is not an invalid file. */
    public static final class FormatMismatchException extends IOException {
        private static final long serialVersionUID = 1L;
        FormatMismatchException(String message) { super(message); }
    }
    private static final int MAX_BYTES = 4096;
    private static final Set<String> FIELDS = Set.of("headerSize", "payloadAddress",
        "bootPartitionAddress", "entryAddress", "executable", "encryptionAlgorithm",
        "format", "language", "compiler", "trustedPublicKeyFile", "symmetricKeyFile", "exportDecryptedImage", "applyProcessorLabels", "anchorProcessorLabels");

    public static WolfBootImportDefaults standard(boolean encrypted) {
        return new WolfBootImportDefaults(encrypted ? "256" : "auto", "", "", false, encrypted ? "auto" : "");
    }

    /** Read only the exact sibling, not arbitrary source files or referenced paths. */
    public static WolfBootImportDefaults read(Path image, boolean encrypted) throws IOException {
        var defaults = standard(encrypted);
        if (image == null) return defaults;
        Path sidecar = companion(image);
        if (Files.notExists(sidecar, LinkOption.NOFOLLOW_LINKS)) return defaults;
        return readFile(sidecar, encrypted);
    }

    public static Path companion(Path image) {
        return image.resolveSibling(image.getFileName() + ".ghidra-wolfboot.properties");
    }

    public static WolfBootImportDefaults readFile(Path sidecar, boolean encrypted) throws IOException {
        if (!Files.isRegularFile(sidecar, LinkOption.NOFOLLOW_LINKS)) {
            throw new IOException("Import defaults must be a regular companion file");
        }
        byte[] bytes;
        try (var in = Files.newInputStream(sidecar, LinkOption.NOFOLLOW_LINKS)) {
            bytes = in.readNBytes(MAX_BYTES + 1);
        }
        return parse(new String(bytes, StandardCharsets.ISO_8859_1), encrypted);
    }

    public static WolfBootImportDefaults parse(String text, boolean encrypted) throws IOException {
        var defaults = standard(encrypted);
        byte[] bytes = text.getBytes(StandardCharsets.ISO_8859_1);
        if (text.chars().anyMatch(c -> c > 127)) throw new IOException("Import defaults must be ASCII text");
        if (bytes.length > MAX_BYTES) throw new IOException("Import defaults exceed 4096 bytes");
        for (byte b : bytes) {
            if (b < 0 || (b < 32 && b != 9 && b != 10 && b != 13)) {
                throw new IOException("Import defaults must be ASCII text");
            }
        }
        Map<String, String> fields = new HashMap<>();
        for (String raw : new String(bytes, StandardCharsets.US_ASCII).split("\\R")) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) continue;
            int eq = line.indexOf('=');
            if (eq < 1) throw new IOException("Expected name=value in import defaults");
            String key = line.substring(0, eq).trim();
            String value = line.substring(eq + 1).trim();
            if (!FIELDS.contains(key) || value.isEmpty() || fields.putIfAbsent(key, value) != null) {
                throw new IOException("Unknown, empty or duplicate import default: " + key);
            }
        }
        String format = fields.getOrDefault("format", "");
        String language = fields.getOrDefault("language", "");
        String compiler = fields.getOrDefault("compiler", "");
        if (!format.isEmpty() && !format.equals("plaintext") && !format.equals("encrypted")) {
            throw new IOException("Invalid format in import defaults");
        }
        if (language.isEmpty() != compiler.isEmpty() ||
                (!language.isEmpty() && (!language.matches("[A-Za-z0-9_.:+-]{1,128}") ||
                    !compiler.matches("[A-Za-z0-9_.:+-]{1,128}")))) {
            throw new IOException("Specify both valid language and compiler IDs in import defaults");
        }
        if (!format.isEmpty() && format.equals("encrypted") != encrypted) {
            throw new FormatMismatchException("Companion format is " + format);
        }
        String header = fields.getOrDefault("headerSize", defaults.headerSize());
        int size = 0;
        if (!header.equals("auto")) {
            try {
                if (!header.matches("[0-9]+|0[xX][0-9a-fA-F]+")) throw new NumberFormatException();
                size = header.startsWith("0x") || header.startsWith("0X") ?
                    Integer.parseInt(header.substring(2), 16) : Integer.parseInt(header, 10);
                if (size < 8 || size > (encrypted ? 65535 : wolfboot.format.WolfBootFormat.MAX_HEADER_SIZE)) throw new NumberFormatException();
            } catch (NumberFormatException e) {
                throw new IOException("Invalid headerSize in import defaults", e);
            }
            header = Integer.toString(size);
        } else if (encrypted) {
            throw new IOException("Encrypted import requires a numeric headerSize");
        }
        String base = fields.getOrDefault("payloadAddress", "");
        String entry = fields.getOrDefault("entryAddress", "");
        if (fields.containsKey("bootPartitionAddress")) {
            if (!base.isEmpty() || !fields.containsKey("headerSize") || size == 0) {
                throw new IOException("XIP bootPartitionAddress requires explicit headerSize and no payloadAddress");
            }
            BigInteger sum = address(fields.get("bootPartitionAddress")).add(BigInteger.valueOf(size));
            if (sum.bitLength() > 64) throw new IOException("XIP payload address overflows 64 bits");
            base = "0x" + sum.toString(16);
        }
        if (!base.isEmpty()) address(base);
        if (!entry.isEmpty() && (base.isEmpty() || address(entry).compareTo(address(base)) < 0)) {
            throw new IOException("Entry address precedes the payload address");
        }
        String exec = fields.getOrDefault("executable", "false");
        if (!exec.equals("true") && !exec.equals("false")) throw new IOException("Invalid executable default");
        boolean executable = Boolean.parseBoolean(exec);
        if (executable && (base.isEmpty() || size == 0 || !fields.containsKey("headerSize"))) {
            throw new IOException("Executable defaults require explicit headerSize and payload address");
        }
        if (!executable && !entry.isEmpty()) throw new IOException("Entry address requires executable=true");
        String mode = fields.getOrDefault("encryptionAlgorithm", defaults.encryptionAlgorithm());
        if (!encrypted && !mode.isEmpty()) throw new IOException("Encryption algorithm is only valid for encrypted imports");
        if (encrypted && !mode.equals("auto")) {
            try { WolfBootDecrypt.Mode.parse(mode); }
            catch (IllegalArgumentException e) { throw new IOException(e.getMessage(), e); }
        }
        String publicKey = fields.getOrDefault("trustedPublicKeyFile", "");
        String symmetricKey = fields.getOrDefault("symmetricKeyFile", "");
        String export = fields.getOrDefault("exportDecryptedImage", "");
        if (!encrypted && (!symmetricKey.isEmpty() || !export.isEmpty())) {
            throw new IOException("Symmetric key and decrypted export paths require encrypted format");
        }
        for (String path : java.util.List.of(publicKey, symmetricKey, export)) {
            if (!path.isEmpty()) validateRelativePath(path);
        }
        return new WolfBootImportDefaults(header, base, entry, executable, mode, format, language, compiler,
            publicKey, symmetricKey, export,
            booleanField(fields, "applyProcessorLabels", false), booleanField(fields, "anchorProcessorLabels", true));
    }

    private static boolean booleanField(Map<String, String> fields, String name, boolean fallback) throws IOException {
        String text = fields.getOrDefault(name, Boolean.toString(fallback));
        if (!text.equals("true") && !text.equals("false")) throw new IOException("Invalid " + name + " default");
        return Boolean.parseBoolean(text);
    }

    /** Portable literal relative path; no file is opened during discovery. */
    private static void validateRelativePath(String path) throws IOException {
        if (path.startsWith("/") || path.contains("\\") || path.contains(":") ||
                path.matches(".*[\\x00-\\x1f<>\"|?*].*")) {
            throw new IOException("Companion file paths must be relative, with forward slashes");
        }
        try {
            if (Path.of(path).isAbsolute() || Path.of(path).getFileName() == null) {
                throw new IOException("Invalid companion file path");
            }
        } catch (java.nio.file.InvalidPathException e) {
            throw new IOException("Invalid companion file path", e);
        }
    }

    public static String resolveFilePath(Path companion, String value) throws IOException {
        if (value.isEmpty()) return "";
        validateRelativePath(value);
        return companion.toAbsolutePath().getParent().resolve(value).normalize().toString();
    }

    /** Serialize only non-secret, already selected mapping and cipher settings. */
    public String serialize() {
        return (format.isEmpty() ? "" : "format=" + format + "\n") +
            (language.isEmpty() ? "" : "language=" + language + "\ncompiler=" + compiler + "\n") +
            "headerSize=" + headerSize + "\n" +
            (payloadAddress.isEmpty() ? "" : "payloadAddress=" + payloadAddress + "\n") +
            (entryAddress.isEmpty() ? "" : "entryAddress=" + entryAddress + "\n") +
            "executable=" + executable + "\n" +
            "applyProcessorLabels=" + applyProcessorLabels + "\n" +
            "anchorProcessorLabels=" + anchorProcessorLabels + "\n" +
            (encryptionAlgorithm.isEmpty() ? "" : "encryptionAlgorithm=" + encryptionAlgorithm + "\n");
    }

    private static BigInteger address(String value) throws IOException {
        String digits = value.replaceFirst("^0[xX]", "");
        if (!digits.matches("[0-9a-fA-F]{1,16}")) throw new IOException("Invalid hexadecimal address in import defaults");
        return new BigInteger(digits, 16);
    }
}
