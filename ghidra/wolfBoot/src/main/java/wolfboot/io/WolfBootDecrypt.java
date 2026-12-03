/* WolfBootDecrypt.java
 *
 * Decrypt standalone wolfBoot update packages before verified export.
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
import java.io.RandomAccessFile;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.GeneralSecurityException;
import java.util.Arrays;
import java.util.List;
import java.util.function.ToIntFunction;
import javax.crypto.Cipher;
import javax.crypto.spec.ChaCha20ParameterSpec;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import wolfboot.format.WolfBootDigestVerifier;
import wolfboot.format.WolfBootFormat;
import wolfboot.format.WolfBootParser;
import wolfboot.format.WolfBootSignatureVerifier;

/** Explicit offline decryption of complete, ordinary sign-tool update packages. */
public final class WolfBootDecrypt {
    private static final int CHUNK = 65536;
    // The pinned signer stores the signed image size in a uint32_t.
    private static final long MAX_SIGNED_SIZE = 0xffffffffL;

    public enum Mode {
        CHACHA20("chacha20", 32, 12, 1, "ChaCha20", "ChaCha20", iv -> new ChaCha20ParameterSpec(iv, 0)),
        AES128("aes128", 16, 16, 16, "AES/CTR/NoPadding", "AES", IvParameterSpec::new),
        AES256("aes256", 32, 16, 16, "AES/CTR/NoPadding", "AES", IvParameterSpec::new);

        private final String name;
        private final int keySize;
        private final int ivSize;
        private final int alignment;
        private final String transformation;
        private final String keyAlgorithm;
        private final java.util.function.Function<byte[], java.security.spec.AlgorithmParameterSpec> parameters;
        Mode(String name, int keySize, int ivSize, int alignment, String transformation, String keyAlgorithm,
                java.util.function.Function<byte[], java.security.spec.AlgorithmParameterSpec> parameters) {
            this.name = name;
            this.keySize = keySize;
            this.ivSize = ivSize;
            this.alignment = alignment;
            this.transformation = transformation;
            this.keyAlgorithm = keyAlgorithm;
            this.parameters = parameters;
        }
        public static Mode parse(String name) {
            for (Mode mode : values()) if (mode.name.equals(name)) return mode;
            throw new IllegalArgumentException("Expected encryption mode: " + String.join(", ", ids()));
        }
        public static List<String> ids() {
            return Arrays.stream(values()).map(Mode::toString).toList();
        }
        public static Mode resolve(String selection, long size) {
            if (selection.equals("auto")) return uniqueCandidate(List.of(values()), Mode::keyMaterialSize, size);
            Mode mode = parse(selection);
            if (size != mode.keyMaterialSize()) throw new IllegalArgumentException("Wrong encryption key/IV file length for " + mode);
            return mode;
        }
        public int alignment() { return alignment; }
        public int keyMaterialSize() { return keySize + ivSize; }
        @Override public String toString() { return name; }
    }

    /** Shared selection rule, testable with synthetic future registry entries. */
    public static <T> T uniqueCandidate(List<T> registry, ToIntFunction<T> keySize, long size) {
        var candidates = registry.stream().filter(m -> keySize.applyAsInt(m) == size).toList();
        if (candidates.isEmpty()) throw new IllegalArgumentException("No supported encryption mode for key/IV file length " + size);
        if (candidates.size() != 1) throw new IllegalArgumentException("Ambiguous encryption mode for key/IV file length " + size + ": " + candidates + "; select an explicit algorithm");
        return candidates.get(0);
    }

    public record Result(Mode mode, long ciphertextSize, long plaintextSize,
            WolfBootSignatureVerifier.Verification verification) { }

    private WolfBootDecrypt() { }

    /**
     * Decrypt to a private staging file, verify that snapshot, then publish a new
     * plaintext image. Use a private output
     * directory; the caller must keep input and key files stable during use.
     */
    public static Result decrypt(Path input, Mode mode, Path secret, int headerSize,
            Path publicKey, Path output) throws IOException {
        if (!Files.isRegularFile(input)) {
            throw new IOException("Encrypted image must be a regular file");
        }
        try (FileSource source = new FileSource(input)) {
            return decrypt(source, mode, secret, headerSize, publicKey, output);
        }
    }

    /** Decrypt a random-access source (including a Ghidra ByteProvider adapter).
     * The caller owns the source and may implement cancellation in its reads.
     */
    public static Result decrypt(WolfBootParser.Source input, Mode mode, Path secret,
            int headerSize, Path publicKey, Path output) throws IOException {
        if (headerSize < 8 || headerSize > 65535) {
            throw new IllegalArgumentException("Decryption requires an explicit header size from 8 to 65535");
        }
        Path target = output.toAbsolutePath();
        if (Files.exists(target, LinkOption.NOFOLLOW_LINKS)) {
            throw new IOException("Decrypted output already exists; choose a new filename");
        }
        if (!Files.isRegularFile(secret)) {
            throw new IOException("Encryption key/IV must be a regular file");
        }
        long size = input.length();
        if (size <= headerSize || size > MAX_SIGNED_SIZE + mode.alignment - 1 ||
                size % mode.alignment != 0) {
            throw new IOException("Invalid encrypted image length for selected mode");
        }
        // Only the required number of bytes plus one are read from the secret file.
        byte[] material;
        try (var in = Files.newInputStream(secret)) {
            material = in.readNBytes(mode.keySize + mode.ivSize + 1);
        }
        Path staged = null;
        try {
            if (material.length != mode.keySize + mode.ivSize) {
                throw new IOException("Wrong encryption key/IV file length for " + mode);
            }
            Cipher cipher = init(mode, material);
            // Request owner-only POSIX permissions where supported. Windows
            // requires a directory with a suitably restrictive inherited ACL.
            Path parent = target.getParent();
            if (Files.getFileStore(parent).supportsFileAttributeView("posix")) {
                staged = Files.createTempFile(parent, ".wolfboot-decrypt-", ".tmp",
                    PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            } else {
                staged = Files.createTempFile(parent, ".wolfboot-decrypt-", ".tmp");
            }
            stream(input, staged, size, cipher);
            long plainSize = validateAndTrim(staged, mode, headerSize, size);
            WolfBootSignatureVerifier.Verification verification;
            try (FileSource source = new FileSource(staged)) {
                WolfBootParser.Source checked = new WolfBootParser.Source() {
                    @Override public long length() throws IOException {
                        if (input.length() != size) throw new IOException("Encrypted input length changed");
                        return source.length();
                    }
                    @Override public byte[] read(long offset, int length) throws IOException {
                        if (input.length() != size) throw new IOException("Encrypted input length changed");
                        return source.read(offset, length);
                    }
                };
                var image = WolfBootParser.parse(checked, headerSize);
                verification = WolfBootSignatureVerifier.verify(checked, image, publicKey);
            }
            if (verification.digest().status() != WolfBootDigestVerifier.Status.MATCH) {
                throw verificationFailure(verification);
            }
            if (publicKey != null && verification.signature().status() != WolfBootSignatureVerifier.Status.VERIFIED) {
                throw verificationFailure(verification);
            }
            // Same-directory move, without REPLACE_EXISTING. No output is
            // published before the staged plaintext has passed verification.
            if (input.length() != size) throw new IOException("Encrypted input length changed");
            Files.move(staged, target);
            staged = null;
            return new Result(mode, size, plainSize, verification);
        } catch (GeneralSecurityException e) {
            throw new IOException("Decryption provider failed", e);
        } finally {
            Arrays.fill(material, (byte) 0);
            if (staged != null) Files.deleteIfExists(staged);
        }
    }

    private static IOException verificationFailure(WolfBootSignatureVerifier.Verification verification) {
        return new IOException(verification.digest().describe() + "\n" + verification.signature().describe() +
            "\nBoot authorization: NOT CHECKED\nDecrypted image not exported");
    }

    private static Cipher init(Mode mode, byte[] material) throws GeneralSecurityException {
        byte[] key = Arrays.copyOfRange(material, 0, mode.keySize);
        byte[] iv = Arrays.copyOfRange(material, mode.keySize, material.length);
        try {
            Cipher cipher = Cipher.getInstance(mode.transformation);
            cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, mode.keyAlgorithm), mode.parameters.apply(iv));
            return cipher;
        } finally {
            Arrays.fill(key, (byte) 0);
            Arrays.fill(iv, (byte) 0);
        }
    }

    private static void stream(WolfBootParser.Source input, Path staged, long expected, Cipher cipher)
            throws IOException, GeneralSecurityException {
        long total = 0;
        try (var out = Files.newOutputStream(staged)) {
            while (total < expected) {
                int count = (int) Math.min(CHUNK, expected - total);
                byte[] buffer = input.read(total, count);
                if (buffer.length != count) throw new IOException("Short encrypted input read");
                byte[] plain = cipher.update(buffer);
                if (plain != null) {
                    try { out.write(plain); } finally { Arrays.fill(plain, (byte) 0); }
                }
                total += count;
            }
            if (input.length() != expected) {
                throw new IOException("Encrypted input length changed during decryption");
            }
            byte[] plain = cipher.doFinal();
            try { out.write(plain); } finally { Arrays.fill(plain, (byte) 0); }
        }
        if (Files.size(staged) != expected) throw new IOException("Unexpected decrypted length");
    }

    private static long validateAndTrim(Path staged, Mode mode, int headerSize, long size)
            throws IOException {
        try (RandomAccessFile file = new RandomAccessFile(staged.toFile(), "rw")) {
            byte[] prefix = new byte[8];
            file.readFully(prefix);
            if (prefix[0] != 'W' || prefix[1] != 'O' || prefix[2] != 'L' || prefix[3] != 'F') {
                throw new IOException("Decrypted WOLF magic missing; check mode, key and IV");
            }
            long payloadSize = WolfBootFormat.u32(prefix, 4);
            long plainSize = headerSize + payloadSize;
            long pad = (mode.alignment - plainSize % mode.alignment) % mode.alignment;
            if (payloadSize == 0 || plainSize > MAX_SIGNED_SIZE || plainSize + pad != size) {
                throw new IOException("Decrypted length does not match header, payload and expected padding");
            }
            file.seek(plainSize);
            for (long i = 0; i < pad; i++) {
                if (file.read() != 0xff) throw new IOException("Invalid decrypted AES padding (expected FF)");
            }
            file.setLength(plainSize);
            return plainSize;
        }
    }
}
