#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline tests for the read-only ULX5M maintenance transport."""
import errno
import importlib.util
from pathlib import Path
import tempfile
import struct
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


class WriterDevice(Device):
    bcdDevice = 3

    def __init__(self, data):
        super().__init__(data)
        self.writer_status = b'FWPM' + bytes(20)
        self.layout = b'FLM1' + struct.pack('<7I', m.FLASH_SIZE, 4096, 256,
                                           0x80000, m.FLASH_SIZE - 0x80000, 1, 0)

    def ctrl_transfer(self, kind, req, value, index, length, timeout):
        assert kind == 0xc0
        if req == 0x5d:
            return self.writer_status
        if req == 0x58:
            return self.layout
        return super().ctrl_transfer(kind, req, value, index, length, timeout)


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = m.SYNC + bytes(range(256)) * 512
        self.device = Device(self.data)

    def test_factory_read_blank_and_wrong_identity(self):
        class FactoryDevice(Device):
            profile = b'FWTF' + bytes(20)
            state = b'\x02'
            claimed = False
            def set_configuration(self):
                self.claimed = False
                self.calls.append('configure')
            def ctrl_transfer(self, kind, req, value, index, length, timeout):
                if (kind, req) == (0x40, 0x70):
                    assert (value, index, length) == (0x554c, 0, b'')
                    self.calls.append('claim')
                    self.claimed = True
                    return 0
                assert self.claimed, 'factory read did not claim this device'
                if (kind, req) == (0xa1, 5):
                    self.calls.append('getstate')
                    return self.state
                assert kind == 0xc0
                if req == 0x5d:
                    self.calls.append('status')
                    return self.profile
                return super().ctrl_transfer(kind, req, value, index, length, timeout)
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'FLASH_SIZE', 8192):
            output = Path(tmp) / 'flash.bin'
            dev = FactoryDevice(b'\xff' * 8192)
            m.factory_read(dev, output)
            self.assertEqual(output.read_bytes(), dev.data)
            self.assertEqual(dev.calls[:4], ['configure', 'claim', 'getstate', 'status'])
            with self.assertRaises(FileExistsError):
                m.factory_read(dev, output)
            dev.profile = b'FWTN' + bytes(20)
            with self.assertRaisesRegex(ValueError, 'FWTF'):
                m.factory_read(dev, Path(tmp) / 'wrong.bin')
            dev.profile = b'FWTF' + struct.pack('<5I', 1, 0, 0, 0, 0)
            with self.assertRaisesRegex(ValueError, 'active or failed'):
                m.factory_read(dev, Path(tmp) / 'armed.bin')

            # FINISH leaves DFU download-idle; only verified writer phase 2 is safe.
            dev.state = b'\x05'
            dev.profile = b'FWTF' + struct.pack('<5I', 2, 0, 0, 0, 0)
            m.factory_read(dev, Path(tmp) / 'post-write.bin')
            dev.profile = b'FWTF' + bytes(20)
            with self.assertRaisesRegex(ValueError, 'without verified writer completion'):
                m.factory_read(dev, Path(tmp) / 'unverified.bin')

            # A failed claim must not reach any SPI or writer-status request.
            dev.calls.clear()
            dev.state = b'\x0a'
            with self.assertRaisesRegex(ValueError, 'dfuIDLE'):
                m.factory_read(dev, Path(tmp) / 'claim-failed.bin')
            self.assertEqual(dev.calls, ['configure', 'claim', 'getstate'])

            # Strict acceptance never retries the first failed SPI request.
            dev.state = b'\x02'
            original = dev.ctrl_transfer
            def fail_read(kind, req, value, index, length, timeout):
                if req == 0x5b:
                    raise OSError(errno.EIO, 'test failure')
                return original(kind, req, value, index, length, timeout)
            with patch.object(dev, 'ctrl_transfer', side_effect=fail_read) as transfer:
                with self.assertRaises(OSError):
                    m.factory_read(dev, Path(tmp) / 'interrupted.bin')
                flash_reads = [c for c in transfer.call_args_list if c.args[1] == 0x5b]
                self.assertEqual(len(flash_reads), 1)
            self.assertFalse((Path(tmp) / 'interrupted.bin').exists())

    def test_factory_read_wsl_path_conversion(self):
        with patch.object(m, 'is_wsl', return_value=True), \
                patch.object(m.subprocess, 'check_output', return_value='C:\\path with spaces\\flash.bin\n'), \
                patch.object(m, 'delegate') as delegate:
            self.assertEqual(m.main(['factory-read', '--output', 'path with spaces/flash.bin']), 0)
            delegate.assert_called_once_with(['factory-read', '--output', 'C:\\path with spaces\\flash.bin'])

    def test_probe(self):
        reference = self.data[:m.SAMPLE_SIZE]
        self.assertEqual(m.probe(self.device, m.digest(reference), sram=True), reference)
        self.assertEqual(sum(c[0] == 0x5b for c in self.device.calls), 384)

    def test_writer_probe(self):
        writer = WriterDevice(self.data)
        reference = self.data[:m.SAMPLE_SIZE]
        self.assertEqual(m.probe(writer, m.digest(reference), writer=True), reference)
        with self.assertRaisesRegex(ValueError, 'revision'):
            m.probe(writer)
        with self.assertRaisesRegex(ValueError, 'revision'):
            m.probe(self.device, writer=True)

    def test_writer_rejects_armed_and_wrong_layout(self):
        writer = WriterDevice(self.data)
        writer.writer_status = b'FWPM' + struct.pack('<5I', 1, 0x80000, 0, 0, 0)
        with self.assertRaisesRegex(ValueError, 'disarmed'):
            m.probe(writer, writer=True)
        writer.writer_status = b'FWPM' + bytes(20)
        writer.layout = b'FLM1' + bytes(28)
        with self.assertRaisesRegex(ValueError, 'protected range'):
            m.probe(writer, writer=True)
        self.assertFalse(writer.calls)

    def test_sram_writer_delegates_read_only(self):
        expected = 'a' * 64
        with patch.object(m, 'is_wsl', return_value=True), \
                patch.object(m, 'verified_backup') as backup, \
                patch.object(m, 'sram_writer_probe') as load, patch.object(m, 'delegate') as delegate:
            self.assertEqual(m.main(['sram-writer-probe', '--expected-sha256', expected]), 1)
            load.assert_not_called()
            self.assertEqual(m.main(['sram-writer-probe', '--expected-sha256', expected,
                                     '--backup-session', 'session']), 0)
            backup.assert_called_once_with(Path('session'), expected)
            load.assert_called_once_with()
            delegate.assert_called_once_with(['writer-probe', '--expected-sha256', expected])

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

    def test_read_retry_preserves_address(self):
        transfer = self.device.ctrl_transfer
        calls = []
        def flaky(kind, req, value, index, length, timeout):
            if req == 0x5b:
                calls.append((value, index, length))
                if len(calls) == 1:
                    raise OSError(errno.EIO, 'transient')
            return transfer(kind, req, value, index, length, timeout)
        with patch.object(self.device, 'ctrl_transfer', side_effect=flaky), \
                patch.object(m.time, 'sleep'):
            self.assertEqual(m.read_flash(self.device, 0xfff0, 65),
                             self.data[0xfff0:0x10031])
        self.assertEqual(calls[:2], [(0xfff0, 0, 32)] * 2)
        self.assertEqual(calls[2:], [(16, 1, 32), (48, 1, 1)])

    def test_read_retry_bounded_and_no_disconnect_retry(self):
        for code, count in ((errno.EIO, 4), (errno.ETIMEDOUT, 4),
                            (errno.ENODEV, 1), (errno.EPIPE, 1)):
            with self.subTest(code=code), \
                    patch.object(self.device, 'ctrl_transfer',
                                 side_effect=OSError(code, 'test')) as transfer, \
                    patch.object(m.time, 'sleep'):
                with self.assertRaises(OSError):
                    m.read_chunk(self.device, 0x1234, 32)
                self.assertEqual(transfer.call_count, count)
                for call in transfer.call_args_list:
                    self.assertEqual(call.args, (0xc0, 0x5b, 0x1234, 0, 32))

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
            m.verified_backup(session, m.digest(self.device.data[:m.SAMPLE_SIZE]))
            (session / 'flash-before-b.bin').write_bytes(b'incomplete')
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                m.verified_backup(session, m.digest(self.device.data[:m.SAMPLE_SIZE]))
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
