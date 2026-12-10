#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 gojimmypi
"""Check RISC-V ELF load permissions and optionally compare an earlier layout."""

import argparse
import struct
import sys
from pathlib import Path


PT_LOAD = 1
PF_X, PF_W, PF_R = 1, 2, 4
SHF_WRITE, SHF_ALLOC, SHF_EXECINSTR = 1, 2, 4
SHT_NOBITS = 8


def unpack(fmt, data, offset):
    if offset < 0 or offset + struct.calcsize(fmt) > len(data):
        raise ValueError('truncated ELF table')
    return struct.unpack_from(fmt, data, offset)


def read_layout(data, check_permissions=True):
    if len(data) < 52 or data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError('expected ELF32 little-endian file')
    kind, machine, version, entry, phoff, shoff, _, ehsize, phsize, phnum, \
        shsize, shnum, shstr = unpack('<HHIIIIIHHHHHH', data, 16)
    if (kind, machine, version, ehsize) != (2, 243, 1, 52):
        raise ValueError('expected an executable RISC-V ELF32 file')
    if phsize < 32 or shsize < 40 or not phnum or not shnum or shstr >= shnum:
        raise ValueError('invalid ELF header table sizes')
    loads = []
    for index in range(phnum):
        header = unpack('<8I', data, phoff + index * phsize)
        typ, off, va, pa, filesz, memsz, flags, align = header
        if typ != PT_LOAD:
            continue
        if filesz > memsz or off + filesz > len(data):
            raise ValueError(f'invalid LOAD segment {index}')
        if check_permissions and flags & (PF_W | PF_X) == (PF_W | PF_X):
            raise ValueError(f'LOAD segment {index} at 0x{va:08x} is writable and executable (RWE)')
        if memsz:
            loads.append(header)
    if not any(p[2] <= entry < p[2] + p[4] and p[6] & PF_X for p in loads):
        raise ValueError('entry point is not in a file-backed executable LOAD segment')

    sections = [unpack('<10I', data, shoff + i * shsize) for i in range(shnum)]
    names_off, names_size = sections[shstr][4:6]
    if names_off + names_size > len(data):
        raise ValueError('invalid section name table')
    names = data[names_off:names_off + names_size]
    layout = {}
    for name_off, typ, flags, addr, off, size, _, _, align, _ in sections:
        if not flags & SHF_ALLOC or not size:
            continue
        end = names.find(b'\0', name_off)
        if end < 0:
            raise ValueError('invalid section name')
        name = names[name_off:end].decode('ascii')
        if typ != SHT_NOBITS and off + size > len(data):
            raise ValueError(f'truncated section {name}')
        matches = [p for p in loads if p[2] <= addr and addr + size <= p[2] + p[5]
                   and (typ == SHT_NOBITS or
                        (addr + size <= p[2] + p[4] and off == p[1] + addr - p[2]))]
        if len(matches) != 1:
            raise ValueError(f'{name} must be covered by exactly one LOAD segment')
        p = matches[0]
        if check_permissions:
            required = PF_R | (PF_W if flags & SHF_WRITE else 0) | (PF_X if flags & SHF_EXECINSTR else 0)
            if p[6] & required != required:
                raise ValueError(f'LOAD permissions do not cover section {name}')
            if flags & SHF_WRITE and p[6] & PF_X:
                raise ValueError(f'writable section {name} is in an executable segment')
        if name in layout:
            raise ValueError(f'duplicate allocated section {name}')
        # File offsets are intentionally excluded: segment splitting can change them.
        layout[name] = (typ, flags, addr, p[3] + addr - p[2], size, align,
                        None if typ == SHT_NOBITS else data[off:off + size])
    if not layout:
        raise ValueError('no allocated sections')
    return entry, layout, loads


def compare_layout(before, after):
    if before[0] != after[0]:
        raise ValueError('entry point changed')
    if before[1].keys() != after[1].keys():
        raise ValueError('allocated section names changed')
    for name in before[1]:
        if before[1][name] != after[1][name]:
            raise ValueError(f'allocated section {name} changed (address, size, flags, alignment or bytes)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('elf', type=Path, nargs='+')
    parser.add_argument('--baseline', type=Path,
                        help='compare one new ELF with an earlier ELF (RWE allowed in baseline)')
    args = parser.parse_args()
    if args.baseline and len(args.elf) != 1:
        parser.error('--baseline requires exactly one new ELF')
    failed = False
    for path in args.elf:
        try:
            current = read_layout(path.read_bytes())
            if args.baseline:
                compare_layout(read_layout(args.baseline.read_bytes(), False), current)
            flags = ', '.join(''.join(c for bit, c in ((PF_R, 'R'), (PF_W, 'W'), (PF_X, 'X'))
                                     if p[6] & bit) for p in current[2])
            print(f'PASS: {path}: LOAD {flags}; entry 0x{current[0]:08x}'
                  + ('; allocated layout and bytes unchanged' if args.baseline else ''))
        except (OSError, ValueError, struct.error) as exc:
            print(f'FAIL: {path}: {exc}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
