#!/usr/bin/env python3
"""Offline tests; no USB hardware or PyUSB required."""
import hashlib
import unittest
from unittest import mock
from types import SimpleNamespace

import ulx5m_usb_reliability as reliability
import ulx5m_runtime as runtime


class Device:
    def __init__(self, primary, reference=None):
        self.bcdDevice = runtime.PRIMARY_REVISION if primary else runtime.RUNTIME_REVISION
        self.bus, self.port_numbers, self.address = 1, (2,), 5
        self.protocol = 2 if primary else 1
        self.reference = reference
        self.calls = []

    def __getitem__(self, index):
        return {(0, 0): SimpleNamespace(bInterfaceClass=0xfe,
                bInterfaceSubClass=1, bInterfaceProtocol=self.protocol)}

    def set_configuration(self):
        self.calls.append('configure')

    def ctrl_transfer(self, kind, req, value, index, data, **kwargs):
        self.calls.append((kind, req, value, index, data))
        if (kind, req) == (0x40, 0x70):
            return 0
        if (kind, req) == (0xa1, 5):
            return bytes([2 if self.protocol == 2 else 0])
        if (kind, req) == (0xc0, 0x5d):
            return b'FWTF' + bytes(20)
        if (kind, req) == (0xc0, 0x5a):
            return b'A251\x1f\x42\x16\x00'
        if (kind, req) == (0xc0, 0x5b):
            start = value | index << 16
            return self.reference[start:start + data]
        raise AssertionError('Unexpected request')


class ReliabilityTests(unittest.TestCase):
    def test_evidence_fails_closed(self):
        ref = bytes(reliability.FLASH_SIZE)
        evidence = dict(source_sha='a'*40, primary_sha256='b'*64,
                        runtime_sha256='c'*64, flash_sha256=hashlib.sha256(ref).hexdigest(),
                        direct_usb=True, claim_fix_verified=True, startup_passed=True,
                        cold_boots_passed=10)
        reliability.validate_evidence(evidence, 'primary', ref)
        for key, value in [('direct_usb', False), ('claim_fix_verified', False),
                           ('startup_passed', False), ('cold_boots_passed', 9)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                reliability.validate_evidence(dict(evidence, **{key: value}), 'primary', ref)
        with self.assertRaises(ValueError):
            reliability.validate_evidence(evidence, 'primary', b'bad')
        reliability.validate_evidence(evidence, 'runtime', None)
        for role, baseline in [('runtime', None), ('primary', ref)]:
            reliability.validate_evidence(dict(evidence, pll={}), role, baseline)
        with self.assertRaises(ValueError):
            reliability.validate_evidence(dict(evidence, flash_sha256='0'*64), 'primary', ref)

    @mock.patch.object(reliability.time, 'sleep')
    def test_primary_same_handle_claim_then_only_in(self, sleep):
        ref = bytes(range(256)) * (reliability.FLASH_SIZE // 256)
        dev = Device(True, ref)
        reliability.stress(dev, 'primary', ref, transfers=3, seconds=0, reads=3)
        self.assertEqual(dev.calls[:3], ['configure',
                         (0x40, 0x70, 0x554c, 0, b''), (0xa1, 5, 0, 0, 1)])
        self.assertTrue(all(c[0] & 0x80 for c in dev.calls[3:]))
        samples = [c for c in dev.calls if isinstance(c, tuple) and c[:2] == (0xc0, 0x5b)]
        self.assertEqual(len(samples), 3)
        self.assertEqual(samples[-1][2] | samples[-1][3] << 16, reliability.FLASH_SIZE - 32)

    @mock.patch.object(reliability.time, 'sleep')
    def test_runtime_no_claim_or_detach(self, sleep):
        dev = Device(False)
        reliability.stress(dev, 'runtime', None, transfers=3, seconds=0)
        self.assertEqual(dev.calls, ['configure'] + [(0xa1, 5, 0, 0, 1)] * 3)

    def test_first_error_is_terminal(self):
        dev = Device(False)
        with mock.patch.object(dev, 'ctrl_transfer', side_effect=OSError(71, 'Protocol error')) as ctrl:
            with self.assertRaises(OSError):
                reliability.stress(dev, 'runtime', None, transfers=3, seconds=0)
            ctrl.assert_called_once()

    @mock.patch.object(reliability.time, 'sleep')
    def test_duration_gate_continues_after_minimum_count(self, sleep):
        dev = Device(False)
        clock = [0.0]
        sleep.side_effect = lambda interval: clock.__setitem__(0, clock[0] + interval)
        with mock.patch.object(reliability.time, 'monotonic', side_effect=lambda: clock[0]):
            reliability.stress(dev, 'runtime', None, transfers=1, seconds=0.3)
        self.assertGreaterEqual(len(dev.calls) - 1, 3)

    def test_wrong_role_no_traffic(self):
        dev = Device(False)
        with self.assertRaisesRegex(ValueError, 'revision'):
            reliability.stress(dev, 'primary', None, transfers=1, seconds=0)
        self.assertEqual(dev.calls, [])

    def test_flash_mismatch_stops(self):
        ref = bytes(reliability.FLASH_SIZE)
        dev = Device(True, ref)
        with self.assertRaisesRegex(ValueError, 'Flash mismatch'):
            reliability.stress(dev, 'primary', b'\xff' * len(ref), transfers=1, seconds=0, reads=1)


if __name__ == '__main__':
    unittest.main()
