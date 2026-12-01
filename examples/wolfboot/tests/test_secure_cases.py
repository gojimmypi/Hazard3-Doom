# SPDX-License-Identifier: Apache-2.0
import importlib.util
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location('make_cases', Path(__file__).resolve().parents[1] / 'secure/make_cases.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class Cases(unittest.TestCase):
    def setUp(self):
        self.payload = b'abc'
        prefix = b'WOLF' + struct.pack('<IHH', 3, 0x20, 64)
        self.image = (prefix + b'x' * 64).ljust(256, b'\xff') + self.payload
        self.wrong = (prefix + b'y' * 64).ljust(256, b'\xff') + self.payload

    def test_cases(self):
        result = mod.cases(self.image, self.wrong, self.payload)
        self.assertEqual(len(result), 8)
        self.assertTrue(all(len(data) == 65536 for data in result.values()))
        self.assertEqual(result['valid'][4:4 + len(self.image)], self.image)
        self.assertEqual(result['payload-corrupt'][260], ord('a') ^ 1)
        self.assertEqual(result['signature-corrupt'][16], ord('x') ^ 1)
        self.assertEqual(struct.unpack_from('<I', result['truncated'])[0], len(self.image) - 1)
        self.assertEqual(result['wrong-key'][4:4 + len(self.wrong)], self.wrong)
        self.assertEqual(struct.unpack_from('<I', result['oversized'], 8)[0], 0xffffffff)
        self.assertEqual(result['empty'], bytes(65536))

    def test_invalid_payload(self):
        with self.assertRaises(ValueError):
            mod.cases(self.image, self.wrong, b'def')

    def test_same_signature(self):
        with self.assertRaises(ValueError):
            mod.cases(self.image, self.image, self.payload)

    def test_missing_signature(self):
        with self.assertRaises(ValueError):
            mod.signature_offset(self.image[:8] + bytes(248))


if __name__ == '__main__':
    unittest.main(verbosity=2)
