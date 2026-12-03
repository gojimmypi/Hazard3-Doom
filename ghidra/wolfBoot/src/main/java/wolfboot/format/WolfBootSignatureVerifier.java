/* WolfBootSignatureVerifier.java
 *
 * Verify ordinary Ed25519/SHA-256 wolfBoot images against an explicit key.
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
import java.math.BigInteger;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.security.KeyFactory;
import java.security.MessageDigest;
import java.security.Signature;
import java.security.SignatureException;
import java.security.spec.X509EncodedKeySpec;
import java.util.Arrays;
import java.util.HexFormat;

/** Offline signature verification, not device boot authorization. */
public final class WolfBootSignatureVerifier {
    private static final byte[] SPKI_PREFIX = HexFormat.of().parseHex("302a300506032b6570032100");
    private static final BigInteger FIELD = BigInteger.ONE.shiftLeft(255).subtract(BigInteger.valueOf(19));
    // The two order-eight y coordinates, independent of the x sign bit.
    private static final BigInteger ORDER_EIGHT_Y1 = new BigInteger(
        "2707385501144840649318225287225658788936804267575313519463743609750303402022");
    private static final BigInteger ORDER_EIGHT_Y2 = new BigInteger(
        "55188659117513257062467267217118295137698188065244968500265048394206261417927");

    public enum Status { NOT_CHECKED, VERIFIED, KEY_MISMATCH, INVALID_SIGNATURE,
        INTEGRITY_FAILED, UNSUPPORTED, ERROR }

    public record Result(Status status, String keyDigest, String reason) {
        public String describe() {
            if (status == Status.NOT_CHECKED) return "Authenticity: NOT CHECKED\nSignature detail: " + reason;
            return "Authenticity: " + status + (status == Status.UNSUPPORTED || status == Status.ERROR ?
                "" : " (Ed25519/SHA-256)") +
                "\nSignature detail: " + reason + (keyDigest.isEmpty() ? "" :
                "\nSupplied public key SHA-256: " + keyDigest);
        }
    }

    public record Verification(WolfBootDigestVerifier.Result digest, Result signature) { }

    private WolfBootSignatureVerifier() { }

    /** Verify the same manifest and streamed digest in one operation. Null key means no trust check. */
    public static Verification verify(WolfBootParser.Source source, WolfBootImage image, Path key) {
        var digest = WolfBootDigestVerifier.verify(source, image);
        return new Verification(digest, key == null ? notChecked() : verifySignature(image, digest, key));
    }

    public static Result notChecked() {
        return new Result(Status.NOT_CHECKED, "", "No public key selected");
    }

    private static Result verifySignature(WolfBootImage image, WolfBootDigestVerifier.Result digest, Path key) {
        if (digest.status() == WolfBootDigestVerifier.Status.ERROR) {
            return result(Status.ERROR, "", "Digest calculation failed");
        }
        if (digest.status() == WolfBootDigestVerifier.Status.UNSUPPORTED ||
                (image.imageType() >>> 8) != 1 || image.headerSize() > 65535) {
            return result(Status.UNSUPPORTED, "", "Requires ordinary Ed25519/SHA-256 manifest within upstream header limits");
        }
        if (digest.status() != WolfBootDigestVerifier.Status.MATCH) {
            return result(Status.INTEGRITY_FAILED, "", "Firmware digest does not match; signature not checked");
        }
        var hint = image.first(0x10).orElse(null);
        var signature = image.first(WolfBootFormat.SIGNATURE).orElse(null);
        // The digest verifier has already rejected duplicate tags, warnings,
        // special features and fields outside the supported ordering.
        if (hint == null || hint.length() != 32 || signature == null || signature.length() != 64) {
            return result(Status.UNSUPPORTED, "", "Expected one 32-byte key hint and one 64-byte signature");
        }
        String fingerprint = "";
        try {
            byte[] raw = readPublicKey(key);
            // Reject noncanonical y and all small-order public points before using JCA.
            byte[] y = raw.clone();
            y[31] &= 0x7f;
            for (int i = 0; i < y.length / 2; i++) {
                byte tmp = y[i]; y[i] = y[y.length - i - 1]; y[y.length - i - 1] = tmp;
            }
            BigInteger coordinate = new BigInteger(1, y);
            if (coordinate.signum() == 0 || coordinate.equals(BigInteger.ONE) ||
                    coordinate.compareTo(FIELD.subtract(BigInteger.ONE)) >= 0 ||
                    coordinate.equals(ORDER_EIGHT_Y1) || coordinate.equals(ORDER_EIGHT_Y2)) {
                throw new IOException("Noncanonical or small-order Ed25519 public key");
            }
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(raw);
            fingerprint = HexFormat.of().formatHex(hash);
            if (!MessageDigest.isEqual(hint.value(), hash)) {
                return result(Status.KEY_MISMATCH, fingerprint, "Supplied key does not match HDR_PUBKEY");
            }
            byte[] spki = Arrays.copyOf(SPKI_PREFIX, SPKI_PREFIX.length + raw.length);
            System.arraycopy(raw, 0, spki, SPKI_PREFIX.length, raw.length);
            var publicKey = KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(spki));
            Signature verifier = Signature.getInstance("Ed25519");
            verifier.initVerify(publicKey);
            // wolfBoot signs the binary SHA-256 digest with pure Ed25519, not Ed25519ph.
            verifier.update(HexFormat.of().parseHex(digest.computed()));
            boolean valid;
            try {
                valid = verifier.verify(signature.value());
            } catch (SignatureException e) {
                valid = false;
            }
            return valid ? result(Status.VERIFIED, fingerprint, "Valid signature against explicitly supplied public key") :
                result(Status.INVALID_SIGNATURE, fingerprint, "Ed25519 signature does not verify");
        } catch (IOException | GeneralSecurityException | SecurityException e) {
            return result(Status.ERROR, fingerprint, "Cannot verify with supplied public key: " + e.getMessage());
        }
    }

    private static Result result(Status status, String fingerprint, String reason) {
        return new Result(status, fingerprint, reason);
    }

    private static byte[] readPublicKey(Path path) throws IOException {
        // Only raw Ed25519 public bytes or the exact RFC 8410 SPKI encoding.
        // Bound reads even for files containing unrelated or malformed data.
        if (!Files.isRegularFile(path)) throw new IOException("Public key is not a regular file");
        try (var in = Files.newInputStream(path)) {
            byte[] bytes = in.readNBytes(45);
            if (bytes.length == 32) return bytes;
            if (bytes.length == 44 && Arrays.equals(SPKI_PREFIX, Arrays.copyOf(bytes, SPKI_PREFIX.length))) {
                return Arrays.copyOfRange(bytes, SPKI_PREFIX.length, bytes.length);
            }
            throw new IOException("Expected 32-byte raw Ed25519 public key or 44-byte Ed25519 SPKI DER");
        }
    }
}
