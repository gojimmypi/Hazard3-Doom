#!/usr/bin/env python3
"""Offline tests for explicit runtime image and host handoff guards."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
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
    def test_require_no_device_is_read_only_and_rejects_existing_primary(self):
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        core = SimpleNamespace(find=mock.Mock(side_effect=[[], [primary]]))
        util = SimpleNamespace(dispose_resources=mock.Mock())
        usb = SimpleNamespace(core=core, util=util)
        with mock.patch.dict(runtime.sys.modules, {'usb': usb, 'usb.core': core, 'usb.util': util}):
            self.assertEqual(runtime.main(['require-no-device']), 0)
            self.assertEqual(runtime.main(['require-no-device']), 1)
        self.assertEqual(primary.calls, [])
        util.dispose_resources.assert_called_once_with(primary)

    def test_return_rom(self):
        self.assertEqual(runtime.derive_return(runtime_image()), BOOTSTRAP)
        no_gpio_status = bytes.fromhex('1F 10 00 21 C3 00 00 00 00 00 00 00')
        self.assertEqual(runtime.derive_return(runtime_image(status=no_gpio_status)), BOOTSTRAP)
        image = runtime_image()
        with self.assertRaisesRegex(ValueError, 'unexpected earlier JUMP'):
            runtime.derive_return(image[:7] + packet(CMD_JUMP, bytes(4)) + image[7:])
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

    def test_runtime_update_claims_same_device_before_mutation(self):
        image = runtime_image()
        dev = FakeDevice(runtime.PRIMARY_REVISION, 2)
        core = SimpleNamespace(find=mock.Mock(return_value=[dev]))
        usb = SimpleNamespace(core=core)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'runtime.bit'
            path.write_bytes(image)
            argv = ['--runtime-image', '--image', str(path), '--execute',
                    '--confirm', updater.CONFIRM, '--expected-sha256',
                    updater.hashlib.sha256(image).hexdigest()]
            def checked_update(device, data, **kwargs):
                self.assertIs(device, dev)
                self.assertEqual(dev.calls, ['configure',
                    (0x40, 0x70, 0x554c, 0, b''), (0xa1, 5, 0, 0, 1)])
                return updater.hashlib.sha256(data).hexdigest()
            with mock.patch.dict(sys.modules, {'usb': usb, 'usb.core': core}), \
                    mock.patch.object(updater, 'update', side_effect=checked_update) as update:
                self.assertEqual(updater.main(argv), 0)
                update.assert_called_once()
                core.find.assert_called_once()
            with mock.patch.dict(sys.modules, {'usb': usb, 'usb.core': core}), \
                    mock.patch.object(dev, 'ctrl_transfer', side_effect=OSError(32, 'Pipe error')), \
                    mock.patch.object(updater, 'update') as update:
                self.assertEqual(updater.main(argv), 1)
                update.assert_not_called()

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

    def test_initial_discovery_diagnostics_do_not_send_detach(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        unknown = FakeDevice(0x1234, 1)
        for devices, message in (([], 'no matching'), ([app, primary], 'multiple matching'),
                                 ([primary], 'already active'), ([unknown], 'unsupported USB revision')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                runtime.detach_runtime(lambda: devices, mock.Mock())
        with self.assertRaisesRegex(ValueError, 'use enter-dfu'):
            runtime.claim(app)
        self.assertEqual(app.calls + primary.calls + unknown.calls, [])

    def test_fresh_discovery_avoids_stale_parent_and_sends_detach_once(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        # The old context would report the same runtime forever. Only the
        # fresh context can see the returned primary, as observed on Windows.
        stale = mock.Mock(return_value=[app])
        fresh_find = mock.Mock(side_effect=[[], [primary]])
        dispose = mock.Mock()
        fresh = mock.Mock(side_effect=lambda path, remaining, verbose:
                          runtime.claim_returned_primary(fresh_find, dispose, OSError,
                                                         path, verbose))
        with mock.patch.object(runtime.time, 'sleep'):
            runtime.enter_dfu(stale, dispose, OSError, fresh_claim=fresh)
        stale.assert_called_once_with()
        self.assertEqual(fresh.call_count, 2)
        self.assertEqual(app.calls.count((0x21, 0, 1000, 0, b'')), 1)
        self.assertEqual(dispose.call_args_list, [mock.call(app), mock.call(primary)])
        self.assertIn((0x40, 0x70, 0x554c, 0, b''), primary.calls)
        self.assertEqual(primary.calls[-1], (0xa1, 5, 0, 0, 1))

    def test_fresh_worker_only_retries_absence_runtime_or_usb_error(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        path = runtime.device_path(app)
        dispose = mock.Mock()
        self.assertFalse(runtime.claim_returned_primary(lambda: [], dispose, OSError, path))
        self.assertFalse(runtime.claim_returned_primary(lambda: [app], dispose, OSError, path))
        self.assertEqual(app.calls, [])
        with mock.patch.object(primary, 'set_configuration', side_effect=OSError('driver busy')):
            self.assertFalse(runtime.claim_returned_primary(lambda: [primary], dispose, OSError, path))
        self.assertTrue(runtime.claim_returned_primary(lambda: [primary], dispose, OSError, path))
        self.assertEqual(dispose.call_args_list, [mock.call(app), mock.call(primary), mock.call(primary)])

    def test_fresh_worker_rejects_wrong_identity_and_port_before_claim(self):
        path = (1, (1, 2))
        other_port = FakeDevice(runtime.PRIMARY_REVISION, 2, port=(1, 3))
        other_bus = FakeDevice(runtime.PRIMARY_REVISION, 2)
        other_bus.bus = 2
        wrong_protocol = FakeDevice(runtime.PRIMARY_REVISION, 1)
        wrong_revision = FakeDevice(3, 2)
        missing_port = FakeDevice(runtime.PRIMARY_REVISION, 2, port=None)
        for device, message in ((other_port, 'different physical USB port'),
                                (other_bus, 'different physical USB port'),
                                (wrong_protocol, 'unexpected ULX5M DFU interface'),
                                (wrong_revision, 'unexpected USB device revision'),
                                (missing_port, 'physical port path')):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                runtime.claim_returned_primary(lambda: [device], mock.Mock(), OSError, path)
            self.assertEqual(device.calls, [])
        with self.assertRaisesRegex(ValueError, 'multiple matching'):
            runtime.claim_returned_primary(lambda: [other_port, other_bus], mock.Mock(), OSError, path)
        self.assertEqual(other_port.calls + other_bus.calls, [])

    def test_fresh_worker_rejects_nonidle_and_bad_claim_response(self):
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        path = runtime.device_path(primary)
        with mock.patch.object(primary, 'ctrl_transfer', side_effect=[0, b'\x05']):
            with self.assertRaisesRegex(ValueError, 'not in dfuIDLE'):
                runtime.claim_returned_primary(lambda: [primary], mock.Mock(), OSError, path)
        with mock.patch.object(primary, 'ctrl_transfer', return_value=1):
            with self.assertRaisesRegex(ValueError, 'unexpected primary claim response'):
                runtime.claim_returned_primary(lambda: [primary], mock.Mock(), OSError, path)

    def test_runtime_must_be_idle_before_detach(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        fresh = mock.Mock()
        dispose = mock.Mock()
        with mock.patch.object(app, 'ctrl_transfer', return_value=b'\x01') as control:
            with self.assertRaisesRegex(ValueError, 'not in appIDLE'):
                runtime.enter_dfu(lambda: [app], dispose, OSError, fresh_claim=fresh)
        control.assert_called_once_with(0xa1, 5, 0, 0, 1, timeout=1000)
        dispose.assert_called_once_with(app)
        fresh.assert_not_called()

    def test_windows_fresh_process_command_and_retry_protocol(self):
        path = (1, (1, 2))
        results = [SimpleNamespace(returncode=runtime.USB_RETRY_EXIT, stdout='waiting\n', stderr=''),
                   SimpleNamespace(returncode=0, stdout='claimed\n', stderr='')]
        with mock.patch.object(runtime.subprocess, 'run', side_effect=results) as run, \
                mock.patch('builtins.print') as output:
            self.assertFalse(runtime.fresh_windows_claim(path, 29, True))
            self.assertTrue(runtime.fresh_windows_claim(path, 28, True))
        launcher = runtime.Path(runtime.__file__).resolve().parents[2] / 'scripts/factory-install-ulx5m-bootloader.py'
        cmd = [runtime.sys.executable, str(launcher), '_windows-usb', 'ulx5m_runtime.py',
               '_claim-returned-primary', '[1, [1, 2]]', '--verbose']
        self.assertEqual(run.call_args_list, [mock.call(cmd, capture_output=True, text=True, timeout=29),
                                             mock.call(cmd, capture_output=True, text=True, timeout=28)])
        self.assertEqual(output.call_count, 2)

    def test_windows_fresh_process_fatal_errors_and_timeout(self):
        path = (1, (1, 2))
        for code in (1, 2, -1):
            result = SimpleNamespace(returncode=code, stdout='', stderr='worker failure')
            with mock.patch.object(runtime.subprocess, 'run', return_value=result):
                with self.assertRaisesRegex(ValueError, 'worker failure'):
                    runtime.fresh_windows_claim(path, 1)
        with mock.patch.object(runtime.subprocess, 'run',
                               side_effect=runtime.subprocess.TimeoutExpired('worker', 1)):
            with self.assertRaisesRegex(ValueError, 'discovery timed out'):
                runtime.fresh_windows_claim(path, 1)

    def test_fresh_discovery_timeout_is_shared_and_never_resends_detach(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        fresh = mock.Mock(return_value=False)
        # Deterministic clock: first attempt has 0.8s left, second 0.4s;
        # no worker is started once the original deadline expires.
        with mock.patch.object(runtime.time, 'monotonic', side_effect=[0, 0.2, 0.3, 0.6, 0.8, 1]), \
                mock.patch.object(runtime.time, 'sleep'):
            with self.assertRaisesRegex(ValueError, 'did not enter DFU'):
                runtime.enter_dfu(lambda: [app], mock.Mock(), OSError, timeout=1, fresh_claim=fresh)
        self.assertEqual(fresh.call_count, 2)
        self.assertAlmostEqual(fresh.call_args_list[0].args[1], 0.8)
        self.assertAlmostEqual(fresh.call_args_list[1].args[1], 0.4)
        self.assertEqual(app.calls.count((0x21, 0, 1000, 0, b'')), 1)

    def test_port_path_encoding_is_strict(self):
        self.assertEqual(runtime.parse_port_path('[2, [2, 1]]'), (2, (2, 1)))
        for value in ('null', '[true, [1]]', '[1, []]', '[1, [0]]', '[1, [true]]',
                      '[1, "1"]', '[1, [1], 2]', 'invalid'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                runtime.parse_port_path(value)

    def test_worker_cli_and_platform_dispatch(self):
        app = FakeDevice(runtime.RUNTIME_REVISION, 1)
        primary = FakeDevice(runtime.PRIMARY_REVISION, 2)
        core = SimpleNamespace(find=mock.Mock(return_value=[app]), USBError=OSError)
        util = SimpleNamespace(dispose_resources=mock.Mock())
        usb = SimpleNamespace(core=core, util=util)
        with mock.patch.dict(runtime.sys.modules, {'usb': usb, 'usb.core': core, 'usb.util': util}):
            self.assertEqual(runtime.main(['_claim-returned-primary', '[1, [1, 2]]']),
                             runtime.USB_RETRY_EXIT)
            core.find.return_value = [primary]
            self.assertEqual(runtime.main(['_claim-returned-primary', '[1, [1, 2]]']), 0)
            with mock.patch.object(runtime, 'enter_dfu') as enter:
                with mock.patch.object(runtime.sys, 'platform', 'win32'):
                    self.assertEqual(runtime.main(['enter-dfu', '--verbose']), 0)
                self.assertIs(enter.call_args.kwargs['fresh_claim'], runtime.fresh_windows_claim)
                self.assertTrue(enter.call_args.kwargs['verbose'])
                with mock.patch.object(runtime.sys, 'platform', 'linux'):
                    self.assertEqual(runtime.main(['enter-dfu']), 0)
                self.assertIsNone(enter.call_args.kwargs['fresh_claim'])
                self.assertFalse(enter.call_args.kwargs['verbose'])

    def test_worker_subprocess_exit_codes_with_fake_usb_backend(self):
        # Exercise the real worker CLI in separate interpreters, without PyUSB
        # or hardware. The fake backend refuses every non-claim transfer.
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / 'usb'
            package.mkdir()
            (package / '__init__.py').write_text('', encoding='ascii')
            (package / 'util.py').write_text('def dispose_resources(device): pass\n', encoding='ascii')
            (package / 'core.py').write_text('''import os
from types import SimpleNamespace
USBError = OSError

class Device:
    bus = 1
    port_numbers = (1, 2)
    bcdDevice = 2

    def __getitem__(self, key):
        assert key == 0
        return {(0, 0): SimpleNamespace(bInterfaceClass=0xfe, bInterfaceSubClass=1,
                                       bInterfaceProtocol=2)}

    def set_configuration(self):
        pass

    def ctrl_transfer(self, request_type, request, value, index, data, **kwargs):
        if (request_type, request, value, index, data) == (0x40, 0x70, 0x554c, 0, b''):
            return 0
        if (request_type, request, value, index, data) == (0xa1, 5, 0, 0, 1):
            return b'\\x02'
        raise AssertionError('Unexpected USB request')

def find(**kwargs):
    assert kwargs == dict(find_all=True, idVendor=0x1d50, idProduct=0x614b)
    if os.environ['FAKE_USB_PRESENT'] == '0':
        return []
    return [Device()]
''', encoding='ascii')
            env = dict(os.environ, PYTHONPATH=tmp, FAKE_USB_PRESENT='0')
            # Disable site-packages so this test cannot load a real USB backend.
            command = [sys.executable, '-S', str(Path(runtime.__file__).resolve()),
                       '_claim-returned-primary', '[1, [1, 2]]', '--verbose']
            absent = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(absent.returncode, runtime.USB_RETRY_EXIT, absent.stderr)
            self.assertIn('No matching device', absent.stdout)
            env['FAKE_USB_PRESENT'] = '1'
            present = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(present.returncode, 0, present.stderr)
            self.assertIn('Primary claimed in dfuIDLE', present.stdout)
            command[-2] = '[1, [1, 3]]'
            wrong = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(wrong.returncode, 1, wrong.stderr)
            self.assertIn('different physical USB port', wrong.stderr)


if __name__ == '__main__':
    unittest.main()
