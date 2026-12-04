"""Host-only positive and negative ELF validator tests; no compiler needed."""
import contextlib
import importlib.util
import io
from pathlib import Path
import struct
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location(
    'check_elf', Path(__file__).resolve().parents[1] / 'tools/check-elf.py')
CHECK_ELF = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK_ELF)

ENTRY = 0x20400000


def fixture():
    """Minimal static ELF32 RISC-V executable with one file-backed segment."""
    ident = b'\x7fELF\x01\x01\x01' + bytes(9)
    header = struct.pack('<HHIIIIIHHHHHH', 2, 243, 1, ENTRY,
                         52, 0, 1, 52, 32, 1, 0, 0, 0)
    segment = struct.pack('<8I', 1, 0x100, ENTRY, ENTRY, 4, 4, 5, 4)
    return bytearray((ident + header + segment).ljust(0x100, b'\0')
                     + b'\x6f\x00\x00\x00')


class ElfValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'probe.elf'

    def check(self, data):
        self.path.write_bytes(data)
        with contextlib.redirect_stdout(io.StringIO()):
            CHECK_ELF.check(self.path)

    def test_valid(self):
        self.check(fixture())

    def test_reject_invalid_headers_and_segments(self):
        # ELF32 header offsets and first program-header offsets per ELF spec.
        cases = (
            ('wrong class', 4, 'B', 2),
            ('wrong machine', 18, 'H', 62),
            ('wrong entry', 24, 'I', ENTRY + 4),
            ('wrong ABI', 36, 'I', 3),
            ('overlapping header table', 28, 'I', 4),
            ('truncated header table', 44, 'H', 32),
            ('no program headers', 44, 'H', 0),
            ('dynamic segment', 52, 'I', 2),
            ('interpreter segment', 52, 'I', 3),
            ('file offset outside file', 56, 'I', 0x200),
            ('wrong virtual address', 60, 'I', ENTRY - 4),
            ('wrong physical address', 64, 'I', ENTRY + 4),
            ('file larger than memory', 68, 'I', 8),
            ('entry only one byte', 68, 'I', 1),
            ('segment outside reserved RAM', 72, 'I', 0x1001),
            ('non-executable entry', 76, 'I', 4),
            ('invalid alignment', 80, 'I', 3),
        )
        for name, offset, fmt, value in cases:
            with self.subTest(name=name):
                data = fixture()
                struct.pack_into('<' + fmt, data, offset, value)
                with self.assertRaises(ValueError):
                    self.check(data)

    def test_truncated_file(self):
        for size in (0, 51, 83, 0x103):
            with self.subTest(size=size), self.assertRaises(ValueError):
                self.check(fixture()[:size])

    def test_overlapping_segments(self):
        data = fixture()
        struct.pack_into('<H', data, 44, 2)
        data[84:116] = data[52:84]
        with self.assertRaisesRegex(ValueError, 'overlapping load segments'):
            self.check(data)


if __name__ == '__main__':
    unittest.main()
