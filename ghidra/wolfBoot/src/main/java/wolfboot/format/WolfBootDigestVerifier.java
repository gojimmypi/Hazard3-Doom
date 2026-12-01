/* WolfBootDigestVerifier.java
 *
 * Verify standalone plaintext wolfBoot firmware digests.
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
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;

/** Offline digest consistency only; no signature or boot authorization checks. */
public final class WolfBootDigestVerifier {
    private static final int CHUNK_SIZE = 65536;
    public enum Status { MATCH, MISMATCH, UNSUPPORTED, ERROR }

    /** Half-open original file offsets, in hashing order. */
    public record Range(long start, long end) { }

    /** Empty digest strings mean unavailable; ranges describe a completed hash. */
    public record Result(Status status, String algorithm, String expected, String computed,
            List<Range> ranges, String reason) {
        public Result { ranges = List.copyOf(ranges); }

        public String describe() {
            StringBuilder text = new StringBuilder("Integrity: ").append(status);
            if (!algorithm.isEmpty()) text.append(" (").append(algorithm).append(')');
            text.append("\nDigest detail: ").append(reason);
            if (!expected.isEmpty()) text.append("\nStored digest: ").append(expected);
            if (!computed.isEmpty()) text.append("\nComputed digest: ").append(computed);
            for (Range range : ranges) {
                text.append(String.format("\nDigest range: [0x%X, 0x%X)", range.start(), range.end()));
            }
            return text.toString();
        }
    }

    private WolfBootDigestVerifier() { }

    /** Source must remain stable during verification; header and length are rechecked. */
    public static Result verify(WolfBootParser.Source source, WolfBootImage image) {
        String algorithm = "";
        String expected = "";
        try {
            int headerSize = image.headerSize();
            long size = source.length();
            if (headerSize < WolfBootFormat.PREFIX_SIZE || headerSize > WolfBootFormat.MAX_HEADER_SIZE ||
                    size < headerSize || image.payloadSize() <= 0 || size - headerSize != image.payloadSize()) {
                throw new IOException("Source length or image bounds inconsistent");
            }
            // Parse and hash the same raw header snapshot; never serialize TLVs.
            byte[] header = read(source, 0, headerSize);
            WolfBootImage current = WolfBootParser.parse(new WolfBootParser.Source() {
                @Override public long length() { return size; }
                @Override public byte[] read(long offset, int length) throws IOException {
                    if (offset < 0 || offset > header.length - length) {
                        throw new IOException("Header snapshot read out of bounds");
                    }
                    return Arrays.copyOfRange(header, (int) offset, (int) offset + length);
                }
            }, image.inferredHeader() ? 0 : headerSize);
            if (!sameManifest(image, current)) throw new IOException("Manifest changed since parsing");

            var digests = current.fields().stream()
                .filter(f -> f.type() == 3 || f.type() == 0x13 || f.type() == 0x14).toList();
            if (digests.size() != 1 || !current.warnings().isEmpty()) {
                return declined("", "", "Ambiguous manifest or parser warnings");
            }
            var digest = digests.getFirst();
            algorithm = switch (digest.type()) {
                case 3 -> "SHA-256";
                case 0x13 -> "SHA3-384";
                case 0x14 -> "SHA-384";
                default -> throw new AssertionError("Unexpected digest tag");
            };
            expected = HexFormat.of().formatHex(digest.value());
            if (digest.type() != 3) {
                return declined(algorithm, expected, "Requires genuine upstream fixture validation");
            }
            // Ordinary manifests only; do not interpret special image classes.
            if (WolfBootFormat.features(current.imageType()) != 0 || current.fields().stream().anyMatch(f ->
                    (f.type() < 0x30 && f.type() != 1 && f.type() != 2 && f.type() != 3 &&
                        f.type() != 4 && f.type() != 0x10 && f.type() != 0x20) ||
                    (f.offset() > digest.offset() && f.type() != 0x20) ||
                    (f.type() == 0x20 && f.offset() < digest.offset()))) {
                return declined(algorithm, expected, "Unsupported image features or manifest ordering");
            }
            MessageDigest hash = MessageDigest.getInstance(algorithm);
            hash.update(header, 0, digest.offset());
            for (long offset = headerSize; offset < size;) {
                int count = (int) Math.min(CHUNK_SIZE, size - offset);
                hash.update(read(source, offset, count));
                offset += count;
            }
            if (source.length() != size || !Arrays.equals(header, read(source, 0, headerSize)) ||
                    source.length() != size) {
                throw new IOException("Source changed during verification");
            }
            byte[] computed = hash.digest();
            boolean match = MessageDigest.isEqual(digest.value(), computed);
            return new Result(match ? Status.MATCH : Status.MISMATCH, algorithm, expected,
                HexFormat.of().formatHex(computed), List.of(new Range(0, digest.offset()),
                    new Range(headerSize, size)), match ? "Matches untrusted embedded digest" :
                    "Does not match embedded digest");
        } catch (IOException | NoSuchAlgorithmException e) {
            return new Result(Status.ERROR, algorithm, expected, "", List.of(), e.toString());
        }
    }

    private static Result declined(String algorithm, String expected, String reason) {
        return new Result(Status.UNSUPPORTED, algorithm, expected, "", List.of(), reason);
    }

    private static byte[] read(WolfBootParser.Source source, long offset, int length) throws IOException {
        byte[] bytes = source.read(offset, length);
        if (bytes == null || bytes.length != length) throw new IOException("Short read at " + offset);
        return bytes;
    }

    private static boolean sameManifest(WolfBootImage first, WolfBootImage second) {
        if (first.headerSize() != second.headerSize() || first.payloadSize() != second.payloadSize() ||
                first.endOffset() != second.endOffset() || !first.warnings().equals(second.warnings()) ||
                first.fields().size() != second.fields().size()) return false;
        for (int i = 0; i < first.fields().size(); i++) {
            var a = first.fields().get(i);
            var b = second.fields().get(i);
            if (a.type() != b.type() || a.offset() != b.offset() || !Arrays.equals(a.value(), b.value())) {
                return false;
            }
        }
        return true;
    }
}
