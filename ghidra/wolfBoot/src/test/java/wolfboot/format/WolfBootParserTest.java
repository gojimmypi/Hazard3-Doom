/* WolfBootParserTest.java
 *
 * Exercise the standalone parser and generate synthetic regression fixtures.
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

package wolfboot.format;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Arrays;
import java.util.Random;
import wolfboot.io.WolfBootDecrypt;
import wolfboot.io.WolfBootImportDefaults;
import java.util.List;
import javax.crypto.Cipher;
import javax.crypto.spec.ChaCha20ParameterSpec;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** Dependency-free regression harness. Includes synthetic fixtures and a recorded upstream-signed image. */
public final class WolfBootParserTest {
    private static int passed;
    private static final byte[] PAYLOAD = {0x13, 0, 0, 0, 0x6f, 0, 0, 0};
    private static final class Fixture {
        final byte[] bytes;
        final int header;
        int p = 8;
        Fixture(int header) {
            this(header, PAYLOAD);
        }
        Fixture(int header, byte[] payload) {
            this.header = header;
            bytes = new byte[header + payload.length];
            Arrays.fill(bytes, 0, header, (byte) 0xff);
            System.arraycopy(new byte[] {'W','O','L','F'}, 0, bytes, 0, 4);
            put32(bytes, 4, payload.length);
            System.arraycopy(payload, 0, bytes, header, payload.length);
        }
        Fixture field(int tag, byte[] value) {
            if ((p & 1) != 0) p++;
            put16(bytes, p, tag);
            put16(bytes, p + 2, value.length);
            System.arraycopy(value, 0, bytes, p + 4, value.length);
            p += 4 + value.length;
            return this;
        }
        Fixture standard(int type, int digest, int signature) {
            field(1, new byte[] {1,0,0,0});
            field(2, new byte[8]);
            field(4, new byte[] {(byte)type, (byte)(type >>> 8)});
            field(digest, new byte[digest == 3 ? 32 : 48]);
            if (signature != 0) field(0x20, new byte[signature]);
            return this;
        }
    }
    private static void put16(byte[] b, int p, int n) {
        b[p] = (byte)n;
        b[p + 1] = (byte)(n >>> 8);
    }
    private static void put32(byte[] b, int p, long n) {
        put16(b,p,(int)n);
        put16(b,p+2,(int)(n >>> 16));
    }
    private static WolfBootParser.Source source(byte[] b) {
        return new WolfBootParser.Source() {
            public long length() { return b.length; }
            public byte[] read(long offset, int len) {
                if (offset < 0 || offset + len > b.length) throw new AssertionError("Out of bounds read");
                return Arrays.copyOfRange(b,(int)offset,(int)offset+len);
            }
        };
    }
    private static WolfBootImage parse(byte[] b, int header) throws IOException {
        return WolfBootParser.parse(source(b), header);
    }
    private static void check(boolean condition, String name) {
        if (!condition) throw new AssertionError(name);
        passed++;
    }
    private static void reject(byte[] b, int header, String name) throws IOException {
        try { parse(b,header); }
        catch (WolfBootParser.FormatException e) { passed++; return; }
        throw new AssertionError("Accepted invalid fixture: " + name);
    }
    private static void testSignedFixture() throws Exception {
        byte[] bytes = Files.readAllBytes(Path.of("src/test/fixtures/riscv32-signed.bin"));
        String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
        check(hash.equals("6a9602049b8b7e9ef297bb6e23dfd5687c99ce622fdbe8393aac9c1ad2385ce7"),
            "signed fixture provenance hash");
        var image = parse(bytes, 0);
        check(image.inferredHeader() && image.headerSize() == 256 && image.payloadSize() == 8,
            "signed fixture inferred layout");
        var explicit = parse(bytes, 256);
        check(!explicit.inferredHeader() && explicit.payloadSize() == 8, "signed fixture explicit layout");
        check(image.imageType() == 0x0101 && image.allowsRawCode(), "signed fixture image type");
        check(image.fields().size() == 6 && image.warnings().isEmpty(), "signed fixture field count");
        check(image.first(1).orElseThrow().description().equals("version 1"), "signed fixture version");
        check(image.first(2).orElseThrow().description().equals("1796161138 (raw timestamp seconds)"),
            "signed fixture timestamp");
        check(image.first(0x10).orElseThrow().offset() == 0x2c &&
            image.first(0x10).orElseThrow().length() == 32, "signed fixture public key digest");
        check(image.first(3).orElseThrow().offset() == 0x54 &&
            image.first(3).orElseThrow().description().equals(
                "7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae"),
            "signed fixture stored digest");
        check(image.first(0x20).orElseThrow().offset() == 0x7c &&
            image.first(0x20).orElseThrow().length() == 64, "signed fixture signature field");
        check(Arrays.equals(Arrays.copyOfRange(bytes, image.headerSize(), bytes.length), PAYLOAD),
            "signed fixture exact payload");
    }

    private static void writeArchitectureFixture(Path dir, String name, String hex) throws IOException {
        byte[] payload = HexFormat.of().parseHex(hex);
        // Synthetic manifest; the digest and signature are placeholders.
        Fixture fixture = new Fixture(256, payload).standard(0x0101, 3, 64);
        Files.write(dir.resolve(name + "-synthetic.bin"), fixture.bytes);
        Files.write(dir.resolve(name + "-payload.bin"), payload);
    }

    private static WolfBootDigestVerifier.Result verify(byte[] bytes, int header) throws IOException {
        return WolfBootDigestVerifier.verify(source(bytes), parse(bytes, header));
    }

    private static void testDigestVerification() throws Exception {
        var match = WolfBootDigestVerifier.Status.MATCH;
        var mismatch = WolfBootDigestVerifier.Status.MISMATCH;
        var unsupported = WolfBootDigestVerifier.Status.UNSUPPORTED;
        var error = WolfBootDigestVerifier.Status.ERROR;
        byte[] bytes = Files.readAllBytes(Path.of("src/test/fixtures/riscv32-signed.bin"));
        var result = verify(bytes, 256);
        check(result.status() == match && result.algorithm().equals("SHA-256"), "genuine digest match");
        check(result.expected().equals(result.computed()) && result.computed().equals(
            "7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae"), "known digest");
        check(result.ranges().equals(java.util.List.of(new WolfBootDigestVerifier.Range(0, 0x54),
            new WolfBootDigestVerifier.Range(0x100, 0x108))), "exact hash ranges");
        check(result.equals(verify(bytes, 0)), "inferred verification agrees");
        for (int offset : new int[] {0x100, 0x0c, 0x30, 0x58}) {
            byte[] changed = bytes.clone(); changed[offset] ^= 1;
            check(verify(changed, 256).status() == mismatch, "covered byte or stored digest " + offset);
        }
        byte[] padding = bytes.clone(); padding[0x11] = 0x7f;
        check(verify(padding, 256).status() != match, "changed covered alignment padding");
        byte[] signature = bytes.clone(); signature[0x80] ^= 1;
        check(verify(signature, 256).status() == match, "excluded signature is not authenticated");
        // A valid zero end marker in excluded padding does not change the digest.
        byte[] end = bytes.clone(); put16(end, 0xc0, 0);
        check(verify(end, 256).status() == match, "excluded end marker");
        check(verify(new Fixture(256).standard(0x0101, 3, 64).field(3, new byte[32]).bytes, 256)
            .status() == unsupported, "duplicate digest declined");
        for (int tag : new int[] {0x13, 0x14}) {
            var other = verify(new Fixture(256).standard(0x0101, tag, 64).bytes, 256);
            check(other.status() == unsupported && other.algorithm().equals(tag == 0x13 ? "SHA3-384" : "SHA-384"),
                "unvalidated algorithm " + tag);
        }
        for (int type : new int[] {0x0181, 0x01d1, 0x0121}) {
            check(verify(new Fixture(256).standard(type, 3, 64).bytes, 256).status() == unsupported,
                "unsupported feature " + type);
        }
        check(verify(new Fixture(256).standard(0x0101, 3, 64).field(0x22, new byte[64]).bytes, 256)
            .status() == unsupported, "secondary signature declined");
        check(verify(new Fixture(256).standard(0x0101, 3, 64).field(0x40, new byte[2]).bytes, 256)
            .status() == unsupported, "metadata after digest declined");
        byte[] badLength = bytes.clone(); put16(badLength, 0x56, 31);
        reject(badLength, 256, "invalid digest length");
        var image = parse(bytes, 256);
        for (int failure = 0; failure < 4; failure++) {
            final int mode = failure;
            var failing = new WolfBootParser.Source() {
                private boolean payloadRead;
                public long length() { return bytes.length + (mode == 2 && payloadRead ? 1 : 0); }
                public byte[] read(long offset, int length) throws IOException {
                    if (offset >= 256) {
                        payloadRead = true;
                        if (mode == 0) return new byte[length - 1];
                        if (mode == 1) throw new IOException("Injected failure");
                    }
                    byte[] copy = Arrays.copyOfRange(bytes, (int) offset, (int) offset + length);
                    if (mode == 3 && payloadRead && offset == 0) copy[12] ^= 1;
                    return copy;
                }
            };
            check(WolfBootDigestVerifier.verify(failing, image).status() == error, "source failure " + failure);
        }
        check(WolfBootDigestVerifier.verify(source(signature), image).status() == error, "stale manifest");
        check(WolfBootDigestVerifier.verify(source(Arrays.copyOf(bytes, bytes.length - 1)), image).status() == error,
            "source length changed");

        // Virtual payload: no large fixture allocation; every read is bounded.
        int payloadSize = 8 * 1024 * 1024 + 17;
        byte[] header = Arrays.copyOf(bytes, 256);
        put32(header, 4, payloadSize);
        var hash = MessageDigest.getInstance("SHA-256");
        hash.update(header, 0, 0x54);
        byte[] block = new byte[8192];
        for (int remaining = payloadSize; remaining > 0;) {
            int n = Math.min(remaining, block.length);
            hash.update(block, 0, n); remaining -= n;
        }
        System.arraycopy(hash.digest(), 0, header, 0x58, 32);
        var virtual = new WolfBootParser.Source() {
            public long length() { return 256L + payloadSize; }
            public byte[] read(long offset, int length) {
                if (length > 65536 || offset < 0 || offset + length > length()) {
                    throw new AssertionError("Unbounded or out-of-range read");
                }
                if (offset < 256) {
                    if (offset + length > 256) throw new AssertionError("Read crosses ranges");
                    return Arrays.copyOfRange(header, (int) offset, (int) offset + length);
                }
                return new byte[length];
            }
        };
        check(WolfBootDigestVerifier.verify(virtual, WolfBootParser.parse(virtual, 256)).status() == match,
            "bounded virtual payload with partial final chunk");
        testDigestCli(bytes);
    }

    private static void testDigestCli(byte[] bytes) throws Exception {
        Path dir = Files.createTempDirectory("wolfboot-digest-test-");
        Path input = dir.resolve("signed image.bin");
        Path output = dir.resolve("extracted payload.bin");
        try {
            Files.write(input, bytes);
            var verified = cliResult(input, "--verify-digest");
            check(verified.exit() == 0 && verified.output().contains("Integrity: MATCH (SHA-256)") &&
                verified.output().contains("Authenticity: NOT CHECKED") &&
                verified.output().contains("Boot authorization: NOT CHECKED") &&
                verified.output().contains("Digest range: [0x0, 0x54)") &&
                verified.output().contains("Digest range: [0x100, 0x108)"), "CLI digest metadata");
            check(cli(input, "--verify-digest", "--header-size", "256", "--extract", output.toString()) == 0 &&
                Arrays.equals(Files.readAllBytes(output), PAYLOAD), "verified extraction");
            check(cli(input, "--verify-digest", "--header-size", "256", "--extract", output.toString()) != 0 &&
                Arrays.equals(Files.readAllBytes(output), PAYLOAD), "existing extraction protected");
            check(cli(input, "--verify-digest", "--header-size", "256", "--extract", input.toString()) != 0 &&
                Arrays.equals(Files.readAllBytes(input), bytes), "source protected");
            Files.delete(output);
            byte[] changed = bytes.clone(); changed[256] ^= 1; Files.write(input, changed);
            var failed = cliResult(input, "--verify-digest", "--header-size", "256", "--extract", output.toString());
            check(failed.exit() != 0 && failed.output().contains("Integrity: MISMATCH (SHA-256)") &&
                !Files.exists(output), "failed verification prevents extraction");
            check(cli(input, "--header-size", "256", "--extract", output.toString()) == 0 &&
                Arrays.equals(Files.readAllBytes(output), Arrays.copyOfRange(changed, 256, 264)), "legacy extraction");
            check(cli(input, "--verify-digest", "--verify-digest") != 0, "duplicate flag");
            check(cli(input, "--header-size") != 0, "missing option value");
        } finally {
            Files.deleteIfExists(output); Files.deleteIfExists(input); Files.deleteIfExists(dir);
        }
    }

    private static final String SIGNATURE_FIXTURE_HASH =
        "db956f0341c9dae5ca1f56d31ce5fed3d202b72aecb3dc65d6de8ccadc154905";
    private static final String SIGNATURE_KEY_HASH =
        "f090a40cb2fe1937d1d9e7d479d9520a39937c5a0098abef04f858dd7fe67d0e";
    // RFC 8032 section 7.1 test 1 public key, not its private seed.
    private static final byte[] WRONG_PUBLIC_KEY = HexFormat.of().parseHex(
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a");

    private static WolfBootSignatureVerifier.Verification signature(byte[] bytes, int header, Path key)
            throws IOException {
        return WolfBootSignatureVerifier.verify(source(bytes), parse(bytes, header), key);
    }

    private static void refreshDigest(byte[] bytes) throws Exception {
        var hash = MessageDigest.getInstance("SHA-256");
        hash.update(bytes, 0, 0x54);
        hash.update(bytes, 256, bytes.length - 256);
        System.arraycopy(hash.digest(), 0, bytes, 0x58, 32);
    }

    private static byte[] corruptedSignature(byte[] bytes) {
        byte[] changed = bytes.clone(); changed[0x80] ^= 1;
        return changed;
    }

    private static byte[] changedPayload(byte[] bytes) {
        byte[] changed = bytes.clone(); changed[0x102] ^= 0x10;
        return changed;
    }

    private static void testSignatureVerification(String[] args) throws Exception {
        var verified = WolfBootSignatureVerifier.Status.VERIFIED;
        var wrongKey = WolfBootSignatureVerifier.Status.KEY_MISMATCH;
        var invalid = WolfBootSignatureVerifier.Status.INVALID_SIGNATURE;
        var integrityFailed = WolfBootSignatureVerifier.Status.INTEGRITY_FAILED;
        var unsupported = WolfBootSignatureVerifier.Status.UNSUPPORTED;
        var error = WolfBootSignatureVerifier.Status.ERROR;
        var notChecked = WolfBootSignatureVerifier.Status.NOT_CHECKED;
        Path fixtures = Path.of("src/test/fixtures");
        Path key = fixtures.resolve("ed25519-test-public.bin");
        Path spki = fixtures.resolve("ed25519-test-public-spki.bin");
        Path input = fixtures.resolve("ed25519-openssl-signed.bin");
        byte[] bytes = Files.readAllBytes(input);
        var hash = MessageDigest.getInstance("SHA-256");
        check(HexFormat.of().formatHex(hash.digest(bytes)).equals(SIGNATURE_FIXTURE_HASH), "signature fixture hash");
        check(HexFormat.of().formatHex(hash.digest(Files.readAllBytes(key))).equals(SIGNATURE_KEY_HASH), "public fixture hash");
        var positive = signature(bytes, 256, key);
        check(positive.signature().status() == verified && positive.signature().keyDigest().equals(SIGNATURE_KEY_HASH) &&
            positive.digest().status() == WolfBootDigestVerifier.Status.MATCH, "independent Ed25519 signature");
        check(positive.equals(signature(bytes, 0, key)), "inferred signature verification");
        check(positive.equals(signature(bytes, 256, spki)), "SPKI and raw key agree");
        check(signature(bytes, 256, null).signature().status() == notChecked, "no implicit key selection");
        byte[] genuine = Files.readAllBytes(fixtures.resolve("riscv32-signed.bin"));
        check(signature(genuine, 256, null).signature().status() == notChecked, "upstream fixture has no supplied key");
        check(signature(genuine, 256, key).signature().status() == wrongKey, "upstream fixture rejects unrelated key");
        var badSignature = signature(corruptedSignature(bytes), 256, key);
        check(badSignature.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            badSignature.signature().status() == invalid, "signature-only mutation preserves digest match");
        byte[] tampered = changedPayload(bytes);
        check(signature(tampered, 256, key).signature().status() == integrityFailed, "payload tampering stops signature check");
        refreshDigest(tampered);
        var rehashed = signature(tampered, 256, key);
        check(rehashed.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            rehashed.signature().status() == invalid, "recomputed attacker digest is not authentic");
        byte[] changed = bytes.clone(); changed[12] ^= 1;
        check(signature(changed, 256, key).signature().status() == integrityFailed, "covered header mutation");
        refreshDigest(changed);
        check(signature(changed, 256, key).signature().status() == invalid, "rehashed header mutation");
        changed = bytes.clone(); changed[0x30] ^= 1; refreshDigest(changed);
        check(signature(changed, 256, key).signature().status() == wrongKey, "rehashed key hint mutation");
        changed = bytes.clone(); changed[0x58] ^= 1;
        check(signature(changed, 256, key).signature().status() == integrityFailed, "stored digest mutation");
        changed = bytes.clone(); Arrays.fill(changed, 0xa0, 0xc0, (byte) 0xff);
        check(signature(changed, 256, key).signature().status() == invalid, "noncanonical signature scalar");
        changed = bytes.clone(); put16(changed, 0xc0, 0);
        check(signature(changed, 256, key).signature().status() == verified, "excluded end marker is not authenticated");
        changed = bytes.clone(); put16(changed, 0x24, 0x0201); refreshDigest(changed);
        check(signature(changed, 256, key).signature().status() == unsupported, "different authentication algorithm");
        check(signature(new Fixture(256).standard(0x0101, 0x14, 64).bytes, 256, key).signature().status() == unsupported,
            "unvalidated digest algorithm");
        check(signature(new Fixture(256).standard(0x0101, 3, 64).field(0x20, new byte[64]).bytes, 256, key)
            .signature().status() == unsupported, "duplicate signature declined");
        check(signature(new Fixture(256).standard(0x0101, 3, 64).field(0x22, new byte[64]).bytes, 256, key)
            .signature().status() == unsupported, "hybrid signature declined");
        // Structurally parseable manifest with no key hint, but a matching digest.
        var missingHint = new Fixture(256).standard(0x0101, 3, 64);
        hash.update(missingHint.bytes, 0, 0x22); hash.update(PAYLOAD);
        System.arraycopy(hash.digest(), 0, missingHint.bytes, 0x26, 32);
        check(signature(missingHint.bytes, 256, key).signature().status() == unsupported, "missing key hint declined");
        changed = bytes.clone(); put16(changed, 0x7e, 63); changed[0xbf] = (byte) 0xff;
        check(signature(changed, 256, key).signature().status() == unsupported, "wrong signature length declined");
        var stale = WolfBootSignatureVerifier.verify(source(corruptedSignature(bytes)), parse(bytes, 256), key);
        check(stale.signature().status() == error, "source/manifest inconsistency cannot verify");

        Path dir = Files.createTempDirectory("wolfboot-signature-test-");
        Path other = dir.resolve("wrong key.bin");
        Path output = dir.resolve("extracted.bin");
        Path badInput = dir.resolve("bad image.bin");
        Path malformed = dir.resolve("malformed key.bin");
        try {
            Files.write(other, WRONG_PUBLIC_KEY);
            check(signature(bytes, 256, other).signature().status() == wrongKey, "wrong public key");
            check(signature(bytes, 256, malformed).signature().status() == error, "missing public key file");
            check(signature(bytes, 256, dir).signature().status() == error, "key path is directory");
            for (int length : new int[] {0, 31, 33, 44, 45, 64, 65536}) {
                Files.write(malformed, new byte[length]);
                check(signature(bytes, 256, malformed).signature().status() == error, "invalid public key file length/format " + length);
            }
            // Even a matching hint and forged signature must not accept the identity key.
            byte[] identity = new byte[32]; identity[0] = 1;
            Files.write(malformed, identity);
            changed = bytes.clone();
            System.arraycopy(hash.digest(identity), 0, changed, 0x30, 32);
            refreshDigest(changed);
            Arrays.fill(changed, 0x80, 0xc0, (byte) 0); changed[0x80] = 1;
            check(signature(changed, 256, malformed).signature().status() == error, "identity public key rejected");
            var cli = cliResult(input, "--verify-signature", key.toString());
            check(cli.exit() == 0 && cli.output().contains("Integrity: MATCH (SHA-256)") &&
                cli.output().contains("Authenticity: VERIFIED (Ed25519/SHA-256)") &&
                cli.output().contains("Boot authorization: NOT CHECKED"), "CLI signature status");
            check(cli(input, "--verify-digest", "--verify-signature", spki.toString(), "--header-size", "256",
                "--extract", output.toString()) == 0 && Arrays.equals(Files.readAllBytes(output), PAYLOAD),
                "verified signature extraction");
            Files.delete(output);
            check(cli(input, "--verify-signature", other.toString(), "--header-size", "256", "--extract",
                output.toString()) != 0 && !Files.exists(output), "wrong key prevents requested extraction");
            Files.write(badInput, corruptedSignature(bytes));
            var failure = cliResult(badInput, "--verify-signature", key.toString(), "--header-size", "256",
                "--extract", output.toString());
            check(failure.exit() != 0 && failure.output().contains("Authenticity: INVALID_SIGNATURE") &&
                failure.output().contains("Integrity: MATCH") && !Files.exists(output), "invalid signature CLI failure");
            Files.write(badInput, changedPayload(bytes));
            failure = cliResult(badInput, "--verify-signature", key.toString());
            check(failure.exit() != 0 && failure.output().contains("Authenticity: INTEGRITY_FAILED"), "tampered payload CLI failure");
            check(cli(input, "--verify-signature") != 0, "missing key option value");
            check(cli(input, "--verify-signature", key.toString(), "--verify-signature", key.toString()) != 0,
                "duplicate key option");
            check(cli(input, "--verify-signature", key.toString(), "--header-size", "256", "--extract",
                key.toString()) != 0 && HexFormat.of().formatHex(hash.digest(Files.readAllBytes(key))).equals(SIGNATURE_KEY_HASH),
                "public key file protected from extraction overwrite");
            if (args.length == 1) {
                Path generated = Path.of(args[0]);
                Files.write(generated.resolve("ed25519-wrong-public.bin"), WRONG_PUBLIC_KEY);
                Files.write(generated.resolve("ed25519-corrupt-signature.bin"), corruptedSignature(bytes));
                Files.write(generated.resolve("ed25519-tampered-payload.bin"), changedPayload(bytes));
            }
        } finally {
            Files.deleteIfExists(malformed); Files.deleteIfExists(badInput); Files.deleteIfExists(output);
            Files.deleteIfExists(other); Files.deleteIfExists(dir);
        }
    }

    private static void testUpstreamSignatureVerification() throws Exception {
        Path fixtures = Path.of("src/test/fixtures");
        Path input = fixtures.resolve("riscv32-signed.bin");
        Path key = fixtures.resolve("riscv32-signed-public.bin");
        byte[] bytes = Files.readAllBytes(input);
        byte[] raw = Files.readAllBytes(key);
        String fingerprint = "9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e";
        check(raw.length == 32, "upstream public key length");
        check(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(fingerprint),
            "upstream public key provenance hash");
        check(Arrays.equals(MessageDigest.getInstance("SHA-256").digest(raw),
            parse(bytes, 256).first(0x10).orElseThrow().value()), "upstream key hint matches recovered key");
        var positive = signature(bytes, 256, key);
        check(positive.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            positive.signature().status() == WolfBootSignatureVerifier.Status.VERIFIED &&
            positive.signature().keyDigest().equals(fingerprint), "genuine upstream Ed25519 signature");
        check(positive.equals(signature(bytes, 0, key)), "inferred upstream signature verification");
        var corrupt = signature(corruptedSignature(bytes), 256, key);
        check(corrupt.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            corrupt.signature().status() == WolfBootSignatureVerifier.Status.INVALID_SIGNATURE,
            "upstream signature-only corruption");
        byte[] tampered = changedPayload(bytes);
        var changed = signature(tampered, 256, key);
        check(changed.digest().status() == WolfBootDigestVerifier.Status.MISMATCH &&
            changed.signature().status() == WolfBootSignatureVerifier.Status.INTEGRITY_FAILED,
            "upstream payload tampering");
        refreshDigest(tampered);
        var rehashed = signature(tampered, 256, key);
        check(rehashed.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            rehashed.signature().status() == WolfBootSignatureVerifier.Status.INVALID_SIGNATURE,
            "upstream tampered payload with recomputed digest");
        var cli = cliResult(input, "--header-size", "256", "--verify-signature", key.toString());
        check(cli.exit() == 0 && cli.output().contains("Integrity: MATCH (SHA-256)") &&
            cli.output().contains("Authenticity: VERIFIED (Ed25519/SHA-256)") &&
            cli.output().contains("Supplied public key SHA-256: " + fingerprint) &&
            cli.output().contains("Boot authorization: NOT CHECKED"), "upstream signature CLI status");
    }

    private static void rejectEncrypted(Path input, WolfBootDecrypt.Mode mode, Path secret,
            int header, Path publicKey, Path output, String name) throws Exception {
        try {
            WolfBootDecrypt.decrypt(input, mode, secret, header, publicKey, output);
        } catch (IOException | IllegalArgumentException expected) {
            check(!Files.exists(output), name + ": no output on failure");
            return;
        }
        throw new AssertionError("Accepted invalid encrypted fixture: " + name);
    }

    private static void testEncryptedFirmware() throws Exception {
        Path fixtures = Path.of("src/test/fixtures");
        Path original = fixtures.resolve("riscv32-signed.bin");
        Path publicKey = fixtures.resolve("riscv32-signed-public.bin");
        Path wrongPublicKey = fixtures.resolve("ed25519-test-public.bin");
        byte[] plain = Files.readAllBytes(original);
        Path dir = Files.createTempDirectory("wolfboot-encryption-test-");
        Path out = dir.resolve("decrypted.bin");
        Path modified = dir.resolve("modified.bin");
        Path wrong = dir.resolve("wrong.bin");
        try {
            for (var mode : WolfBootDecrypt.Mode.values()) {
                Path input = fixtures.resolve("riscv32-" + mode + "-encrypted.bin");
                Path secret = fixtures.resolve(mode + "-test-key.bin");
                byte[] encrypted = Files.readAllBytes(input);
                byte[] material = Files.readAllBytes(secret);
                String expectedHash = switch (mode) {
                    case CHACHA20 -> "7332b55daa935db05348a319fe24b623fd8a2b02e51c969c9d4209b2ea56700c";
                    case AES128 -> "c3a9c5c7f6e9f7073ad5a8ac9610be89b7feec387caf4fb0d98e9e201541b50c";
                    case AES256 -> "69a3559f5bbf8f02b318b67470980d00274d9ce9a59185baf0a21bfb222706ca";
                };
                check(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(encrypted))
                    .equals(expectedHash), mode + " independent vector hash");
                var result = WolfBootDecrypt.decrypt(input, mode, secret, 256, publicKey, out);
                check(result.ciphertextSize() == (mode == WolfBootDecrypt.Mode.CHACHA20 ? 264 : 272) &&
                    result.plaintextSize() == plain.length && Arrays.equals(Files.readAllBytes(out), plain),
                    mode + " exact plaintext recovery");
                check(result.verification().digest().status() == WolfBootDigestVerifier.Status.MATCH &&
                    result.verification().signature().status() == WolfBootSignatureVerifier.Status.VERIFIED,
                    mode + " verified digest and upstream signature");
                try {
                    WolfBootDecrypt.decrypt(input, mode, secret, 256, publicKey, out);
                    throw new AssertionError("Overwrote output");
                } catch (IOException expected) {
                    check(Arrays.equals(Files.readAllBytes(out), plain), mode + " output overwrite protection");
                }
                Files.delete(out);
                result = WolfBootDecrypt.decrypt(input, mode, secret, 256, null, out);
                check(result.verification().signature().status() == WolfBootSignatureVerifier.Status.NOT_CHECKED,
                    mode + " digest-only does not establish authenticity");
                Files.delete(out);
                byte[] bad = material.clone(); bad[0] ^= 1; Files.write(wrong, bad);
                rejectEncrypted(input, mode, wrong, 256, publicKey, out, mode + " wrong key");
                bad = material.clone(); bad[bad.length - 1] ^= 1; Files.write(wrong, bad);
                rejectEncrypted(input, mode, wrong, 256, publicKey, out, mode + " wrong nonce/IV");
                Files.write(wrong, Arrays.copyOf(material, material.length - 1));
                rejectEncrypted(input, mode, wrong, 256, publicKey, out, mode + " short key file");
                Files.write(wrong, Arrays.copyOf(material, material.length + 1));
                rejectEncrypted(input, mode, wrong, 256, publicKey, out, mode + " oversized key file");
                rejectEncrypted(input, mode, secret, 0, publicKey, out, mode + " inferred header forbidden");
                rejectEncrypted(input, mode, secret, 255, publicKey, out, mode + " wrong header");
                rejectEncrypted(input, mode, secret, 256, wrongPublicKey, out, mode + " wrong signing key");
                bad = encrypted.clone(); bad[0x100] ^= 1; Files.write(modified, bad);
                rejectEncrypted(modified, mode, secret, 256, null, out, mode + " corrupt payload");
                bad = encrypted.clone(); bad[0x80] ^= 1; Files.write(modified, bad);
                rejectEncrypted(modified, mode, secret, 256, publicKey, out, mode + " corrupt signature");
                Files.write(modified, Arrays.copyOf(encrypted, encrypted.length - 1));
                rejectEncrypted(modified, mode, secret, 256, publicKey, out, mode + " truncated ciphertext");
                Files.write(modified, Arrays.copyOf(encrypted, encrypted.length + 16));
                rejectEncrypted(modified, mode, secret, 256, publicKey, out, mode + " extra ciphertext");
                if (mode != WolfBootDecrypt.Mode.CHACHA20) {
                    bad = encrypted.clone(); bad[bad.length - 1] ^= 1; Files.write(modified, bad);
                    rejectEncrypted(modified, mode, secret, 256, publicKey, out, mode + " non-FF padding");
                }
                check(Arrays.equals(encrypted, Files.readAllBytes(input)) &&
                    Arrays.equals(material, Files.readAllBytes(secret)), mode + " input and key unchanged");
            }
            // A Ghidra ByteProvider adapter uses the same bounded source path.
            for (var mode : WolfBootDecrypt.Mode.values()) {
                byte[] encrypted = Files.readAllBytes(fixtures.resolve("riscv32-" + mode + "-encrypted.bin"));
                byte[] unchanged = encrypted.clone();
                Path secret = fixtures.resolve(mode + "-test-key.bin");
                WolfBootParser.Source source = new WolfBootParser.Source() {
                    @Override public long length() { return encrypted.length; }
                    @Override public byte[] read(long offset, int length) {
                        if (length > 65536) throw new AssertionError("Unbounded ciphertext read");
                        return Arrays.copyOfRange(encrypted, (int) offset, (int) offset + length);
                    }
                };
                var result = WolfBootDecrypt.decrypt(source, mode, secret, 256, publicKey, out);
                check(result.verification().signature().status() == WolfBootSignatureVerifier.Status.VERIFIED &&
                    Arrays.equals(Files.readAllBytes(out), plain) && Arrays.equals(encrypted, unchanged),
                    mode + " random-access adapter exact recovery");
                Files.delete(out);
            }
            // An adapter can abort during ciphertext reads or verification checkpoints.
            byte[] ciphertext = Files.readAllBytes(fixtures.resolve("riscv32-aes256-encrypted.bin"));
            Path adapterKey = fixtures.resolve("aes256-test-key.bin");
            for (boolean duringVerification : new boolean[] { false, true }) {
                WolfBootParser.Source interrupted = new WolfBootParser.Source() {
                    private int lengths;
                    @Override public long length() throws IOException {
                        if (duringVerification && ++lengths >= 3) throw new IOException("Cancelled source");
                        return ciphertext.length;
                    }
                    @Override public byte[] read(long offset, int length) throws IOException {
                        if (!duringVerification) throw new IOException("Cancelled source");
                        return Arrays.copyOfRange(ciphertext, (int) offset, (int) offset + length);
                    }
                };
                try {
                    WolfBootDecrypt.decrypt(interrupted, WolfBootDecrypt.Mode.AES256, adapterKey, 256, publicKey, out);
                    throw new AssertionError("Accepted interrupted source");
                } catch (IOException expected) {
                    check(expected.getMessage().contains("Cancelled source") && !Files.exists(out),
                        "interrupted source does not publish plaintext");
                }
            }
            WolfBootParser.Source shortRead = new WolfBootParser.Source() {
                @Override public long length() { return ciphertext.length; }
                @Override public byte[] read(long offset, int length) { return new byte[length - 1]; }
            };
            try {
                WolfBootDecrypt.decrypt(shortRead, WolfBootDecrypt.Mode.AES256, adapterKey, 256, publicKey, out);
                throw new AssertionError("Accepted short ciphertext read");
            } catch (IOException expected) {
                check(expected.getMessage().contains("Short encrypted input read") && !Files.exists(out),
                    "short source read does not publish plaintext");
            }
            // Exercise multiple streaming chunks and AES with no padding needed.
            // These locally generated round trips test streaming, not independent crypto semantics.
            byte[] large = Arrays.copyOf(plain, 256 + 2 * 65536 + 16);
            put32(large, 4, large.length - 256);
            Arrays.fill(large, 256, large.length, (byte) 0x5a);
            refreshDigest(large);
            for (var mode : WolfBootDecrypt.Mode.values()) {
                Path secret = fixtures.resolve(mode + "-test-key.bin");
                byte[] material = Files.readAllBytes(secret);
                int keySize = mode == WolfBootDecrypt.Mode.AES128 ? 16 : 32;
                boolean chacha = mode == WolfBootDecrypt.Mode.CHACHA20;
                Cipher cipher = Cipher.getInstance(chacha ? "ChaCha20" : "AES/CTR/NoPadding");
                var key = new SecretKeySpec(Arrays.copyOf(material, keySize), chacha ? "ChaCha20" : "AES");
                byte[] iv = Arrays.copyOfRange(material, keySize, material.length);
                cipher.init(Cipher.ENCRYPT_MODE, key, chacha ? new ChaCha20ParameterSpec(iv, 0) : new IvParameterSpec(iv));
                Files.write(modified, cipher.doFinal(large));
                var result = WolfBootDecrypt.decrypt(modified, mode, secret, 256, null, out);
                check(result.ciphertextSize() == large.length && result.plaintextSize() == large.length &&
                    Arrays.equals(Files.readAllBytes(out), large), mode + " multi-chunk exact-length recovery");
                Files.delete(out);
            }
            Path input = fixtures.resolve("riscv32-chacha20-encrypted.bin");
            Path secret = fixtures.resolve("chacha20-test-key.bin");
            var cli = cliResult(input, "--header-size", "256", "--decrypt", "chacha20", "--decrypt-key",
                secret.toString(), "--decrypted-image", out.toString(), "--verify-signature", publicKey.toString());
            check(cli.exit() == 0 && cli.output().contains("Decryption: COMPLETED (chacha20)") &&
                cli.output().contains("Authenticity: VERIFIED (Ed25519/SHA-256)") &&
                cli.output().contains("Boot authorization: NOT CHECKED") &&
                Arrays.equals(Files.readAllBytes(out), plain), "decryption CLI and verification output");
            Files.delete(out);
            check(cli(input, "--decrypt", "chacha20") != 0 && !Files.exists(out), "incomplete CLI options rejected");
            check(cli(input, "--decrypt", "unknown") != 0, "unknown cipher rejected");
            check(cli(input, "--header-size", "256", "--decrypt", "chacha20", "--decrypt-key", secret.toString(),
                "--decrypted-image", out.toString(), "--extract", modified.toString()) != 0 && !Files.exists(out),
                "decryption and payload extraction cannot be combined");
            check(cli(input, "--header-size", "256") != 0, "ciphertext is not auto-recognized as plaintext");
            rejectEncrypted(fixtures.resolve("riscv32-aes128-encrypted.bin"), WolfBootDecrypt.Mode.AES256,
                fixtures.resolve("aes256-test-key.bin"), 256, publicKey, out, "wrong mode");
            byte[] originalCiphertext = Files.readAllBytes(input);
            byte[] damaged = originalCiphertext.clone();
            damaged[0x80] ^= 1;
            Files.write(modified, damaged);
            var failed = cliResult(modified, "--header-size", "256", "--decrypt", "chacha20", "--decrypt-key",
                secret.toString(), "--decrypted-image", out.toString(), "--verify-signature", publicKey.toString());
            check(failed.exit() != 0 && !Files.exists(out) && failed.output().contains("Integrity: MATCH") &&
                failed.output().contains("Authenticity: INVALID_SIGNATURE") &&
                failed.output().contains("Boot authorization: NOT CHECKED"), "CLI rejects corrupt encrypted signature");
            try {
                WolfBootDecrypt.decrypt(input, WolfBootDecrypt.Mode.CHACHA20, secret, 256, publicKey, input);
                throw new AssertionError("Overwrote ciphertext");
            } catch (IOException expected) {
                check(Arrays.equals(Files.readAllBytes(input), originalCiphertext),
                    "ciphertext output name rejected");
            }
            try (var files = Files.list(dir)) {
                check(files.noneMatch(file -> file.getFileName().toString().startsWith(".wolfboot-decrypt-")),
                    "staging files removed after success and failure");
            }
        } finally {
            Files.deleteIfExists(out);
            Files.deleteIfExists(modified);
            Files.deleteIfExists(wrong);
            Files.delete(dir);
        }
    }

    private record CliResult(int exit, String output) { }

    private static int cli(Path input, String... options) throws Exception {
        return cliResult(input, options).exit();
    }

    private static CliResult cliResult(Path input, String... options) throws Exception {
        String executable = System.getProperty("os.name").startsWith("Windows") ? "java.exe" : "java";
        var command = new java.util.ArrayList<String>();
        command.add(Path.of(System.getProperty("java.home"), "bin", executable).toString());
        command.addAll(java.util.List.of("-cp", System.getProperty("java.class.path"),
            "wolfboot.cli.WolfBootInspect", input.toString()));
        command.addAll(Arrays.asList(options));
        Process process = new ProcessBuilder(command).redirectErrorStream(true).start();
        String output;
        try (var stream = process.getInputStream()) {
            output = new String(stream.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
        }
        return new CliResult(process.waitFor(), output);
    }

    private static void testCompiledFirmware() throws Exception {
        Path dir = Path.of("src/test/fixtures/compiled-riscv");
        Path image = dir.resolve("telemetry-aes256-encrypted.bin");
        Path signed = dir.resolve("telemetry-signed.bin");
        Path key = dir.resolve("telemetry-public.bin");
        byte[] expected = Files.readAllBytes(signed);
        byte[] payload = Files.readAllBytes(dir.resolve("telemetry-payload.bin"));
        check(payload.length >= 256 && Arrays.equals(payload, Arrays.copyOfRange(expected, 256, expected.length)),
            "compiled firmware signed payload matches compiler output");
        var cfg = WolfBootImportDefaults.read(image, true);
        check(cfg.applyProcessorLabels() && !cfg.anchorProcessorLabels() && cfg.executable(), "compiled firmware profile labels");
        var result = signature(expected, 256, key);
        check(result.digest().status() == WolfBootDigestVerifier.Status.MATCH &&
            result.signature().status() == WolfBootSignatureVerifier.Status.VERIFIED, "independent compiled firmware signature");
        Path tmp = Files.createTempDirectory("wolfboot-compiled-firmware-");
        Path output = tmp.resolve("decrypted.bin");
        try {
            var decrypted = WolfBootDecrypt.decrypt(image, WolfBootDecrypt.Mode.AES256,
                dir.resolve("telemetry-aes256-test-key.bin"), 256, key, output);
            check(Arrays.equals(Files.readAllBytes(output), expected), "compiled firmware exact decrypted image");
            check(decrypted.verification().signature().status() == WolfBootSignatureVerifier.Status.VERIFIED,
                "compiled encrypted firmware authenticity");
        } finally {
            Files.deleteIfExists(output);
            Files.deleteIfExists(tmp);
        }
    }

    private static void testImportDefaults() throws Exception {
        var plain = WolfBootImportDefaults.standard(false);
        var enc = WolfBootImportDefaults.standard(true);
        check(plain.headerSize().equals("auto") && !plain.executable(), "plaintext safe defaults");
        check(enc.headerSize().equals("256") && enc.encryptionAlgorithm().equals("auto") && !enc.executable(), "encrypted safe defaults");
        check(!plain.applyProcessorLabels() && plain.anchorProcessorLabels() &&
            !enc.applyProcessorLabels() && enc.anchorProcessorLabels(), "standard processor label defaults");
        var labels = WolfBootImportDefaults.parse("applyProcessorLabels=true\nanchorProcessorLabels=false\n", true);
        check(labels.applyProcessorLabels() && !labels.anchorProcessorLabels(), "explicit processor labels");
        check(WolfBootImportDefaults.parse(labels.serialize(), true).equals(labels), "remember processor labels");
        check(labels.withSelection(true, "RISCV:LE:32:default", "gcc").applyProcessorLabels(), "selection preserves labels");
        for (String invalid : List.of("applyProcessorLabels=yes", "anchorProcessorLabels=1")) {
            try { WolfBootImportDefaults.parse(invalid, true); throw new AssertionError("Accepted invalid label boolean"); }
            catch (IOException expected) { check(true, "reject invalid processor label option"); }
        }
        check(WolfBootSignatureVerifier.notChecked().describe().contains("Signature detail: No public key selected"),
            "explain skipped signature verification");
        var xip = WolfBootImportDefaults.parse("headerSize=0x100\nbootPartitionAddress=0x8000000\nentryAddress=0x8000100\nexecutable=true\n", false);
        check(xip.payloadAddress().equals("0x8000100") && xip.entryAddress().equals("0x8000100") && xip.executable(), "XIP mapping");
        check(WolfBootImportDefaults.parse(xip.serialize(), false).equals(xip), "roundtrip XIP as runtime mapping");
        check(WolfBootImportDefaults.parse("headerSize=131072\n", false).headerSize().equals("131072"), "large plaintext header");
        for (String bad : List.of("headerSize=0", "headerSize=-1", "headerSize=1048577", "headerSize=auto\nexecutable=true", "headerSize=256\nbootPartitionAddress=ffffffffffffffff", "headerSize=256\nbootPartitionAddress=0\npayloadAddress=1", "bootPartitionAddress=1", "entryAddress=1", "headerSize=256\npayloadAddress=2\nentryAddress=1\nexecutable=true", "executable=yes", "headerSize=256\nheaderSize=512", "trustedPublicKeyFile=/key.bin", "symmetricKeyFile=key.bin", "exportDecryptedImage=out.bin", "unknown=1", "bad line", "payloadAddress=0x10000000000000000", "encryptionAlgorithm=aes256", "# nonascii \u00e9", "#" + "x".repeat(4096))) {
            try { WolfBootImportDefaults.parse(bad, false); throw new AssertionError("Accepted bad profile: " + bad); }
            catch (IOException expected) { check(true, "invalid profile rejected"); }
        }
        for (String bad : List.of("headerSize=auto", "headerSize=65536", "encryptionAlgorithm=not-supported")) {
            try { WolfBootImportDefaults.parse(bad, true); throw new AssertionError("Accepted bad encrypted profile"); }
            catch (IOException expected) { check(true, "invalid encrypted profile rejected"); }
        }
        for (var mode : WolfBootDecrypt.Mode.values()) {
            check(WolfBootDecrypt.Mode.resolve("auto", mode.keyMaterialSize()) == mode, "unique auto candidate " + mode);
            check(WolfBootDecrypt.Mode.resolve(mode.toString(), mode.keyMaterialSize()) == mode, "explicit mode " + mode);
        }
        try { WolfBootDecrypt.Mode.resolve("auto", 33); throw new AssertionError("Unsupported size accepted"); }
        catch (IllegalArgumentException expected) { check(expected.getMessage().contains("No supported"), "unsupported size rejected"); }
        try { WolfBootDecrypt.Mode.resolve("aes128", 48); throw new AssertionError("Incorrect explicit key size accepted"); }
        catch (IllegalArgumentException expected) { check(expected.getMessage().contains("Wrong encryption"), "explicit mismatch rejected"); }
        record FutureMode(String name, int size) { }
        for (var candidates : List.of(List.of(new FutureMode("ctr", 48), new FutureMode("cbc", 48)), List.of(new FutureMode("cbc", 48), new FutureMode("ctr", 48)))) {
            try { WolfBootDecrypt.uniqueCandidate(candidates, FutureMode::size, 48); throw new AssertionError("Ambiguous size accepted"); }
            catch (IllegalArgumentException expected) { check(expected.getMessage().contains("Ambiguous"), "ambiguity rejected regardless of order"); }
        }
        Path fixtures = Path.of("src/test/fixtures").toAbsolutePath();
        Path input = fixtures.resolve("riscv32-aes256-encrypted.bin");
        Path profile = WolfBootImportDefaults.companion(input);
        check(profile.getFileName().toString().equals("riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties"), "companion naming");
        var cfg = WolfBootImportDefaults.read(input, true);
        check(cfg.headerSize().equals("256") && cfg.payloadAddress().equals("0x10000") && cfg.entryAddress().equals("0x10000") && cfg.executable() && cfg.encryptionAlgorithm().equals("aes256"), "fixture companion");
        var rememberedConfig = WolfBootImportDefaults.parse(cfg.serialize(), true);
        check(rememberedConfig.equals(cfg.withSelection(true, cfg.language(), cfg.compiler())), "remembered settings roundtrip without paths");
        check(cfg.trustedPublicKeyFile().equals("riscv32-signed-public.bin") && cfg.symmetricKeyFile().equals("aes256-test-key.bin") && cfg.exportDecryptedImage().isEmpty(), "fixture key defaults, optional export");
        check(!cfg.serialize().contains("KeyFile") && !cfg.serialize().contains("exportDecryptedImage"), "paths never serialized to preferences");
        check(WolfBootImportDefaults.resolveFilePath(profile, cfg.symmetricKeyFile()).equals(fixtures.resolve("aes256-test-key.bin").toString()), "resolve relative to companion");
        check(WolfBootImportDefaults.parse("trustedPublicKeyFile=keys/public.bin", false).trustedPublicKeyFile().equals("keys/public.bin"), "plaintext public key default");
        for (String bad : List.of("symmetricKeyFile=/tmp/key.bin", "symmetricKeyFile=C:/key.bin", "symmetricKeyFile=\\\\server\\key.bin", "exportDecryptedImage=out?.bin", "trustedPublicKeyFile=key.bin\ntrustedPublicKeyFile=other.bin")) {
            try { WolfBootImportDefaults.parse(bad, true); throw new AssertionError("Accepted invalid path: " + bad); }
            catch (IOException expected) { check(true, "invalid path rejected"); }
        }
        check(cfg.format().equals("encrypted"), "encrypted fixture format");
        check(cfg.language().equals("RISCV:LE:32:default") && cfg.compiler().equals("gcc"), "fixture language and compiler");
        var plainProfile = WolfBootImportDefaults.read(fixtures.resolve("riscv32-signed.bin"), false);
        check(plainProfile.format().equals("plaintext") && plainProfile.language().equals(cfg.language()), "plaintext fixture selection");
        check(WolfBootImportDefaults.parse(plainProfile.serialize(), false).equals(plainProfile), "plaintext selection roundtrip");
        check(enc.withSelection(true, "RISCV:LE:32:default", "gcc").equals(WolfBootImportDefaults.parse(enc.withSelection(true, "RISCV:LE:32:default", "gcc").serialize(), true)), "remembered selection roundtrip");
        check(WolfBootImportDefaults.parse("headerSize=256", true).format().isEmpty(), "legacy format stays optional");
        for (String bad : List.of("format=raw", "format=plaintext", "language=RISCV:LE:32:default", "compiler=gcc", "language=bad id\ncompiler=gcc", "language=RISCV:LE:32:default\ncompiler=bad id", "format=encrypted\nformat=encrypted")) {
            try { WolfBootImportDefaults.parse(bad, true); throw new AssertionError("Accepted invalid discovery metadata: " + bad); }
            catch (IOException expected) { check(true, "invalid discovery metadata rejected"); }
        }
        Path temp = Files.createTempDirectory("wolfboot-import-defaults-");
        try {
            check(WolfBootImportDefaults.read(temp.resolve("missing.bin"), true).equals(enc), "absent companion uses defaults");
            Path output = temp.resolve("out.bin");
            String secret = fixtures.resolve("aes256-test-key.bin").toString();
            String key = fixtures.resolve("riscv32-signed-public.bin").toString();
            byte[] expected = Files.readAllBytes(fixtures.resolve("riscv32-signed.bin"));
            check(cli(input, "--ghidra-config", profile.toString(), "--decrypt-key", secret, "--verify-signature", key, "--decrypted-image", output.toString()) == 0 && Arrays.equals(Files.readAllBytes(output), expected), "CLI profile decryption");
            Files.delete(output);
            check(cli(input, "--ghidra-config", profile.toString(), "--decrypt", "auto", "--decrypt-key", secret, "--verify-signature", key, "--decrypted-image", output.toString()) == 0 && Arrays.equals(Files.readAllBytes(output), expected), "CLI explicit auto override");
            Files.delete(output);
            check(cli(input, "--ghidra-config", profile.toString(), "--decrypt", "aes128", "--decrypt-key", secret, "--decrypted-image", output.toString()) != 0 && !Files.exists(output), "CLI explicit incompatible mode rejected");
            check(cli(input, "--ghidra-config", profile.toString(), "--decrypt-key", secret, "--header-size", "512", "--decrypted-image", output.toString()) != 0 && !Files.exists(output), "CLI explicit header override rejected when incorrect");
            check(cli(input, "--ghidra-config", profile.toString()) != 0 && !Files.exists(output), "CLI profile alone does not decrypt");
            check(cli(input, "--ghidra-config", profile.toString(), "--use-profile-paths", "--decrypted-image", output.toString()) == 0 && Arrays.equals(Files.readAllBytes(output), expected), "CLI approved companion keys");
            Files.delete(output);
            Files.copy(Path.of(secret), temp.resolve("key.bin"));
            Files.copy(Path.of(key), temp.resolve("public.bin"));
            Path full = temp.resolve("full.properties");
            Files.writeString(full, "format=encrypted\nheaderSize=256\nencryptionAlgorithm=aes256\ntrustedPublicKeyFile=public.bin\nsymmetricKeyFile=key.bin\nexportDecryptedImage=out.bin\n");
            check(cli(input, "--ghidra-config", full.toString()) != 0 && !Files.exists(output), "CLI unapproved export denied");
            check(cli(input, "--ghidra-config", full.toString(), "--use-profile-paths") == 0 && Arrays.equals(Files.readAllBytes(output), expected), "CLI approved all three paths");
            check(cli(input, "--ghidra-config", full.toString(), "--use-profile-paths") != 0 && Arrays.equals(Files.readAllBytes(output), expected), "CLI no overwrite");
            Files.delete(output);
            check(cli(input, "--ghidra-config", full.toString(), "--use-profile-paths", "--verify-signature", fixtures.resolve("ed25519-test-public.bin").toString()) != 0 && !Files.exists(output), "CLI explicit key overrides profile");
            check(cli(input, "--use-profile-paths") != 0, "CLI approval requires explicit profile");
        } finally {
            try (var files = Files.list(temp)) { for (Path file : files.toList()) Files.deleteIfExists(file); }
            Files.deleteIfExists(temp);
        }
    }

    public static void main(String[] args) throws Exception {
        Fixture f = new Fixture(256).standard(0x0101,3,64);
        var i = parse(f.bytes,0);
        check(i.inferredHeader() && i.headerSize()==256 && i.payloadSize()==8,"inference");
        check(i.imageType()==0x0101 && i.allowsRawCode(),"image type");
        check(i.first(1).orElseThrow().description().equals("version 1"),"version");
        check(!parse(f.bytes,256).inferredHeader(),"explicit header");
        byte[] value = i.first(1).orElseThrow().value();
        value[0]=99;
        check(i.first(1).orElseThrow().value()[0]==1,"immutable TLV");
        for (int size : new int[] {512,1024,4096,8192,65536,131072}) {
            Fixture large = new Fixture(size).standard(0x0b01,0x14,2420 > size-150 ? 64 : 2420);
            check(parse(large.bytes,size).headerSize()==size,"header size " + size);
        }
        check(parse(new Fixture(256).standard(0xff01,0x13,0).bytes,256).imageType()==0xff01,"unsigned SHA3");
        check(parse(new Fixture(512).standard(0x0301,0x14,256).bytes,512).allowsRawCode(),"RSA SHA384");
        Fixture custom = new Fixture(256).standard(0x0101,3,64).field(0x40,new byte[]{1,2,3}).field(0x42,new byte[]{4});
        check(parse(custom.bytes,256).first(0x42).orElseThrow().value()[0]==4,"odd length and alignment");
        check(parse(custom.bytes,256).first(0x40).orElseThrow().length()==3,"unknown field");
        Fixture duplicate = new Fixture(256).standard(0x0101,3,64).field(1,new byte[]{2,0,0,0});
        var dup = parse(duplicate.bytes,256);
        check(dup.fields().stream().filter(t -> t.type()==1).count()==2 && !dup.allowsRawCode(),"duplicates preserved");
        check(dup.first(1).orElseThrow().value()[0]==1,"first match");
        check(!parse(new Fixture(256).standard(0x01d1,3,64).bytes,256).allowsRawCode(),"delta blocked");
        check(!parse(new Fixture(256).standard(0x0121,3,64).bytes,256).allowsRawCode(),"unknown features blocked");
        check(!parse(new Fixture(256).standard(0x0101,3,64).field(8,new byte[]{1}).bytes,256).allowsRawCode(),"possible compression blocked");
        Fixture ended = new Fixture(256).standard(0x0101,3,64);
        put16(ended.bytes,ended.p,0);
        check(parse(ended.bytes,256).endOffset()==ended.p,"end marker");
        reject(f.bytes,512,"wrong header");
        reject(Arrays.copyOf(f.bytes,7),0,"truncated prefix");
        reject(Arrays.copyOf(f.bytes,f.bytes.length-1),256,"truncated payload");
        reject(Arrays.copyOf(f.bytes,f.bytes.length+1),256,"trailer");
        byte[] b=f.bytes.clone(); b[0]='X'; reject(b,0,"magic");
        b=f.bytes.clone(); put32(b,4,0xffffffffL); reject(b,0,"unsigned length overflow");
        b=f.bytes.clone(); put32(b,4,0); reject(b,0,"zero payload");
        b=f.bytes.clone(); put16(b,10,0xffff); reject(b,0,"TLV overrun");
        b=f.bytes.clone(); put16(b,10,3); reject(b,0,"known TLV length");
        reject(new Fixture(256).bytes,0,"magic without fields");
        reject(new Fixture(256).standard(0x0101,3,0).bytes,0,"missing signature");
        reject(new Fixture(256).standard(0xff01,3,0).field(0x14,new byte[48]).bytes,0,"conflicting hash tags");
        Fixture tail = new Fixture(256).standard(0x0101,3,64);
        tail.bytes[255]=1; reject(tail.bytes,0,"bad tail");
        // Force an oversized manifest without allocating it in the parser.
        reject(new Fixture(WolfBootFormat.MAX_HEADER_SIZE+1).bytes,0,"header cap");
        Random rng=new Random(20261130);
        for (int n=0;n<1000;n++) {
            byte[] mutated=f.bytes.clone();
            for (int k=0;k<3;k++) mutated[rng.nextInt(256)]=(byte)rng.nextInt(256);
            try { parse(mutated,256); } catch (WolfBootParser.FormatException expected) { /* bounded rejection */ }
        }
        check(true,"1000 deterministic mutations without unchecked exceptions");
        if (args.length==1) {
            Path dir=Path.of(args[0]); Files.createDirectories(dir);
            Files.write(dir.resolve("synthetic-wolfboot.bin"),f.bytes);
            Files.write(dir.resolve("synthetic-payload.bin"),PAYLOAD);
            Files.write(dir.resolve("unsupported-sha384.bin"),
                new Fixture(256).standard(0x0101, 0x14, 64).bytes);
            writeArchitectureFixture(dir, "arm-cortex", "00bffee7");
            writeArchitectureFixture(dir, "x86-64", "90ebfe");
            writeArchitectureFixture(dir, "powerpc-be", "6000000048000000");
            Path vectors = Path.of("src/test/fixtures");
            byte[] encrypted = Files.readAllBytes(vectors.resolve("riscv32-aes256-encrypted.bin"));
            byte[] key = Files.readAllBytes(vectors.resolve("aes256-test-key.bin"));
            key[0] ^= 1;
            Files.write(dir.resolve("aes256-wrong-test-key.bin"), key);
            byte[] damaged = encrypted.clone();
            damaged[0x80] ^= 1;
            Files.write(dir.resolve("aes256-corrupt-signature.bin"), damaged);
            damaged = encrypted.clone();
            damaged[0x100] ^= 1;
            Files.write(dir.resolve("aes256-tampered-payload.bin"), damaged);
        }
        System.out.println("PASS: " + passed + " regression checks (including 1000 mutations)");
        int baseline = passed;
        testSignedFixture();
        System.out.println("PASS: " + (passed - baseline) + " upstream-signed fixture checks");
        baseline = passed;
        testDigestVerification();
        System.out.println("PASS: " + (passed - baseline) + " digest verification checks");
        baseline = passed;
        testSignatureVerification(args);
        System.out.println("PASS: " + (passed - baseline) + " signature verification checks");
        baseline = passed;
        testUpstreamSignatureVerification();
        System.out.println("PASS: " + (passed - baseline) + " upstream signature interoperability checks");
        baseline = passed;
        testEncryptedFirmware();
        System.out.println("PASS: " + (passed - baseline) + " encrypted firmware checks");
        baseline = passed;
        testImportDefaults();
        System.out.println("PASS: " + (passed - baseline) + " import configuration and cipher registry checks");
        baseline = passed;
        testCompiledFirmware();
        System.out.println("PASS: " + (passed - baseline) + " compiled firmware checks");
        // The inspector uses a tracked signed fixture, not the optional output directory.
        WolfBootInspectorModelTest.main(new String[0]);
    }
}
