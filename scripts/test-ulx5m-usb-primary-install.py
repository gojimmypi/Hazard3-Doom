#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline tests for native USB primary installation and recovery."""
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

spec = importlib.util.spec_from_file_location('primary_install', Path(__file__).with_name('ulx5m-usb-primary-install.py'))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class Interface:
    bInterfaceClass, bInterfaceSubClass, bInterfaceProtocol = 0xfe, 1, 2


class Device:
    bcdDevice = 3

    def __init__(self, original):
        self.flash = bytearray(original)
        self.phase = 0
        self.length = self.crc = self.received = 0
        self.writes = []
        self.fail_block = None
        self.corrupt_tail = False
        self.bad_finish = False

    def __getitem__(self, key):
        return self if key == 0 else Interface()

    def ctrl_transfer(self, kind, req, value, index, data, timeout):
        if (kind, req) == (0xc0, 0x5d):
            return b'FWPM' + struct.pack('<5I', self.phase, self.length, self.crc, self.received, 0)
        if (kind, req) == (0xc0, 0x58):
            return b'FLM1' + struct.pack('<7I', p.m['FLASH_SIZE'], 4096, 256,
                                         p.PRIMARY_SIZE, p.m['FLASH_SIZE'] - p.PRIMARY_SIZE, 1, 0)
        if (kind, req) == (0xc0, 0x5a):
            return p.m['JEDEC'] + b'\0'
        if (kind, req) == (0xc0, 0x5b):
            offset = index * 65536 + value
            return self.flash[offset:offset + data]
        if (kind, req) == (0xa1, 5):
            return b'\x02'
        if (kind, req) == (0xa1, 3):
            return b'\x00\x00\x00\x00\x05\x00'
        self.writes.append((kind, req, value, index))
        if (kind, req) == (0x40, 0x5c):
            assert (value, index, data[:4]) == (1, 0x504d, b'U5WP')
            self.length, self.crc, token = struct.unpack('<III', data[4:])
            assert token == 0xc01d504d and self.length == p.PRIMARY_SIZE
            self.phase = 1
            return len(data)
        if (kind, req) == (0x21, 1):
            assert self.phase == 1 and index == 0 and value * 64 == self.received
            if value == self.fail_block:
                raise OSError('simulated disconnect')
            assert len(data) == 64 and self.received + 64 <= p.PRIMARY_SIZE
            self.flash[self.received:self.received + 64] = data
            self.received += 64
            return len(data)
        if (kind, req) == (0x40, 0x5e):
            assert (value, index, data) == (0x5afe, 0x504d, b'')
            assert self.received == self.length and zlib.crc32(self.flash[:self.length]) == self.crc
            self.phase = 3 if self.bad_finish else 2
            if self.corrupt_tail:
                self.flash[p.PRIMARY_SIZE] ^= 1
            return 0
        raise AssertionError((kind, req))


class Tests(unittest.TestCase):
    def setUp(self):
        self.original = p.m['SYNC'] + b'\x11' * (p.PRIMARY_SIZE - 4) + b'\x55' * (p.m['FLASH_SIZE'] - p.PRIMARY_SIZE)
        self.payload = p.m['SYNC'] + b'\x22' * (p.PRIMARY_SIZE - 4)
        self.device = Device(self.original)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.session = Path(self.tmp.name)
        self.auth = patch.object(p, 'authorize')
        self.authorization = self.auth.start()
        self.addCleanup(self.auth.stop)
        self.print_patch = patch('builtins.print')
        self.print_patch.start()
        self.addCleanup(self.print_patch.stop)

    def test_full_install_and_explicit_restore(self):
        p.perform(self.device, self.session, self.original, self.payload)
        self.assertEqual(self.device.flash, self.payload + self.original[p.PRIMARY_SIZE:])
        self.assertEqual(len(self.device.writes), 8194)
        self.assertTrue((self.session / 'install-verified.json').is_file())
        self.authorization.assert_called_once_with(p.CONFIRM_INSTALL)
        # A fresh SRAM load resets protocol state without altering flash.
        restored = Device(self.device.flash)
        p.perform(restored, self.session, self.original, self.payload, restore=True)
        self.assertEqual(restored.flash, self.original)
        self.assertTrue((self.session / 'restore-verified.json').is_file())
        self.authorization.assert_called_with(p.CONFIRM_RESTORE)

    def test_changed_backup_blocks_before_authorization(self):
        self.device.flash[-1] ^= 1
        with self.assertRaisesRegex(ValueError, 'Live full-chip'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.authorization.assert_not_called()
        self.assertFalse(self.device.writes)

    def test_wrong_writer_revision(self):
        self.device.bcdDevice = 2
        with self.assertRaisesRegex(ValueError, 'revision'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.authorization.assert_not_called()
        self.assertFalse(self.device.writes)

    def test_wrong_length_never_arms(self):
        with self.assertRaisesRegex(ValueError, '512 KiB'):
            p.send_partition(self.device, self.payload[:-1])
        self.assertFalse(self.device.writes)

    def test_cancel_no_attempt(self):
        self.authorization.side_effect = ValueError('cancel')
        with self.assertRaisesRegex(ValueError, 'cancel'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.assertFalse(self.device.writes)
        self.assertFalse((self.session / 'install-attempt.json').exists())

    def test_interrupted_write_no_retry(self):
        self.device.fail_block = 3
        with self.assertRaisesRegex(OSError, 'disconnect'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.assertTrue((self.session / 'install-attempt.json').is_file())
        self.assertFalse((self.session / 'install-verified.json').exists())
        count = len(self.device.writes)
        with self.assertRaisesRegex(ValueError, 'already attempted'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.assertEqual(count, len(self.device.writes))

    def test_interrupted_write_restores_from_fresh_sram(self):
        self.device.fail_block = 8
        with self.assertRaisesRegex(OSError, 'disconnect'):
            p.perform(self.device, self.session, self.original, self.payload)
        restored = Device(self.device.flash)
        p.perform(restored, self.session, self.original, self.payload, restore=True)
        self.assertEqual(restored.flash, self.original)
        self.assertTrue((self.session / 'restore-verified.json').is_file())

    def test_protected_tail_change_blocks_restore(self):
        self.device.corrupt_tail = True
        with self.assertRaisesRegex(ValueError, 'Protected bytes changed'):
            p.perform(self.device, self.session, self.original, self.payload)
        restored = Device(self.device.flash)
        with self.assertRaisesRegex(ValueError, 'Protected flash differs'):
            p.perform(restored, self.session, self.original, self.payload, restore=True)
        self.assertFalse(restored.writes)
        self.assertFalse((self.session / 'restore-attempt.json').exists())

    def test_finish_failure_is_not_verified(self):
        self.device.bad_finish = True
        with self.assertRaisesRegex(ValueError, 'FINISH failed'):
            p.perform(self.device, self.session, self.original, self.payload)
        self.assertTrue((self.session / 'install-attempt.json').exists())
        self.assertFalse((self.session / 'install-verified.json').exists())

    def test_restore_requires_recorded_attempt(self):
        with self.assertRaisesRegex(ValueError, 'No recorded'):
            p.perform(self.device, self.session, self.original, self.payload, restore=True)
        self.assertFalse(self.device.writes)

    def test_offline_plan_and_payload_tamper(self):
        image = self.payload[:20000]
        original = bytearray(self.original)
        original[p.SECONDARY:p.SECONDARY + 4] = p.m['SYNC']
        original = bytes(original)
        backup = 'usb-maintenance-test'
        with patch.object(p, 'BUILD', self.session), \
                patch.object(p, 'qualify_maintenance') as qualify, \
                patch.object(p, 'qualified_primary', return_value=image), \
                patch.object(p, 'read_backup', return_value=original):
            path = p.create_plan(backup, 'a' * 64, p.digest(image), 'b' * 64)
            qualify.assert_called_once_with('b' * 64)
            _, _, before, payload = p.load_plan(path.name)
            self.assertEqual(before, original)
            self.assertEqual(payload, image.ljust(p.PRIMARY_SIZE, b'\xff'))
            (path / 'primary-new.bin').write_bytes(payload[:-1] + b'\x00')
            with self.assertRaisesRegex(ValueError, 'payload or checksum'):
                p.load_plan(path.name)
        self.authorization.assert_not_called()
        self.assertFalse(self.device.writes)


if __name__ == '__main__':
    unittest.main()
