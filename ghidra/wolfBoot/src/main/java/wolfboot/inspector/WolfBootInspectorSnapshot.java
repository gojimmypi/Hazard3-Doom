/* WolfBootInspectorSnapshot.java
 *
 * Read and map original wolfBoot file bytes in an imported Ghidra program.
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

package wolfboot.inspector;

import java.io.IOException;
import java.util.List;

import ghidra.program.database.mem.FileBytes;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.address.AddressRangeImpl;
import ghidra.program.model.address.AddressOverflowException;
import ghidra.program.model.listing.CommentType;
import ghidra.program.model.listing.Program;
import ghidra.program.model.mem.MemoryBlock;
import wolfboot.format.WolfBootInspectorModel;
import wolfboot.format.WolfBootInspectorModel.Row;
import wolfboot.format.WolfBootParser;

/** Read-only adapter shared by the dockable window and headless regression. */
public record WolfBootInspectorSnapshot(List<Row> rows, boolean encrypted, Address headerStart,
        Address payloadStart, long headerSize, long payloadSize, String headerPermissions,
        String payloadPermissions, FileBytes originalFile) {
    public WolfBootInspectorSnapshot { rows = List.copyOf(rows); }

    public static boolean supports(Program program) {
        if (program == null) return false;
        String format = program.getExecutableFormat();
        return "wolfBoot Firmware Image".equals(format) ||
            "wolfBoot Firmware Image (configured)".equals(format) ||
            "wolfBoot Encrypted Firmware Image".equals(format) ||
            "wolfBoot Encrypted Firmware Image (configured)".equals(format);
    }

    public static WolfBootInspectorSnapshot read(Program program) throws IOException {
        if (!supports(program)) throw new IOException("Not a wolfBoot loader import");
        var header = program.getMemory().getBlock("wolfboot_manifest");
        var payload = program.getMemory().getBlock("wolfboot_payload");
        if (header == null || payload == null || !header.getStart().getAddressSpace().isOverlaySpace()) {
            throw new IOException("Original manifest/payload layout unavailable");
        }
        FileBytes source = source(header, 0);
        if (!source.equals(source(payload, header.getSize())) ||
                source.getSize() - header.getSize() != payload.getSize()) {
            throw new IOException("Manifest and payload do not share the expected file snapshot");
        }
        if (header.getSize() > Integer.MAX_VALUE) throw new IOException("Header too large");
        var image = WolfBootParser.parse(new WolfBootParser.Source() {
            @Override public long length() { return source.getSize(); }
            @Override public byte[] read(long offset, int length) throws IOException {
                byte[] bytes = new byte[length];
                if (source.getOriginalBytes(offset, bytes) != length) throw new IOException("Short snapshot read");
                return bytes;
            }
        }, (int) header.getSize());
        String plate = program.getListing().getComment(CommentType.PLATE, header.getStart());
        boolean encrypted = program.getExecutableFormat().startsWith("wolfBoot Encrypted Firmware Image");
        return new WolfBootInspectorSnapshot(WolfBootInspectorModel.rows(image, plate, encrypted), encrypted,
            header.getStart(), payload.getStart(), header.getSize(), payload.getSize(),
            permissions(header), permissions(payload), source);
    }

    private static FileBytes source(MemoryBlock block, long offset) throws IOException {
        var sources = block.getSourceInfos();
        if (sources.size() != 1) throw new IOException("Block source is split or unavailable");
        var info = sources.getFirst();
        if (info.getLength() != block.getSize() || info.getFileBytesOffset() != offset ||
                info.getMappedRange().isPresent() || info.getByteMappingScheme().isPresent()) {
            throw new IOException("Unexpected original file mapping");
        }
        return info.getFileBytes().orElseThrow(() -> new IOException("Original file bytes unavailable"));
    }

    private static String permissions(MemoryBlock block) {
        return (block.isRead() ? "R" : "-") + (block.isWrite() ? "W" : "-") + (block.isExecute() ? "X" : "-");
    }

    /** Convert a half-open file range to inclusive Ghidra addresses, never crossing spaces. */
    public AddressRange range(Row row) {
        if (!row.mapped()) return null;
        long offset = row.offset();
        long base = offset < headerSize ? 0 : headerSize;
        long size = base == 0 ? headerSize : payloadSize;
        long relative = offset - base;
        if (relative < 0 || relative >= size || row.length() > size - relative) return null;
        Address start = base == 0 ? headerStart : payloadStart;
        try {
            return new AddressRangeImpl(start.addNoWrap(relative), start.addNoWrap(relative + row.length() - 1));
        } catch (AddressOverflowException e) { return null; }
    }

    /** Do not navigate into a stale or replaced block after a memory-map edit. */
    public boolean mappingStillValid(Program program) {
        if (!supports(program)) return false;
        try {
            var h = program.getMemory().getBlock("wolfboot_manifest");
            var p = program.getMemory().getBlock("wolfboot_payload");
            return h != null && p != null && h.getStart().equals(headerStart) && p.getStart().equals(payloadStart) &&
                h.getSize() == headerSize && p.getSize() == payloadSize && originalFile.equals(source(h, 0)) && originalFile.equals(source(p, headerSize));
        } catch (IOException e) { return false; }
    }
}
