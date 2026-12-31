"""Offline fixtures only."""
from pathlib import Path
import tempfile
import unittest
from hashlib import sha256
from unittest.mock import patch

import ulx5m_evidence as evidence

from ulx5m_evidence import FLASH_SIZE, PRIMARY_SIZE, compare, primary


class Evidence(unittest.TestCase):
    def test_pinned_primary(self):
        payload = primary()
        self.assertEqual(len(payload), PRIMARY_SIZE)
        self.assertEqual(sha256(payload[:421539]).hexdigest(), evidence.BOOT)
        self.assertEqual(payload[421539:], b'\xff' * (PRIMARY_SIZE - 421539))
        self.assertEqual(sha256(payload).hexdigest(), evidence.PAYLOAD)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = root / 'bin/fpga_ulx5m_gs_bootloader.bit'
            image.parent.mkdir()
            with patch.object(evidence, 'ROOT', root):
                for bad in (payload[:421538], payload[:421539] + b'\xff',
                            b'\xff' * 421539,
                            payload[:421538] + bytes([payload[421538] ^ 1])):
                    image.write_bytes(bad)
                    with self.assertRaisesRegex(ValueError, 'Unqualified primary'):
                        primary()
                image.write_bytes(payload[:421539])
                with patch.object(evidence, 'PAYLOAD', '0' * 64):
                    with self.assertRaisesRegex(ValueError, 'Wrong primary payload'):
                        primary()

    def test_comparison(self):
        expected = primary().ljust(FLASH_SIZE, b'\xff')
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / 'a', Path(tmp) / 'b'
            a.write_bytes(expected)
            b.write_bytes(expected)
            compare(a, b)
            with self.assertRaises(ValueError):
                compare(a, a)
            alias = Path(tmp) / 'alias'
            alias.hardlink_to(a)
            with self.assertRaises(ValueError):
                compare(a, alias)
            for offset in (0, PRIMARY_SIZE - 1, PRIMARY_SIZE, 0x201000, FLASH_SIZE - 1):
                bad = bytearray(expected)
                bad[offset] ^= 1
                b.write_bytes(bad)
                with self.assertRaises(ValueError):
                    compare(a, b)
            b.write_bytes(expected[:-1])
            with self.assertRaises(ValueError):
                compare(a, b)
            for path in (a, b):
                path.write_bytes(b'\xff' * FLASH_SIZE)
            with self.assertRaisesRegex(ValueError, 'indeterminate'):
                compare(a, b)


if __name__ == '__main__':
    unittest.main()
