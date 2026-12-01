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
    private static WolfBootImage parse(byte[] b, int header) throws IOException {
        return WolfBootParser.parse(new WolfBootParser.Source() {
            public long length() { return b.length; }
            public byte[] read(long offset, int len) {
                if (offset < 0 || offset + len > b.length) throw new AssertionError("Out of bounds read");
                return Arrays.copyOfRange(b,(int)offset,(int)offset+len);
            }
        },header);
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
            writeArchitectureFixture(dir, "arm-cortex", "00bffee7");
            writeArchitectureFixture(dir, "x86-64", "90ebfe");
            writeArchitectureFixture(dir, "powerpc-be", "6000000048000000");
        }
        System.out.println("PASS: " + passed + " regression checks (including 1000 mutations)");
        int baseline = passed;
        testSignedFixture();
        System.out.println("PASS: " + (passed - baseline) + " upstream-signed fixture checks");
    }
}
