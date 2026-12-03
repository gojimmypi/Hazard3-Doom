/* WolfBootInspect.java
 *
 * Inspect standalone wolfBoot firmware manifests and extract original
 * payloads.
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

package wolfboot.cli;

import java.io.IOException;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import wolfboot.format.WolfBootDigestVerifier;
import wolfboot.format.WolfBootImage;
import wolfboot.format.WolfBootParser;
import wolfboot.format.WolfBootSignatureVerifier;
import wolfboot.io.FileSource;
import wolfboot.io.WolfBootDecrypt;
import wolfboot.io.WolfBootImportDefaults;

/** Small standalone inspector; no Ghidra runtime or third-party dependencies. */
public final class WolfBootInspect {
    private WolfBootInspect() { }
    public static void main(String[] args) {
        try {
            run(args);
        } catch (IOException | IllegalArgumentException e) {
            System.err.println("wolfboot-inspect: " + e.getMessage());
            System.exit(1);
        }
    }
    private static void run(String[] args) throws IOException {
        if (args.length == 0) {
            throw new IllegalArgumentException("Usage: WolfBootInspect IMAGE [--ghidra-config FILE] [--use-profile-paths] [--header-size BYTES] [--extract NEW_FILE] [--verify-digest] [--verify-signature PUBLIC_KEY] [--decrypt MODE --decrypt-key KEY_FILE --decrypted-image NEW_FILE]");
        }
        int header = 0;
        Path out = null;
        Path key = null;
        boolean verify = false;
        boolean useProfilePaths = false;
        String selection = null;
        Path config = null;
        Path secret = null;
        Path decrypted = null;
        for (int i = 1; i < args.length; i++) {
            String option = args[i];
            if (option.equals("--use-profile-paths")) {
                if (useProfilePaths) throw new IllegalArgumentException("Duplicate profile path approval");
                useProfilePaths = true;
                continue;
            }
            if (option.equals("--verify-digest")) {
                if (verify) throw new IllegalArgumentException("Duplicate verification flag");
                verify = true;
                continue;
            }
            if (i + 1 >= args.length) throw new IllegalArgumentException("Missing value: " + option);
            switch (option) {
                case "--header-size" -> {
                    if (header != 0) throw new IllegalArgumentException("Duplicate header size");
                    header = Integer.decode(args[++i]);
                    if (header <= 0) throw new IllegalArgumentException("Header size must be positive");
                }
                case "--verify-signature" -> {
                    if (key != null) throw new IllegalArgumentException("Duplicate public key");
                    key = Path.of(args[++i]);
                }
                case "--decrypt" -> {
                    if (selection != null) throw new IllegalArgumentException("Duplicate encryption mode");
                    selection = args[++i];
                }
                case "--ghidra-config" -> {
                    if (config != null) throw new IllegalArgumentException("Duplicate Ghidra configuration");
                    config = Path.of(args[++i]);
                }
                case "--decrypt-key" -> {
                    if (secret != null) throw new IllegalArgumentException("Duplicate encryption key file");
                    secret = Path.of(args[++i]);
                }
                case "--decrypted-image" -> {
                    if (decrypted != null) throw new IllegalArgumentException("Duplicate decrypted image path");
                    decrypted = Path.of(args[++i]);
                }
                case "--extract" -> {
                    if (out != null) throw new IllegalArgumentException("Duplicate output path");
                    out = Path.of(args[++i]);
                }
                default -> throw new IllegalArgumentException("Unknown option: " + args[i]);
            }
        }
        boolean decrypting = selection != null || secret != null || decrypted != null;
        if (useProfilePaths && config == null) throw new IllegalArgumentException("--use-profile-paths requires --ghidra-config");
        if (config != null) {
            WolfBootImportDefaults defaults;
            try { defaults = WolfBootImportDefaults.readFile(config, decrypting); }
            catch (WolfBootImportDefaults.FormatMismatchException e) {
                if (!useProfilePaths || decrypting) throw e;
                defaults = WolfBootImportDefaults.readFile(config, true);
                decrypting = true;
            }
            if (useProfilePaths) {
                if (key == null && !defaults.trustedPublicKeyFile().isEmpty())
                    key = Path.of(WolfBootImportDefaults.resolveFilePath(config, defaults.trustedPublicKeyFile()));
                if (secret == null && !defaults.symmetricKeyFile().isEmpty())
                    secret = Path.of(WolfBootImportDefaults.resolveFilePath(config, defaults.symmetricKeyFile()));
                if (decrypted == null && !defaults.exportDecryptedImage().isEmpty())
                    decrypted = Path.of(WolfBootImportDefaults.resolveFilePath(config, defaults.exportDecryptedImage()));
                decrypting = decrypting || secret != null || decrypted != null;
            }
            if (header == 0 && !defaults.headerSize().equals("auto")) header = Integer.parseInt(defaults.headerSize());
            if (decrypting && selection == null) selection = defaults.encryptionAlgorithm();
        }
        if (decrypting) {
            if (selection == null || secret == null || decrypted == null || header == 0 || out != null) {
                throw new IllegalArgumentException("Decryption requires --decrypt MODE --decrypt-key KEY_FILE " +
                    "--decrypted-image NEW_FILE and explicit --header-size; --extract is not allowed");
            }
            var mode = WolfBootDecrypt.Mode.resolve(selection, Files.size(secret));
            var result = WolfBootDecrypt.decrypt(Path.of(args[0]), mode, secret, header, key, decrypted);
            System.out.println("Decryption: COMPLETED (" + result.mode() + ")");
            System.out.printf("Ciphertext: %d bytes; plaintext: %d bytes%n",
                result.ciphertextSize(), result.plaintextSize());
            System.out.println("Digest ranges refer to decrypted plaintext file offsets");
            System.out.println(result.verification().digest().describe());
            System.out.println(result.verification().signature().describe() + "\nBoot authorization: NOT CHECKED");
            System.out.println("Decrypted image: " + decrypted);
            return;
        }
        try (FileSource source = new FileSource(Path.of(args[0]))) {
            WolfBootImage image = WolfBootParser.parse(source, header);
            System.out.printf("Header: %d bytes (%s)%nPayload: %d bytes%n", image.headerSize(),
                image.inferredHeader() ? "inferred; standalone file assumed" : "explicit", image.payloadSize());
            for (var field : image.fields()) {
                System.out.printf("0x%08X  0x%04X  %-25s %5d  %s%n", field.offset(), field.type(),
                    field.name(), field.length(), field.description());
            }
            for (String warning : image.warnings()) System.out.println("WARNING: " + warning);
            var verification = verify || key != null ? WolfBootSignatureVerifier.verify(source, image, key) : null;
            var result = verification == null ? null : verification.digest();
            var signature = verification == null ? WolfBootSignatureVerifier.notChecked() : verification.signature();
            System.out.println(result == null ? "Integrity: NOT CHECKED" : result.describe());
            System.out.println(signature.describe() + "\nBoot authorization: NOT CHECKED");
            if (key != null && signature.status() != WolfBootSignatureVerifier.Status.VERIFIED) {
                throw new IOException("Requested signature verification did not succeed; extraction not attempted");
            }
            if (result != null && result.status() != WolfBootDigestVerifier.Status.MATCH) {
                throw new IOException("Requested digest verification did not match; extraction not attempted");
            }
            if (out != null) {
                if (image.inferredHeader()) throw new IllegalArgumentException("Extraction requires explicit --header-size");
                // CREATE_NEW also refuses to overwrite the source or an existing output.
                try (OutputStream output = Files.newOutputStream(out, StandardOpenOption.CREATE_NEW,
                        StandardOpenOption.WRITE)) {
                    long remaining = image.payloadSize();
                    long offset = image.headerSize();
                    while (remaining > 0) {
                        int count = (int) Math.min(remaining, 65536);
                        output.write(source.read(offset, count));
                        offset += count;
                        remaining -= count;
                    }
                }
                System.out.println("Extracted: " + out);
            }
        }
    }
}
