# SPDX-License-Identifier: Apache-2.0
"""Check the RV32 ELF and flat binary before hardware bring-up."""
import argparse
import struct
from pathlib import Path

BASE = 0x20400000
STACK_BOTTOM = BASE + 64 * 1024 - 4096


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(elf, binary, base=BASE, stack_bottom=STACK_BOTTOM):
    require(len(elf) >= 52 and elf[:7] == b'\x7fELF\x01\x01\x01',
            'Expected little-endian ELF32')
    header = struct.unpack_from('<16sHHIIIIIHHHHHH', elf)
    _, kind, machine, _, entry, phoff, _, _, _, phsize, phnum, *_ = header
    require(kind == 2 and machine == 243, 'Expected executable RISC-V ELF')
    require(entry == base, 'Unexpected entry address')
    require(phsize == 32 and phoff + phsize * phnum <= len(elf),
            'Invalid program header table')
    require(0 < len(binary) <= stack_bottom - base, 'Invalid binary length')
    executable_entry = False
    file_end = base
    for i in range(phnum):
        kind, offset, vaddr, paddr, filesz, memsz, flags, _ = struct.unpack_from(
            '<IIIIIIII', elf, phoff + i * phsize)
        if kind != 1 or memsz == 0:
            continue
        require(base <= paddr == vaddr and paddr + memsz <= stack_bottom,
                'Load segment outside reserved application memory')
        require(filesz <= memsz and offset + filesz <= len(elf),
                'Invalid segment file extent')
        if filesz:
            start = paddr - base
            require(binary[start:start + filesz] == elf[offset:offset + filesz],
                    'Binary differs from ELF load segment')
            file_end = max(file_end, paddr + filesz)
        if flags & 1 and paddr <= entry < paddr + filesz:
            executable_entry = True
    require(executable_entry, 'Entry is not in executable file-backed memory')
    require(len(binary) == file_end - base, 'Unexpected trailing binary bytes')
    print(f'PASS: RV32 ELF entry 0x{entry:08x}, {len(binary)} binary bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('elf', type=Path)
    parser.add_argument('binary', type=Path)
    parser.add_argument('--base', type=lambda value: int(value, 0), default=BASE)
    parser.add_argument('--stack-bottom', type=lambda value: int(value, 0), default=STACK_BOTTOM)
    args = parser.parse_args()
    try:
        check(args.elf.read_bytes(), args.binary.read_bytes(), args.base, args.stack_bottom)
    except (ValueError, OSError, struct.error) as exc:
        parser.exit(1, f'FAIL: {exc}\n')
