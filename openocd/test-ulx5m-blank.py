"""Synthetic erase evidence. Only the fake device below is used."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import ulx5m_blank as gate

GOOD = """Read Flash JEDEC ID: 0x1f4216
Detected: Renesas AT25QL321 64 sectors size: 32Mb
Read flash : [====] 100.00%
Done
"""
SCAN = 'index 0:\n idcode 0x20000001\n irlength 6\n'
PORT = (1, (1,))
CYCLE = bytes.fromhex('1f4216 0002 000000 0202 000000 0102 1f4216 0002')


class Device:
    idVendor, idProduct, bcdDevice = gate.VID, gate.PID, 2
    bus, port_numbers = PORT
    bInterfaceClass, bInterfaceSubClass, bInterfaceProtocol = 254, 1, 2
    cursor = 0
    fault = None

    def __getitem__(self, key):
        return self

    def ctrl_transfer(self, direction, cmd, value, index, size, timeout):
        assert direction in (0xa1, 0xc0)
        if self.fault == 'ones':
            return b'\xff' * size
        if cmd == 0x5b:
            assert (index << 16 | value) == self.cursor and size == 32
            self.cursor += size
            if self.fault == 'timeout':
                raise TimeoutError
            if self.fault == 'short':
                return b'\xff' * 31
            if self.fault == 'dirty' and self.cursor == gate.FLASH_SIZE:
                return bytes(32)
            return b'\xff' * 32
        if self.fault == 'late' and self.cursor == gate.FLASH_READ_CHUNK:
            return b'\xff' * size
        return {5: b'\x02', 0x5d: b'FWTF' + bytes(20), 0x58: gate.LAYOUT,
                0x5a: gate.ID + b'\0'}[cmd]


class Blank(unittest.TestCase):
    def test_wrong_evidence(self):
        for sample in (b'', bytes(4), b'\xff'*4, bytes([0,2,0,0]), bytes([0,2,1,2]),
                       bytes([0,2,255,0]), bytes([0,0,1,0])):
            with self.assertRaises(ValueError):
                gate.check_cycle(sample)
        gate.check_cycle(CYCLE)
        for offset in (0, 3, 4, 8, 13, 14, 16, 18, 19):
            bad = bytearray(CYCLE)
            bad[offset] = 0xff
            with self.assertRaises(ValueError):
                gate.check_cycle(bytes(bad))
        with self.assertRaises(ValueError):
            gate.check_cycle(CYCLE[:10] + CYCLE[-5:])
        for bad in ('FAIL\n'+GOOD, GOOD.replace('1f4216','0fa10b'), GOOD.replace('64','128'),
                    GOOD.replace('100.00','98.00'), GOOD + 'JEDEC ID: ffffff', GOOD+GOOD):
            with self.assertRaises(ValueError):
                gate.check_chunk(subprocess.CompletedProcess([], 0, bad), 0)
        with self.assertRaises(subprocess.CalledProcessError):
            gate.check_chunk(subprocess.CompletedProcess([], 1, GOOD), 0)

    def test_native_faults(self):
        for fault in ('ones', 'late', 'short', 'dirty', 'timeout'):
            device = Device()
            device.fault = fault
            with self.assertRaises((ValueError, TimeoutError)):
                gate.native_blank(device, PORT)
            if fault == 'timeout':
                self.assertEqual(device.cursor, 32)
        with self.assertRaises(ValueError):
            gate.native_blank(Device(), (1, (2,)))

    def test_staged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            session = root / 'evidence'
            stock = root / 'mock'
            stock.write_bytes(b'mock')
            a, b = root / 'a', root / 'b'
            baseline = gate.primary().ljust(gate.FLASH_SIZE, b'\xff')
            for path in (a, b):
                path.write_bytes(baseline)

            def fake(args, **kw):
                if args[-1] == '--detect':
                    return subprocess.CompletedProcess(args, 0, SCAN)
                self.assertEqual(args[5], '--dump-flash')
                (kw['cwd'] / args[-1]).write_bytes(b'\xff' * gate.FLASH_READ_CHUNK)
                return subprocess.CompletedProcess(args, 0, GOOD)

            with patch.object(gate, 'STOCK', sha256(b'mock').hexdigest()), \
                    patch('subprocess.run', side_effect=fake):
                gate.read_jtag(stock, session)
                params = (session, Device(), PORT, a, b, sha256(baseline).hexdigest(), CYCLE)
                receipt = session / 'jtag.json'
                saved = receipt.read_bytes()
                record = json.loads(saved)
                record[2].pop()
                receipt.write_text(json.dumps(record))
                with self.assertRaises(ValueError):
                    gate.verify_erasure(*params)
                receipt.write_bytes(saved)
                b.write_bytes(gate.BLANK)
                with self.assertRaises(ValueError):
                    gate.verify_erasure(*params)
                b.write_bytes(baseline[:-1])
                with self.assertRaises(ValueError):
                    gate.verify_erasure(*params)
                b.write_bytes(baseline)
                with self.assertRaises(ValueError):
                    gate.verify_erasure(session, Device(), PORT, a, a,
                                        sha256(baseline).hexdigest(), CYCLE)
                with self.assertRaises(ValueError):
                    gate.verify_erasure(session, Device(), PORT, a, b, '0' * 64, CYCLE)
                for path in (a, b):
                    path.write_bytes(gate.BLANK)
                with self.assertRaises(ValueError):
                    gate.verify_erasure(session, Device(), PORT, a, b,
                                        sha256(gate.BLANK).hexdigest(), CYCLE)
                for path in (a, b):
                    path.write_bytes(baseline)
                self.assertEqual(params[1].cursor, 0)
                self.assertEqual(gate.verify_erasure(*params), sha256(gate.BLANK).hexdigest())
                self.assertEqual(params[1].cursor, gate.FLASH_SIZE)
                with self.assertRaises(ValueError):
                    gate.verify_erasure(*params)


if __name__ == '__main__':
    unittest.main()
