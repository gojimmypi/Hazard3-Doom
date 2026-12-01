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
import wolfboot.format.WolfBootImage;
import wolfboot.format.WolfBootParser;
import wolfboot.io.FileSource;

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
        if (args.length == 0 || args.length % 2 == 0) {
            throw new IllegalArgumentException("Usage: WolfBootInspect IMAGE [--header-size BYTES] [--extract NEW_FILE]");
        }
        int header = 0;
        Path out = null;
        for (int i = 1; i < args.length; i += 2) {
            switch (args[i]) {
                case "--header-size" -> {
                    if (header != 0) throw new IllegalArgumentException("Duplicate header size");
                    header = Integer.decode(args[i + 1]);
                    if (header <= 0) throw new IllegalArgumentException("Header size must be positive");
                }
                case "--extract" -> {
                    if (out != null) throw new IllegalArgumentException("Duplicate output path");
                    out = Path.of(args[i + 1]);
                }
                default -> throw new IllegalArgumentException("Unknown option: " + args[i]);
            }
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
            System.out.println("Integrity: NOT CHECKED\nAuthenticity: NOT CHECKED");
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
