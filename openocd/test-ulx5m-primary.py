"""Run real OpenOCD against a local synthetic six-bit TAP, never an adapter."""
import hashlib
from pathlib import Path
import runpy
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from types import ModuleType
from unittest.mock import MagicMock, patch

CONFIG = Path(__file__).with_name('ulx5m-primary.cfg').resolve()
# TMS=0,1 transitions in standard TAP order.
NEXT = [(1,0),(1,2),(3,9),(4,5),(4,5),(6,8),(6,7),(4,8),(1,2),
        (10,0),(11,12),(11,12),(13,15),(13,14),(11,15),(1,2)]


class Cable:
    def __init__(self, ident, ir):
        self.ident, self.ir = ident, ir
        self.loads = 0

    def serve(self, server):
        state = clock = data = 0
        with server.accept()[0] as conn:
            while block := conn.recv(4096):
                reply = bytearray()
                for c in block:
                    if c == ord('R'):
                        reply.append(48 + (data & 1))
                    elif 48 <= c <= 55:
                        if c & 4 and not clock:
                            if state == 3:
                                data = self.ident
                            elif state == 4:
                                data = (data >> 1) | ((c & 1) << 31)
                            elif state == 10:
                                data = self.ir
                            elif state == 11:
                                data = (data >> 1) | ((c & 1) << 5)
                            elif state == 15:
                                if data == 6:
                                    self.loads += 1
                            state = NEXT[state][(c >> 1) & 1]
                        clock = c & 4
                if reply:
                    conn.sendall(reply)


class Guard(unittest.TestCase):
    def run_case(self, ident=0x20000001, ir=1, load=True, missing=False, noise=False):
        cable = Cable(ident, ir)
        with tempfile.TemporaryDirectory() as tmp, socket.socket(socket.AF_UNIX) as server:
            path = Path(tmp) / 'tap'
            server.bind(str(path))
            server.listen()
            server.settimeout(5)
            image = Path(tmp) / 'bin/fpga_ulx5m_gs_bootloader.bit'
            image.parent.mkdir()
            if not missing:
                image.write_bytes(bytes(range(16)))
            thread = threading.Thread(target=cable.serve, args=(server,), daemon=True)
            thread.start()
            cmd = ['openocd', '-c', 'gdb_port disabled; telnet_port disabled; tcl_port disabled',
                   '-c', 'adapter driver remote_bitbang', '-c', 'remote_bitbang port 0',
                   '-c', f'remote_bitbang host {path}', '-c', f'set volatile_primary {int(load)}',
                   '-f', str(CONFIG)]
            if noise:
                cmd[-2:-2] = ['-c', 'proc extra {} {echo "simulated adapter fault"}',
                              '-c', 'rename init real_init; proc init {} {real_init; extra}']
            result = subprocess.run(cmd, cwd=tmp, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=10)
            thread.join(1)
            return result.returncode, cable.loads, result.stdout

    def test_transfer(self):
        rc, loads, log = self.run_case()
        self.assertEqual((rc, loads), (0, 1), log)
        self.assertIn('SRAM transfer only', log)

    def test_invalid(self):
        for args in [dict(ident=0xffffffff), dict(ident=0), dict(ident=0x10000001),
                     dict(ir=0x3f), dict(missing=True), dict(noise=True)]:
            with self.subTest(args=args):
                rc, loads, log = self.run_case(**args)
                self.assertNotEqual(rc, 0, log)
                if args.get('noise'):
                    self.assertIn('Unrecognized initialization output: simulated adapter fault', log)
                if args.get('ir'):
                    self.assertIn('IR capture error', log)
                if args.get('ident') == 0x10000001:
                    self.assertIn('UNEXPECTED', log)
                self.assertEqual(loads, 0, log)

    def test_id_only(self):
        rc, loads, log = self.run_case(load=False)
        self.assertEqual((rc, loads), (0, 0), log)
        self.assertIn('PASS: exact GateMate TAP 0x20000001', log)


class Host(unittest.TestCase):
    """Exercise real host helpers with mocked USB, never PyUSB or an adapter."""

    def setUp(self):
        self.run_primary = runpy.run_path(str(CONFIG.with_suffix('.py')))['run']
        self.device = MagicMock(bus=1, port_numbers=(1,), bcdDevice=2)
        intf = self.device[0][(0, 0)]
        intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol = 254, 1, 2
        usb = ModuleType('usb')
        usb.core = ModuleType('usb.core')
        usb.util = ModuleType('usb.util')
        self.find = usb.core.find = MagicMock(side_effect=[[], [self.device]])
        self.dispose = usb.util.dispose_resources = MagicMock()
        self.enter(patch.dict(sys.modules, {
            'usb': usb, 'usb.core': usb.core, 'usb.util': usb.util}))
        self.command = self.enter(patch('subprocess.run'))
        self.sleep = self.enter(patch('time.sleep'))
        self.idle = b'FWTF' + bytes(20)
        self.device.ctrl_transfer.side_effect = [0, b'\x02', self.idle,
                                                 b'\x02', self.idle]

    def enter(self, context):
        self.addCleanup(context.__exit__, None, None, None)
        return context.__enter__()

    def test_pinned_image_and_same_session(self):
        def check_staged(cmd, cwd, **kwargs):
            image = Path(cwd) / 'bin/fpga_ulx5m_gs_bootloader.bit'
            self.assertEqual(hashlib.sha256(image.read_bytes()).hexdigest(),
                             'a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5')
            self.assertEqual(image.stat().st_size, 421539)
            self.assertTrue(kwargs['check'])
            self.device.ctrl_transfer.assert_not_called()
        self.command.side_effect = check_staged
        self.run_primary(True, '1-1')
        self.command.assert_called_once()
        self.assertEqual(self.find.call_count, 2)
        self.assertEqual([c.args[0] for c in self.sleep.call_args_list], [4, 16])
        self.assertEqual([c.args[:5] for c in self.device.ctrl_transfer.call_args_list],
                         [(0x40, 0x70, 0x554c, 0, b''),
                          (0xa1, 5, 0, 0, 1), (0xc0, 0x5d, 0, 0, 24),
                          (0xa1, 5, 0, 0, 1), (0xc0, 0x5d, 0, 0, 24)])
        self.dispose.assert_called_once_with(self.device)

    def test_id_only(self):
        self.run_primary(False, None)
        self.command.assert_called_once()
        self.find.assert_not_called()
        self.device.ctrl_transfer.assert_not_called()

    def test_invalid_port_before_load(self):
        with self.assertRaisesRegex(ValueError, 'physical USB path'):
            self.run_primary(True, 'invalid')
        self.command.assert_not_called()
        self.find.assert_not_called()

    def test_preexisting_device_before_load(self):
        self.find.side_effect = [[self.device]]
        with self.assertRaisesRegex(ValueError, 'pre-existing'):
            self.run_primary(True, '1-1')
        self.command.assert_not_called()
        self.device.ctrl_transfer.assert_not_called()

    def test_wrong_image_before_load(self):
        with patch.object(Path, 'read_bytes', return_value=b'wrong'):
            with self.assertRaisesRegex(ValueError, 'Unqualified primary'):
                self.run_primary(True, '1-1')
        self.command.assert_not_called()
        self.device.ctrl_transfer.assert_not_called()

    def test_openocd_failure(self):
        self.command.side_effect = subprocess.CalledProcessError(1, 'openocd')
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_primary(True, '1-1')
        self.assertEqual(self.find.call_count, 1)
        self.device.ctrl_transfer.assert_not_called()

    def test_wrong_usb_port(self):
        self.device.port_numbers = (2,)
        with self.assertRaisesRegex(ValueError, 'physical USB port'):
            self.run_primary(True, '1-1')
        self.device.ctrl_transfer.assert_not_called()
        self.dispose.assert_called_once_with(self.device)

    def test_wrong_revision(self):
        self.device.bcdDevice = 0x0100
        with self.assertRaisesRegex(ValueError, 'REV_0100'):
            self.run_primary(True, '1-1')
        self.device.ctrl_transfer.assert_not_called()

    def test_wrong_interface(self):
        self.device[0][(0, 0)].bInterfaceProtocol = 1
        with self.assertRaisesRegex(ValueError, 'DFU interface'):
            self.run_primary(True, '1-1')
        self.device.ctrl_transfer.assert_not_called()

    def test_wrong_profile(self):
        self.device.ctrl_transfer.side_effect = [0, b'\x02', b'FWPM' + bytes(20)]
        with self.assertRaisesRegex(ValueError, 'FWTF'):
            self.run_primary(True, '1-1')
        self.assertEqual(self.device.ctrl_transfer.call_count, 3)
        self.dispose.assert_called_once_with(self.device)

    def test_armed_writer(self):
        self.device.ctrl_transfer.side_effect = [0, b'\x02', b'FWTF\x01' + bytes(19)]
        with self.assertRaisesRegex(ValueError, 'disarmed'):
            self.run_primary(True, '1-1')
        self.assertEqual(self.device.ctrl_transfer.call_count, 3)

    def test_retention_failure(self):
        self.device.ctrl_transfer.side_effect = [0, b'\x02', self.idle, b'\x00']
        with self.assertRaisesRegex(ValueError, 'retained'):
            self.run_primary(True, '1-1')
        self.assertEqual(self.find.call_count, 2)
        self.assertEqual(self.device.ctrl_transfer.call_count, 4)
        self.dispose.assert_called_once_with(self.device)

    def test_retained_writer_not_idle(self):
        self.device.ctrl_transfer.side_effect = [0, b'\x02', self.idle,
                                                 b'\x02', b'FWTF\x01' + bytes(19)]
        with self.assertRaisesRegex(ValueError, 'retained'):
            self.run_primary(True, '1-1')
        self.assertEqual(self.device.ctrl_transfer.call_count, 5)
        self.dispose.assert_called_once_with(self.device)

    def test_multiple_return_devices(self):
        self.find.side_effect = [[], [self.device, MagicMock()]]
        with self.assertRaises(ValueError):
            self.run_primary(True, '1-1')
        self.assertEqual(self.find.call_count, 2)
        self.device.ctrl_transfer.assert_not_called()

    def test_no_return_device(self):
        self.find.side_effect = [[], []]
        with self.assertRaises(ValueError):
            self.run_primary(True, '1-1')
        self.assertEqual(self.find.call_count, 2)
        self.device.ctrl_transfer.assert_not_called()

    def test_usb_error_no_retry(self):
        self.device.ctrl_transfer.side_effect = OSError(71, 'Protocol error')
        with self.assertRaises(OSError):
            self.run_primary(True, '1-1')
        self.assertEqual(self.find.call_count, 2)
        self.device.ctrl_transfer.assert_called_once()
        self.dispose.assert_called_once_with(self.device)


if __name__ == '__main__':
    unittest.main()
