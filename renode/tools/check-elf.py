#!/usr/bin/env python3
"""Reject malformed or unexpectedly linked standalone probe ELF files."""
import hashlib
from pathlib import Path
import struct
import sys


def check(path):
    data = path.read_bytes()
    if len(data) < 52 or data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError('expected ELF32 little-endian')
    typ, machine, version, entry, phoff, _, flags, ehsize, phsize, phnum, *_ = struct.unpack_from('<HHIIIIIHHHHHH', data, 16)
    if (typ, machine, version, entry, ehsize, phsize) != (2, 243, 1, 0x20400000, 52, 32):
        raise ValueError('unexpected ELF type, machine, entry or header sizes')
    if not flags & 1 or flags & 0xe:
        raise ValueError('expected RVC and ILP32 soft-float ABI without RVE')
    if not phnum or phoff < ehsize or phoff + phsize * phnum > len(data):
        raise ValueError('invalid program header table')
    loaded_entry = False
    ranges = []
    for i in range(phnum):
        kind, off, va, pa, filesz, memsz, perm, align = struct.unpack_from('<8I', data, phoff + i * phsize)
        if kind in (2, 3):
            raise ValueError('unexpected dynamic segment or interpreter')
        if kind != 1:
            continue
        if va != pa or not (0x20400000 <= va < va + memsz <= 0x20401000):
            raise ValueError('load segment outside standalone probe code range')
        if filesz > memsz or off + filesz > len(data):
            raise ValueError('invalid segment file extent')
        if align > 1 and (align & (align - 1) or va % align != off % align):
            raise ValueError('invalid load segment alignment')
        if any(va < end and start < va + memsz for start, end in ranges):
            raise ValueError('overlapping load segments')
        ranges.append((va, va + memsz))
        # A compressed RISC-V instruction still requires two file-backed bytes.
        loaded_entry |= bool(perm & 1 and va <= entry and entry + 2 <= va + filesz)
    if not loaded_entry:
        raise ValueError('entry not backed by executable file data')
    print(f'PASS: {path} ELF32 RISC-V entry=0x{entry:08x} sha256={hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Usage: check-elf.py FILE.elf [FILE.elf ...]')
    for name in sys.argv[1:]:
        try:
            check(Path(name))
        except (OSError, ValueError, struct.error) as error:
            sys.exit(f'FAIL: {name}: {error}')
