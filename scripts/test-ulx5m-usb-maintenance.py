#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline tests for the read-only ULX5M maintenance transport."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('maintenance', Path(__file__).with_name('ulx5m-usb-maintenance.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Interface:
    bInterfaceClass, bInterfaceSubClass, bInterfaceProtocol = 0xfe, 1, 2


class Device:
    bcdDevice = 2

    def __init__(self, data):
        self.data = data
        self.report = m.JEDEC + b'\0'
        self.calls = []
        self.short = False

    def __getitem__(self, key):
        return self if key == 0 else Interface()

    def ctrl_transfer(self, kind, req, value, index, length, timeout):
        assert kind == 0xc0 and req in (0x5a, 0x5b)
        self.calls.append((req, value, index, length))
        if req == 0x5a:
            return self.report
        address = (index << 16) | value
        return self.data[address:address + length - int(self.short)]


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = m.SYNC + bytes(range(256)) * 512
        self.device = Device(self.data)

    def test_probe(self):
        reference = self.data[:m.SAMPLE_SIZE]
        self.assertEqual(m.probe(self.device, m.digest(reference), sram=True), reference)
        self.assertEqual(sum(c[0] == 0x5b for c in self.device.calls), 384)

    def test_wrong_jedec(self):
        self.device.report = b'A251\x0f\xa1\x0b\0'
        with self.assertRaisesRegex(ValueError, 'JEDEC'):
            m.probe(self.device)
        self.assertTrue(all(c[0] == 0x5a for c in self.device.calls))

    def test_busy_or_wel(self):
        for flag in (1, 2):
            self.device.report = m.JEDEC + bytes([flag])
            with self.assertRaisesRegex(ValueError, 'busy'):
                m.probe(self.device)

    def test_reference_mismatch(self):
        with self.assertRaisesRegex(ValueError, 'independent reference'):
            m.probe(self.device, '0' * 64)

    def test_wrong_revision(self):
        self.device.bcdDevice = 1
        with self.assertRaisesRegex(ValueError, 'revision'):
            m.probe(self.device, sram=True)
        self.assertFalse(self.device.calls)

    def test_short_read(self):
        self.device.short = True
        with self.assertRaisesRegex(ValueError, 'Short USB'):
            m.probe(self.device)

    def test_address_crosses_64k(self):
        self.assertEqual(m.read_flash(self.device, 0xfff0, 65), self.data[0xfff0:0x10031])
        self.assertIn((0x5b, 16, 1, 32), self.device.calls)

    def test_range(self):
        for start, length in ((-1, 1), (0, 0), (m.FLASH_SIZE - 1, 2)):
            with self.assertRaisesRegex(ValueError, 'outside'):
                m.read_flash(self.device, start, length)
        self.assertFalse(self.device.calls)

    def test_backup(self):
        self.device.data = (self.data * 32)[:m.FLASH_SIZE]
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / 'new'
            result = m.backup(self.device, session)
            self.assertEqual(result['original_sha256'], m.digest(self.device.data))
            self.assertEqual((session / 'flash-before-a.bin').read_bytes(), self.device.data)
            self.assertEqual((session / 'flash-before-b.bin').read_bytes(), self.device.data)
            self.assertTrue((session / 'manifest.json').is_file())
            with self.assertRaises(FileExistsError):
                m.backup(self.device, session)

    def test_backup_mismatch(self):
        ref = self.data[:m.SAMPLE_SIZE]
        changed = self.data[:-1] + b'\0'
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'probe', return_value=ref), \
                patch.object(m, 'read_flash', side_effect=[self.data, changed]):
            session = Path(tmp) / 'new'
            with self.assertRaisesRegex(ValueError, 'differ'):
                m.backup(self.device, session)
            self.assertFalse((session / 'manifest.json').exists())

    def test_sram_workflow_delegates_only_read(self):
        expected = 'a' * 64
        with patch.object(m, 'is_wsl', return_value=True), \
                patch.object(m.subprocess, 'run') as run, patch.object(m, 'delegate') as delegate:
            self.assertEqual(m.main(['sram-probe', '--expected-sha256', expected]), 0)
            self.assertEqual(run.call_args.args[0][-1], 'test-primary')
            delegate.assert_called_once_with(['probe', '--expected-sha256', expected, '--sram'])


if __name__ == '__main__':
    unittest.main()
