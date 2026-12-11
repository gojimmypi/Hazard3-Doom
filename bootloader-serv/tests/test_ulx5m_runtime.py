#!/usr/bin/env python3
"""Offline tests for explicit runtime image and host handoff guards."""
import unittest
from types import SimpleNamespace
from unittest import mock

from cfgcmd_codec import CMD_CHG_STATUS, CMD_CFGRST, CMD_JUMP, packet
from ulx5m_bootloader import BOOTSTRAP
import ulx5m_dfu_update as updater
import ulx5m_runtime as runtime


def runtime_image(address=0, status=None):
    prefix = bytes.fromhex('d901ed96104dd6')
    if status is None:
        status = bytes.fromhex('1F 10 08 21 C3 00 00 00 00 00 00 00')
    return (prefix + bytes(256) + packet(CMD_CHG_STATUS, status) +
            packet(CMD_CFGRST, b'\x00') + packet(CMD_JUMP, address.to_bytes(4, 'little')))


class FakeDevice:
    def __init__(self, revision, protocol, port=(1, 2)):
        self.bcdDevice = revision
        self.bus = 1
        self.port_numbers = port
        self.intf = SimpleNamespace(bInterfaceClass=0xfe, bInterfaceSubClass=1,
                                    bInterfaceProtocol=protocol)
        self.calls = []

    def __getitem__(self, key):
        if key == 0:
            return {(0, 0): self.intf}
        raise KeyError(key)

    def set_configuration(self):
        self.calls.append('configure')

    def ctrl_transfer(self, request_type, request, value, index, data, **kwargs):
        self.calls.append((request_type, request, value, index, data))
        if (request_type, request) == (0xa1, 5):
            return b'\x00' if self.bcdDevice == runtime.RUNTIME_REVISION else b'\x02'
        return 0


class RuntimeTests(unittest.TestCase):
    def test_return_rom(self):
        self.assertEqual(runtime.derive_return(runtime_image()), BOOTSTRAP)
        no_gpio_status = bytes.fromhex('1F 10 00 21 C3 00 00 00 00 00 00 00')
        self.assertEqual(runtime.derive_return(runtime_image(status=no_gpio_status)), BOOTSTRAP)
        with self.assertRaisesRegex(ValueError, 'address zero'):
            runtime.derive_return(runtime_image(0x201000))
        with self.assertRaisesRegex(ValueError, 'SPI-active'):
            runtime.derive_return(runtime_image(status=bytes(12)))
        bad = bytearray(runtime_image()); bad[-1] ^= 1
        with self.assertRaisesRegex(ValueError, 'CRC'):
            runtime.derive_return(bad)

    def test_explicit_image_opt_in(self):
        image = runtime_image()
        with self.assertRaisesRegex(ValueError, 'not a secondary'):
            updater.check_image(image)
        self.assertEqual(updater.check_image(image, runtime_image=True), updater.zlib.crc32(image))
        with self.assertRaisesRegex(ValueError, 'address zero'):
            updater.check_image(runtime_image(0x201000), runtime_image=True)

    def test_same_port_handoff(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        find = mock.Mock(side_effect=[[app], [], [primary]])
        with mock.patch.object(runtime.time, 'sleep'):
            runtime.enter_dfu(find, mock.Mock(), OSError)
        self.assertEqual(app.calls[-1], (0x21, 0, 1000, 0, b''))
        self.assertIn((0x40, 0x70, 0x554c, 0, b''), primary.calls)
        self.assertEqual(primary.calls[-1], (0xa1, 5, 0, 0, 1))

    def test_reject_other_ports_and_multiple_devices(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2, port=(1, 3))
        with self.assertRaisesRegex(ValueError, 'different physical USB port'):
            runtime.enter_dfu(mock.Mock(side_effect=[[app], [primary]]), mock.Mock(), OSError)
        self.assertEqual(primary.calls, [])
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            runtime.enter_dfu(lambda: [app, primary], mock.Mock(), OSError)
        with self.assertRaisesRegex(ValueError, 'claim-capable'):
            runtime.claim(FakeDevice(1, 2))
        app.port_numbers = None
        with self.assertRaisesRegex(ValueError, 'physical port path'):
            runtime.enter_dfu(lambda: [app], mock.Mock(), OSError)


if __name__ == '__main__':
    unittest.main()
