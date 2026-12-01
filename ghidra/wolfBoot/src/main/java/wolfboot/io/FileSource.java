/* FileSource.java
 *
 * Provide random-access file input for the wolfBoot image parser.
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
import java.nio.file.Path;
import wolfboot.format.WolfBootParser;

public final class FileSource implements WolfBootParser.Source, AutoCloseable {
    private final RandomAccessFile file;
    public FileSource(Path path) throws IOException { file = new RandomAccessFile(path.toFile(), "r"); }
    @Override public long length() throws IOException { return file.length(); }
    @Override public byte[] read(long offset, int length) throws IOException {
        byte[] bytes = new byte[length];
        file.seek(offset);
        file.readFully(bytes);
        return bytes;
    }
    @Override public void close() throws IOException { file.close(); }
}
