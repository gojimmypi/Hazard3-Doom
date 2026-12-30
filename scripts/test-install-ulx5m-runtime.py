#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline orchestration regression tests; never access USB, JTAG or flash."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import errno
import struct
from types import SimpleNamespace
import contextlib
import io
import sys
import tempfile
import unittest
from unittest.mock import Mock, call, patch

import openfpgaloader_defaults as programmer_defaults

spec = importlib.util.spec_from_file_location(
    'workflow', Path(__file__).with_name('factory-install-ulx5m-bootloader.py'))
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


sys.path.insert(0, str(workflow.BOOT / 'tests'))
import ulx5m_flash_install as flash


class BootstrapTests(unittest.TestCase):
    def test_blank_bootstrap_bounds_and_authorization(self):
        blank = b'\xff' * flash.FLASH_SIZE
        image = flash.packaged_image('primary')
        expected = flash.expected_flash(blank, image, factory=True)
        for scenario in ('success', 'declined', 'nonblank', 'second_read_differs', 'changed_evidence', 'bad_readback'):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as temp:
                first = expected if scenario == 'nonblank' else blank
                second = expected if scenario == 'second_read_differs' else blank
                after = blank if scenario == 'bad_readback' else expected
                reads = iter((first, second, after))
                events = []

                def dump(path, reference=None, *, require_geometry):
                    self.assertTrue(require_geometry)
                    events.append(path.name)
                    if path.name == 'flash-after-jtag.bin':
                        self.assertEqual(reference, expected)
                    else:
                        self.assertIsNone(reference)
                    data = next(reads)
                    path.write_bytes(data)
                    return data

                def authorize(message, token):
                    events.append(token)
                    if token == workflow.BOOTSTRAP_CONFIRM:
                        if scenario == 'declined':
                            raise ValueError('cancelled')
                        if scenario == 'changed_evidence':
                            session, = Path(temp).glob('factory-bootstrap-*')
                            (session / 'flash-before.bin').write_bytes(b'changed')

                def program(path):
                    events.append('program')
                    self.assertEqual(path.read_bytes(), expected[:flash.PRIMARY_SIZE])
                    self.assertEqual((path.parent / 'flash-before.bin').read_bytes(), blank)

                with patch.object(workflow, 'BUILD', Path(temp)), \
                        patch.object(workflow, 'WRITE_POSSIBLE', False), \
                        patch.object(workflow, 'prompt', side_effect=authorize), \
                        patch.object(flash, 'detect'), patch.object(flash, 'dump', side_effect=dump), \
                        patch.object(flash, 'program', side_effect=program) as writer:
                    if scenario == 'success':
                        workflow.bootstrap_blank()
                    else:
                        with self.assertRaises(ValueError):
                            workflow.bootstrap_blank()
                    self.assertEqual(writer.call_count, int(scenario in ('success', 'bad_readback')))
                    self.assertEqual(workflow.WRITE_POSSIBLE, bool(writer.call_count))
                if writer.call_count:
                    self.assertEqual(events, ['READY', 'flash-before.bin', 'flash-before-confirmed.bin',
                                              workflow.BOOTSTRAP_CONFIRM, 'program', 'flash-after-jtag.bin'])

    def test_finish_rejects_incomplete_or_wrong_jtag_receipt(self):
        blank = b'\xff' * flash.FLASH_SIZE
        expected = flash.expected_flash(blank, flash.packaged_image('primary'), factory=True)
        with tempfile.TemporaryDirectory() as temp, patch.object(workflow, 'BUILD', Path(temp)), \
                patch.object(workflow, 'install_secondary') as secondary:
            session = Path(temp) / 'factory-bootstrap-unit'
            session.mkdir()
            (session / 'flash-before.bin').write_bytes(blank)
            (session / 'flash-before-confirmed.bin').write_bytes(blank)
            with self.assertRaises(FileNotFoundError):
                workflow.finish_bootstrap(session)
            (session / 'flash-after-jtag.bin').write_bytes(blank)
            with self.assertRaisesRegex(ValueError, 'no matching full JTAG'):
                workflow.finish_bootstrap(session)
            secondary.assert_not_called()
            (session / 'flash-after-jtag.bin').write_bytes(expected)
            workflow.finish_bootstrap(session, verify_only=True)
            secondary.assert_called_once_with(expected_before=expected, verify_only=True)

    def test_continuation_requires_original_bootstrap_evidence(self):
        blank = bytes([255]) * flash.FLASH_SIZE
        expected = flash.expected_flash(blank, flash.packaged_image('primary'), factory=True)
        with tempfile.TemporaryDirectory() as temp, patch.object(workflow, 'BUILD', Path(temp)), \
                patch.object(workflow, 'continue_secondary') as resume, \
                patch.object(workflow, 'install_secondary') as default:
            session = Path(temp) / 'factory-bootstrap-unit'
            session.mkdir()
            (session / 'flash-before.bin').write_bytes(blank)
            (session / 'flash-before-confirmed.bin').write_bytes(expected)
            (session / 'flash-after-jtag.bin').write_bytes(expected)
            with self.assertRaisesRegex(ValueError, 'two matching blank backups'):
                workflow.finish_bootstrap(session, already_running=True)
            resume.assert_not_called()
            (session / 'flash-before-confirmed.bin').write_bytes(blank)
            (session / 'flash-after-jtag.bin').write_bytes(blank)
            with self.assertRaisesRegex(ValueError, 'no matching full JTAG'):
                workflow.finish_bootstrap(session, already_running=True)
            resume.assert_not_called()
            (session / 'flash-after-jtag.bin').write_bytes(expected)
            with patch.object(workflow, 'is_wsl', return_value=False):
                self.assertEqual(workflow.main(['finish-bootstrap', '--bootstrap-session', str(session),
                                                '--already-running', '--verify-only']), 0)
            resume.assert_called_once_with(expected, verify_only=True)
            default.assert_not_called()

    def test_continuation_wsl_session_delegation_and_exit_status(self):
        with patch.object(workflow, 'is_wsl', return_value=True), \
                patch.object(workflow.shutil, 'which', return_value='py.exe'), \
                patch.object(workflow, 'winpath', side_effect=['C:/repo/installer.py', 'C:/repo/session path']), \
                patch.object(workflow.subprocess, 'run', return_value=SimpleNamespace(returncode=7)) as run, \
                patch.object(workflow, 'finish_bootstrap') as finish:
            self.assertEqual(workflow.main(['finish-bootstrap', '--bootstrap-session', 'session path',
                                            '--already-running', '--verify-only']), 7)
            self.assertEqual(run.call_args.args[0], ['py.exe', '-3', 'C:/repo/installer.py', 'finish-bootstrap',
                                                   '--bootstrap-session', 'C:/repo/session path',
                                                   '--already-running', '--verify-only'])
            finish.assert_not_called()

    def test_bootstrap_modes_do_not_accept_source_images_or_incomplete_session(self):
        for args in (['bootstrap-blank', '--from-build'],
                     ['bootstrap-blank', '--verify-only'],
                     ['install-secondary', '--already-running'],
                     ['finish-bootstrap'],
                     ['finish-bootstrap', '--bootstrap-session', 'x', '--from-build']):
            with self.subTest(args=args), patch.object(workflow, 'bootstrap_blank') as start, \
                    patch.object(workflow, 'finish_bootstrap') as finish, \
                    self.assertRaises(SystemExit):
                workflow.main(args)
            start.assert_not_called()
            finish.assert_not_called()

    def test_native_verification_gates_runtime_authorization(self):
        before = b'\xff' * flash.FLASH_SIZE
        for actual, verify_only in ((b'', False), (before, True)):
            with tempfile.TemporaryDirectory() as temp, patch.object(workflow, 'BUILD', Path(temp)), \
                    patch.object(workflow, 'SECONDARY', workflow.PACKAGE_SECONDARY), \
                    patch.object(workflow, 'qualify_secondary',
                                 return_value=workflow.image_digest(workflow.PACKAGE_SECONDARY)), \
                    patch.object(workflow, 'usb_command') as usb, patch.object(workflow, 'claim'), \
                    patch.object(workflow, 'prompt') as prompt, \
                    patch.object(workflow, 'native_snapshot', return_value=(Path(temp), actual)):
                if actual == before:
                    workflow.install_secondary(expected_before=before, verify_only=verify_only)
                else:
                    with self.assertRaisesRegex(ValueError, 'Native USB full-chip read differs'):
                        workflow.install_secondary(expected_before=before)
                usb.assert_called_once_with()
                self.assertEqual([args.args[1] for args in prompt.call_args_list], ['READY'])

    def test_bootstrap_geometry_guard_requires_exact_part_and_capacity(self):
        for geometry, allowed in (
            ('Detected: Renesas AT25QL321 64 sectors size: 32Mb', True),
            ('Detected: Renesas AT25QL321 128 sectors size: 64Mb', False),
            ('Detected: Renesas other-chip 64 sectors size: 32Mb', False),
            ('Detected: Renesas AT25QL321 64 sectors size: 32Mb\n'
             'Detected: Renesas AT25QL321 128 sectors size: 64Mb', False),
            ('', False),
        ):
            with self.subTest(geometry=geometry), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / 'backup.bin'

                def jtag(*args, **kwargs):
                    Path(args[-1]).write_bytes(b'\xff' * flash.FLASH_READ_CHUNK)
                    return 'Read Flash JEDEC ID: 0x1f4216\n' + geometry + '\n'

                with patch.object(flash, 'jtag', side_effect=jtag), patch.object(flash, 'toolpath', str):
                    if allowed:
                        self.assertEqual(len(flash.dump(path, require_geometry=True)), flash.FLASH_SIZE)
                    else:
                        with self.assertRaisesRegex(ValueError, 'Expected AT25QL321'):
                            flash.dump(path, require_geometry=True)
                        self.assertFalse(path.exists())


class ContinuationDevice:
    """Offline simulation of the primary protocol and entire flash array."""

    bcdDevice = 2
    bus = 1
    address = 71

    def __init__(self, before, scenario):
        self.data = bytearray(before)
        self.scenario = scenario
        self.state = 2
        self.phase = self.size = self.crc = self.received = 0
        self.claims = self.configurations = self.arms = self.finishes = self.blocks = 0
        self.authorized = False
        self.reads = 0

    def __getitem__(self, key):
        return {(0, 0): SimpleNamespace(bInterfaceClass=0xfe, bInterfaceSubClass=1,
                                        bInterfaceProtocol=2)}

    def set_configuration(self):
        self.configurations += 1

    def ctrl_transfer(self, kind, req, value, index, data, timeout):
        if (kind, req) == (0x40, 0x70):
            self.claims += 1
            if self.scenario == 'claim-failed':
                raise OSError(errno.EPIPE, 'claim failed')
            return 0
        if (kind, req) == (0xa1, 5):
            if self.authorized and self.scenario == 'disconnect-before-arm':
                raise OSError(errno.ENODEV, 'disconnected after backup')
            return bytes([self.state])
        if (kind, req) == (0xc0, 0x5d):
            phase = 2 if self.scenario == 'completed-writer' else self.phase
            return b'FWTF' + struct.pack('<5I', phase, self.size, self.crc, self.received, 0)
        if (kind, req) == (0xc0, 0x5a):
            return b'A251' + bytes.fromhex('00000000' if self.scenario == 'wrong-jedec' else '1f421600')
        if (kind, req) == (0xc0, 0x5b):
            self.reads += 1
            if self.scenario == 'disconnect-read':
                raise OSError(errno.ENODEV, 'disconnected during backup')
            if self.finishes and self.scenario == 'disconnect-postwrite' and index == 0:
                raise OSError(errno.ENODEV, 'disconnected during postverify')
            address = (index << 16) | value
            return self.data[address:address + data]
        if not self.authorized:
            raise AssertionError('mutating request before authorization')
        if (kind, req) == (0x40, 0x5c):
            self.arms += 1
            self.phase = 1
            self.size, self.crc, _ = struct.unpack_from('<III', data, 4)
            self.data[0x201000:0x201000 + ((self.size + 4095) // 4096) * 4096] = (
                bytes([255]) * (((self.size + 4095) // 4096) * 4096))
            return len(data)
        if (kind, req) == (0x21, 1):
            self.blocks += 1
            if self.scenario == 'disconnect-write':
                raise OSError(errno.ENODEV, 'disconnected during write')
            start = 0x201000 + value * 64
            self.data[start:start + len(data)] = data
            self.received += len(data)
            self.state = 5
            return len(data)
        if (kind, req) == (0xa1, 3):
            return bytes([0, 0, 0, 0, 5, 0])
        if (kind, req) == (0x40, 0x5e):
            self.finishes += 1
            self.phase = 2
            if self.scenario == 'postwrite-mismatch':
                self.data[0x80000] ^= 1
            return 0
        raise AssertionError('unexpected USB request %r' % ((kind, req),))


class ContinuationTests(unittest.TestCase):
    def test_same_handle_guarded_full_chip_continuation(self):
        blank = bytes([255]) * flash.FLASH_SIZE
        expected = flash.expected_flash(blank, flash.packaged_image('primary'), factory=True)
        image = flash.packaged_image('secondary')
        digest = hashlib.sha256(image).hexdigest()
        scenarios = ('success', 'verify-only', 'declined', 'changed-backup', 'changed-image', 'wrong-flash',
                     'claim-failed', 'completed-writer', 'wrong-jedec', 'disconnect-read', 'disconnect-before-arm',
                     'disconnect-write', 'disconnect-postwrite', 'postwrite-mismatch')
        for scenario in scenarios:
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as temp:
                before = blank if scenario == 'wrong-flash' else expected
                dev = ContinuationDevice(before, scenario)
                backend = object()
                libusb = SimpleNamespace(get_backend=Mock(return_value=backend))
                usb_backend = SimpleNamespace(libusb1=libusb)
                core = SimpleNamespace(find=Mock(return_value=[dev]))
                util = SimpleNamespace(dispose_resources=Mock())
                usb = SimpleNamespace(core=core, util=util, backend=usb_backend)
                modules = {'usb': usb, 'usb.core': core, 'usb.util': util,
                           'usb.backend': usb_backend, 'usb.backend.libusb1': libusb}
                tokens = []
                candidate = Path(temp) / 'runtime.bit'
                candidate.write_bytes(image)
                def authorize(message, token):
                    tokens.append(token)
                    self.assertNotIn('Power off', message)
                    self.assertEqual(dev.arms, 0)
                    if token == workflow.SECONDARY_CONFIRM:
                        if scenario == 'declined':
                            raise ValueError('cancelled')
                        if scenario == 'changed-backup':
                            session, = Path(temp).glob('factory-secondary-*')
                            (session / 'flash-before-secondary.bin').write_bytes(b'changed')
                        if scenario == 'changed-image':
                            candidate.write_bytes(b'changed')
                        dev.authorized = True
                with patch.dict(sys.modules, modules), patch.object(workflow, 'BUILD', Path(temp)), \
                        patch.object(workflow, 'SECONDARY', candidate), \
                        patch.object(workflow, 'qualify_secondary', return_value=digest), \
                        patch.object(workflow, 'prompt', side_effect=authorize), \
                        patch.object(workflow, 'WRITE_POSSIBLE', False), \
                        patch.object(workflow, 'usb_command') as usb_worker, \
                        patch.object(workflow, 'native_snapshot') as separate_read:
                    if scenario in ('success', 'verify-only'):
                        workflow.continue_secondary(expected, verify_only=scenario == 'verify-only')
                    else:
                        with self.assertRaises((OSError, ValueError)):
                            workflow.continue_secondary(expected)
                    writes = scenario in ('success', 'disconnect-write', 'disconnect-postwrite', 'postwrite-mismatch')
                    self.assertEqual(workflow.WRITE_POSSIBLE, writes)
                    self.assertEqual(dev.arms, int(writes))
                    self.assertEqual(dev.blocks, 1 if scenario == 'disconnect-write' else
                                     (len(image) + 63) // 64 if writes else 0)
                    self.assertEqual(dev.finishes, int(scenario in ('success', 'disconnect-postwrite', 'postwrite-mismatch')))
                    self.assertEqual(dev.claims, 1)
                    self.assertEqual(dev.configurations, 1)
                    core.find.assert_called_once_with(find_all=True, idVendor=0x1d50, idProduct=0x614b,
                                                      backend=backend)
                    util.dispose_resources.assert_called_once_with(dev)
                    usb_worker.assert_not_called()
                    separate_read.assert_not_called()
                session, = Path(temp).glob('factory-secondary-*')
                if scenario in ('claim-failed', 'completed-writer', 'wrong-jedec', 'disconnect-read'):
                    self.assertEqual(tokens, ['READY'])
                    self.assertFalse((session / 'flash-before-secondary.bin').exists())
                    self.assertEqual(dev.reads, int(scenario == 'disconnect-read'))
                elif scenario in ('wrong-flash', 'verify-only'):
                    self.assertEqual(tokens, ['READY'])
                    self.assertEqual((session / 'flash-before-secondary.bin').read_bytes(), before)
                else:
                    self.assertEqual(tokens, ['READY', workflow.SECONDARY_CONFIRM])
                post = session / 'flash-after-secondary.bin'
                if scenario == 'success':
                    workflow.verify_secondary_flash(expected, post.read_bytes(), image)
                elif scenario == 'postwrite-mismatch':
                    self.assertTrue(post.exists())
                else:
                    self.assertFalse(post.exists())


class ProgrammerIdentityTests(unittest.TestCase):
    def test_qualified_windows_and_reference_are_separate(self):
        with tempfile.TemporaryDirectory() as td:
            candidate = Path(td) / 'loader.exe'
            candidate.write_bytes(b'fixture')
            expected_hash = hashlib.sha256(b'fixture').hexdigest()
            for reference, version, hash_name in (
                    (False, programmer_defaults.WINDOWS_VERSION, 'WINDOWS_SHA256'),
                    (True, programmer_defaults.UPSTREAM_VERSION, 'REFERENCE_WINDOWS_SHA256')):
                with self.subTest(reference=reference), \
                     patch.object(programmer_defaults, hash_name, expected_hash), \
                     patch.object(programmer_defaults.subprocess, 'check_output',
                                  return_value='openFPGALoader ' + version) as query:
                    self.assertEqual(programmer_defaults.verify_programmer(
                        candidate, windows=True, reference=reference),
                        'openFPGALoader ' + version)
                    query.return_value = 'openFPGALoader ' + version + '-unqualified'
                    with self.assertRaisesRegex(ValueError, 'Unsupported'):
                        programmer_defaults.verify_programmer(candidate, windows=True,
                                                              reference=reference)
                    query.reset_mock()
                    with patch.object(programmer_defaults, hash_name, '0' * 64):
                        with self.assertRaisesRegex(ValueError, 'SHA256'):
                            programmer_defaults.verify_programmer(candidate, windows=True,
                                                                  reference=reference)
                    query.assert_not_called()

    def test_native_linux_version(self):
        with tempfile.TemporaryDirectory() as td:
            candidate = Path(td) / 'openFPGALoader'
            candidate.write_bytes(b'fixture')
            with patch.object(programmer_defaults.subprocess, 'check_output',
                              return_value='openFPGALoader ' + programmer_defaults.LINUX_VERSION):
                programmer_defaults.verify_programmer(candidate, windows=False)


class WorkflowTests(unittest.TestCase):
    def test_factory_invalid_package_stops_before_hardware(self):
        with patch.object(workflow, 'qualify_primary',
                          side_effect=ValueError('packaged image mismatch')), \
                patch.object(workflow, 'usb_command') as usb, \
                patch.object(workflow, 'prompt') as prompt, \
                patch.object(workflow, 'qualify_secondary') as secondary:
            self.assertEqual(workflow.main(['install']), 1)
        usb.assert_not_called()
        prompt.assert_not_called()
        secondary.assert_not_called()

    def test_default_is_offline(self):
        with patch.object(workflow, 'preflight') as offline, \
                patch.object(workflow, 'install') as install:
            self.assertEqual(workflow.main([]), 0)
        offline.assert_called_once_with()
        install.assert_not_called()

    def test_build_uses_explicit_profile_and_qualifies_both(self):
        with patch.object(workflow, 'run') as run, \
                patch.object(workflow, 'make') as make, \
                patch.object(workflow, 'preflight') as preflight:
            workflow.build(160)
        run.assert_called_once_with('bash', workflow.ROOT / 'scripts/check-ulx5m-oss-cad-suite.sh')
        self.assertEqual(make.call_args_list, [call('build', 160, primary=True),
                                              call('runtime-secondary-build', 160)])
        preflight.assert_called_once_with()

    def test_seed_receipt_is_not_assumed(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'test.bit'
            stamp = image.parent / 'build.ok'
            stamp.write_text(json.dumps({'seed': 178}), encoding='ascii')
            self.assertEqual(workflow.seed_from_receipt(image), 178)
            stamp.write_text(json.dumps({'seed': True}), encoding='ascii')
            with self.assertRaises(ValueError):
                workflow.seed_from_receipt(image)

    def test_wsl_usb_uses_windows_python_and_converts_image(self):
        with patch.object(workflow, 'is_wsl', return_value=True), \
                patch.object(workflow.shutil, 'which', return_value='/mnt/c/py.exe'), \
                patch.object(workflow, 'winpath', side_effect=['C:\\workflow.py', 'C:\\image.bit']), \
                patch.object(workflow, 'run') as run:
            workflow.usb_command('ulx5m_dfu_update.py', '--image', Path('image.bit'))
        run.assert_called_once_with('/mnt/c/py.exe', '-3', 'C:\\workflow.py', '_windows-usb',
                                    'ulx5m_dfu_update.py', '--image', 'C:\\image.bit')

    def test_install_stops_on_primary_failure(self):
        events = Mock()
        events.primary.side_effect = subprocess.CalledProcessError(1, 'installer')
        with patch.object(workflow, 'preflight', events.preflight), \
                patch.object(workflow, 'install_primary', events.primary), \
                patch.object(workflow, 'install_secondary', events.secondary), \
                patch.object(workflow, 'test_return', events.test_return):
            self.assertEqual(workflow.main(['install']), 1)
        self.assertEqual(events.mock_calls, [call.preflight(), call.primary()])

    def test_jtag_detection_retries_transient_failures(self):
        failure = subprocess.CalledProcessError(1, 'detect', output='stdout\n', stderr='stderr\n')
        detect = Mock(side_effect=[failure, ValueError('incorrect/missing GateMate JTAG IDCODE'), None])
        with patch.object(workflow.time, 'sleep') as sleep, \
                patch.object(workflow, 'prompt') as prompt, \
                patch('builtins.print') as output:
            workflow.detect_with_retry(detect)
        self.assertEqual(detect.call_count, 3)
        self.assertEqual(sleep.call_args_list, [call(2), call(2)])
        self.assertIn(call('stdout\n', end='', flush=True), output.call_args_list)
        self.assertIn(call('stderr\n', end='', flush=True), output.call_args_list)
        prompt.assert_not_called()

    def test_jtag_detection_requires_manual_retry_after_three_failures(self):
        failure = subprocess.CalledProcessError(1, 'detect')
        detect = Mock(side_effect=[failure, failure, failure, None])
        with patch.object(workflow.time, 'sleep'), \
                patch.object(workflow, 'prompt') as prompt:
            workflow.detect_with_retry(detect)
        self.assertEqual(detect.call_count, 4)
        prompt.assert_called_once()
        self.assertEqual(prompt.call_args.args[1], 'READY')

    def test_jtag_detection_cancellation_and_configuration_errors_stop(self):
        detect = Mock(side_effect=ValueError('incorrect/missing GateMate JTAG IDCODE'))
        with patch.object(workflow.time, 'sleep'), \
                patch.object(workflow, 'prompt', side_effect=ValueError('cancelled')):
            with self.assertRaisesRegex(ValueError, 'cancelled'):
                workflow.detect_with_retry(detect)
        self.assertEqual(detect.call_count, 3)
        detect = Mock(side_effect=ValueError('openFPGALoader is missing'))
        with patch.object(workflow.time, 'sleep') as sleep, \
                patch.object(workflow, 'prompt') as prompt:
            with self.assertRaisesRegex(ValueError, 'missing'):
                workflow.detect_with_retry(detect)
        detect.assert_called_once_with()
        sleep.assert_not_called()
        prompt.assert_not_called()

    def test_primary_declined_or_changed_never_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'primary.bit'
            image.write_bytes(b'changed')
            with patch.object(workflow, 'PRIMARY', image), \
                    patch.object(workflow, 'test_primary', return_value=hashlib.sha256(b'old').hexdigest()), \
                    patch.object(workflow, 'prompt') as prompt, \
                    patch.object(workflow, 'helper') as helper:
                prompt.side_effect = ValueError('cancelled')
                with self.assertRaises(ValueError):
                    workflow.install_primary()
                prompt.side_effect = None
                with self.assertRaises(ValueError):
                    workflow.install_primary()
                helper.assert_not_called()

    def test_primary_reset_checkpoint_precedes_guarded_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'primary.bit'
            image.write_bytes(b'candidate')
            digest = hashlib.sha256(b'candidate').hexdigest()
            events = Mock()
            events.test.return_value = digest
            native = b'\xff' * 0x400000
            events.native.return_value = (Path(tmp) / 'native.bin', native)
            with patch.object(workflow, 'BUILD', Path(tmp)), \
                    patch.object(workflow, 'native_snapshot', events.native), \
                    patch.object(workflow, 'PRIMARY', image), \
                    patch.object(workflow, 'test_primary', events.test), \
                    patch.object(workflow, 'test_jtag_flash', events.probe), \
                    patch.object(workflow, 'prompt', events.prompt), \
                    patch.object(workflow, 'helper', events.helper):
                workflow.install_primary()
            self.assertEqual([entry[0] for entry in events.mock_calls],
                             ['test', 'native', 'probe', 'prompt', 'helper'])
            message, token = events.prompt.call_args.args
            self.assertIn('Keep both boards powered', message)
            self.assertIn('do not change SW1 or press BTN2', message)
            self.assertIn(digest, message)
            self.assertEqual(token, workflow.PRIMARY_CONFIRM)
            events.helper.assert_called_once_with(
                'ulx5m_flash_install.py', 'install', '--runtime-primary',
                '--packaged', '--expected-sha256', digest, '--no-auto-rollback',
                '--native-reference', Path(tmp) / 'native.bin', '--native-sha256',
                hashlib.sha256(native).hexdigest(), '--confirm', workflow.PRIMARY_CONFIRM)
            events.probe.assert_called_once_with(native[:4096])

    def test_flash_probe_accepts_only_six_matching_samples(self):
        valid = bytes.fromhex('d901ed96') + bytes(4092)
        with tempfile.TemporaryDirectory() as tmp, patch.object(workflow, 'BUILD', Path(tmp)):
            def read(*args, **kwargs):
                self.assertEqual(args[:-1], ('--dump-flash', '--file-size', '4096', '-o', '0'))
                self.assertEqual(kwargs, {'capture': True})
                Path(args[-1]).write_bytes(valid)
                return 'valid JEDEC'

            jtag = Mock(side_effect=read)
            check = Mock()
            workflow.probe_flash(jtag, str, check)
            self.assertEqual(jtag.call_count, 6)
            self.assertEqual(check.call_args_list, [call('valid JEDEC', 0)] * 6)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_flash_probe_rejects_invalid_jedec_and_data(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(workflow, 'BUILD', Path(tmp)):
            jtag = Mock(return_value='shifted JEDEC')
            with self.assertRaisesRegex(ValueError, 'invalid JEDEC'):
                workflow.probe_flash(jtag, str, Mock(side_effect=ValueError('invalid JEDEC')))
            jtag.assert_called_once()
            for samples in ([bytes(4096)], [bytes.fromhex('d901ed96')],
                            [bytes.fromhex('d901ed96') + bytes(4092),
                             bytes.fromhex('d901ed96') + bytes([1]) * 4092]):
                with self.subTest(lengths=[len(x) for x in samples]):
                    def read(*args, **kwargs):
                        Path(args[-1]).write_bytes(samples.pop(0))
                        return 'valid JEDEC'

                    with self.assertRaises(ValueError):
                        workflow.probe_flash(read, str, Mock())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_resume_requires_match_and_probe_before_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'primary.bit'
            image.write_bytes(b'candidate')
            digest = hashlib.sha256(b'candidate').hexdigest()
            events = Mock()
            events.qualify.return_value = events.sram.return_value = digest
            events.native.return_value = (Path(tmp) / 'native.bin', b'\xff' * 0x400000)
            with patch.object(workflow, 'BUILD', Path(tmp)), \
                    patch.object(workflow, 'native_snapshot', events.native), \
                    patch.object(workflow, 'PRIMARY', image), \
                    patch.object(workflow, 'qualify_primary', events.qualify), \
                    patch.object(workflow, 'test_primary', events.sram), \
                    patch.object(workflow, 'test_jtag_flash', events.probe), \
                    patch.object(workflow, 'prompt', events.prompt), \
                    patch.object(workflow, 'helper', events.helper):
                with self.assertRaises(ValueError):
                    workflow.resume_primary('0' * 64)
                events.probe.assert_not_called()
                events.prompt.assert_not_called()
                events.helper.assert_not_called()
                events.probe.side_effect = ValueError('shifted JEDEC')
                with self.assertRaises(ValueError):
                    workflow.resume_primary(digest)
                events.prompt.assert_not_called()
                events.helper.assert_not_called()
                events.probe.side_effect = None
                events.reset_mock()
                workflow.resume_primary(digest)
                self.assertEqual([entry[0] for entry in events.mock_calls],
                                 ['qualify', 'sram', 'native', 'probe', 'prompt', 'helper'])

    def test_readiness_case_insensitive_but_write_tokens_exact(self):
        with patch.object(workflow.sys.stdin, 'isatty', return_value=True), \
                patch('builtins.input', side_effect=['ready', 'Ready',
                                                     workflow.PRIMARY_CONFIRM.lower(),
                                                     workflow.PRIMARY_CONFIRM,
                                                     workflow.SECONDARY_CONFIRM.lower(),
                                                     workflow.SECONDARY_CONFIRM]):
            workflow.prompt('ready?', 'READY')
            workflow.prompt('ready?', 'READY')
            with self.assertRaises(ValueError):
                workflow.prompt('write?', workflow.PRIMARY_CONFIRM)
            workflow.prompt('write?', workflow.PRIMARY_CONFIRM)
            with self.assertRaises(ValueError):
                workflow.prompt('write?', workflow.SECONDARY_CONFIRM)
            workflow.prompt('write?', workflow.SECONDARY_CONFIRM)

    def test_dark_sram_aborts_before_usb_claim(self):
        sys.path.insert(0, str(workflow.BOOT / 'tests'))
        import ulx5m_flash_install as installer
        with tempfile.TemporaryDirectory() as td:
            primary = Path(td) / 'primary.bit'
            primary.write_bytes(b'candidate')
            digest = hashlib.sha256(primary.read_bytes()).hexdigest()
            with patch.object(workflow, 'BUILD', Path(td)), \
                    patch.object(workflow, 'PRIMARY', primary), \
                    patch.object(workflow, 'qualify_primary', return_value=digest), \
                    patch.object(workflow, 'usb_command'), \
                    patch.object(workflow, 'detect_with_retry'), \
                    patch.object(installer, 'toolpath', return_value='candidate'), \
                    patch.object(installer, 'jtag'), \
                    patch.object(workflow, 'prompt', side_effect=[None, None, ValueError('cancelled')]) as prompt, \
                    patch.object(workflow, 'claim') as claim:
                with self.assertRaisesRegex(ValueError, 'cancelled'):
                    workflow.test_primary()
                self.assertEqual(prompt.call_args.args[1], 'PRIMARY-RUNNING')
                self.assertIn('press Enter to abort', prompt.call_args.args[0])
                claim.assert_not_called()

    def test_existing_usb_device_stops_before_sram_load(self):
        sys.path.insert(0, str(workflow.BOOT / 'tests'))
        import ulx5m_flash_install as installer
        with patch.object(workflow, 'qualify_primary', return_value='digest'), \
                patch.object(workflow, 'usb_command', side_effect=[None, ValueError('USB already present')]) as usb, \
                patch.object(workflow, 'detect_with_retry'), \
                patch.object(workflow, 'prompt'), \
                patch.object(installer, 'jtag') as jtag:
            with self.assertRaisesRegex(ValueError, 'USB already present'):
                workflow.test_primary()
            self.assertEqual(usb.call_args_list, [call(), call('ulx5m_runtime.py', 'require-no-device')])
            jtag.assert_not_called()

    def test_existing_native_snapshot_is_rejected_before_usb(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'flash.bin'
            path.write_bytes(b'old snapshot')
            with patch.object(workflow, 'run') as run:
                with self.assertRaisesRegex(ValueError, 'existing native SPI snapshot'):
                    workflow.native_snapshot(Path(td), path.name)
                run.assert_not_called()

    def test_primary_failure_in_sram_prevents_confirmation(self):
        with patch.object(workflow, 'test_primary', side_effect=ValueError('no USB')), \
                patch.object(workflow, 'prompt') as prompt, \
                patch.object(workflow, 'helper') as helper:
            with self.assertRaises(ValueError):
                workflow.install_primary()
        prompt.assert_not_called()
        helper.assert_not_called()

    def test_secondary_requires_claim_and_confirmation_then_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'secondary.bit'
            image.write_bytes(b'candidate')
            events = Mock()
            events.qualify.return_value = hashlib.sha256(b'candidate').hexdigest()
            before = b'\xff' * 0x400000
            after = before[:0x201000] + b'candidate' + before[0x201009:]
            events.native.side_effect = [(Path(tmp) / 'before.bin', before), (Path(tmp) / 'after.bin', after)]
            with patch.object(workflow, 'BUILD', Path(tmp)), \
                    patch.object(workflow, 'native_snapshot', events.native), \
                    patch.object(workflow, 'SECONDARY', image), \
                    patch.object(workflow, 'qualify_secondary', events.qualify), \
                    patch.object(workflow, 'usb_command', events.usb), \
                    patch.object(workflow, 'claim', events.claim), \
                    patch.object(workflow, 'prompt', events.prompt):
                workflow.install_secondary()
            self.assertEqual([entry[0] for entry in events.mock_calls],
                             ['qualify', 'usb', 'prompt', 'claim', 'native', 'prompt', 'usb', 'native'])
            self.assertEqual(events.prompt.call_args.args[1], workflow.SECONDARY_CONFIRM)
            self.assertEqual(events.usb.call_args, call(
                'ulx5m_dfu_update.py', '--runtime-image', '--image', image,
                '--expected-sha256', hashlib.sha256(b'candidate').hexdigest(),
                '--confirm', workflow.SECONDARY_CONFIRM, '--execute'))

    def test_return_has_no_programming_calls(self):
        with patch.object(workflow, 'usb_command') as usb, \
                patch.object(workflow, 'prompt'), \
                patch.object(workflow.time, 'sleep') as sleep:
            workflow.test_return()
        self.assertEqual(usb.call_args_list, [call(), call('ulx5m_runtime.py', 'enter-dfu'),
                                             call('ulx5m_runtime.py', 'claim-dfu')])
        sleep.assert_called_once_with(20)

    def test_enter_dfu_verbose_is_forwarded_without_programming(self):
        with patch.object(workflow, 'usb_command') as usb:
            self.assertEqual(workflow.main(['enter-dfu']), 0)
            self.assertEqual(workflow.main(['enter-dfu', '--verbose']), 0)
        self.assertEqual(usb.call_args_list, [call('ulx5m_runtime.py', 'enter-dfu'),
                                             call('ulx5m_runtime.py', 'enter-dfu', '--verbose')])
        with patch.object(workflow, 'usb_command') as usb:
            with self.assertRaises(SystemExit):
                workflow.main(['install', '--verbose'])
        usb.assert_not_called()

    def test_selection_is_atomic_and_legacy_default_is_source(self):
        selected = []
        def record():
            selected.append((workflow.PRIMARY, workflow.SECONDARY, workflow.FROM_BUILD))
        with patch.object(workflow, 'preflight', side_effect=record):
            self.assertEqual(workflow.main([]), 0)
            self.assertEqual(workflow.main(['preflight', '--from-build']), 0)
            self.assertEqual(workflow.main([], legacy=True), 0)
        self.assertEqual(selected, [(workflow.PACKAGE_PRIMARY, workflow.PACKAGE_SECONDARY, False),
                                    (workflow.BUILD_PRIMARY, workflow.BUILD_SECONDARY, True),
                                    (workflow.BUILD_PRIMARY, workflow.BUILD_SECONDARY, True)])

    def test_native_windows_preflight_does_not_require_wsl_or_tools(self):
        with patch.object(workflow.sys, 'platform', 'win32'), \
                patch.object(workflow, 'preflight') as preflight:
            self.assertEqual(workflow.main([]), 0)
            preflight.assert_called_once_with()
            with self.assertRaises(SystemExit):
                workflow.main(['install', '--from-build'])

    def test_packaged_preflight_real_files_no_make_or_usb(self):
        with patch.object(workflow, 'make') as make, patch.object(workflow, 'usb_command') as usb:
            self.assertEqual(workflow.main([]), 0)
        make.assert_not_called()
        usb.assert_not_called()

    def test_compatibility_entry_point_keeps_source_default(self):
        command = [sys.executable, str(Path(__file__).with_name('install-ulx5m-runtime.py')), 'preflight']
        # In a release-only temporary checkout the legacy entry point must not
        # silently fall back to the packaged images if a local receipt is absent.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root / 'scripts'
            scripts.mkdir()
            for name in ('install-ulx5m-runtime.py', 'factory-install-ulx5m-bootloader.py'):
                (scripts / name).write_bytes(Path(__file__).with_name(name).read_bytes())
            result = subprocess.run([command[0], str(scripts / 'install-ulx5m-runtime.py'), 'preflight'],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('build-ulx5m-gs', result.stderr)
            self.assertIn('No flash programming', result.stderr)

    def test_nonwriting_failures_do_not_report_flash_recovery(self):
        error = io.StringIO()
        with patch.object(workflow, 'usb_command', side_effect=ValueError('no matching')), \
                contextlib.redirect_stderr(error):
            self.assertEqual(workflow.main(['claim']), 1)
        self.assertIn('No flash programming', error.getvalue())
        self.assertNotIn('retain recovery', error.getvalue())

    def test_secondary_changed_after_qualification_or_authorization_stops(self):
        for change_at in ('claim', 'prompt'):
            with self.subTest(change_at=change_at), tempfile.TemporaryDirectory() as tmp:
                image = Path(tmp) / 'secondary.bit'
                image.write_bytes(b'candidate')
                digest = hashlib.sha256(image.read_bytes()).hexdigest()
                def change(*args):
                    image.write_bytes(b'changed')
                def prompt(message, token):
                    if change_at == 'prompt' and token == workflow.SECONDARY_CONFIRM:
                        change()
                with patch.object(workflow, 'BUILD', Path(tmp)), \
                        patch.object(workflow, 'native_snapshot', return_value=(Path(tmp) / 'before.bin', b'\xff' * 0x400000)), \
                        patch.object(workflow, 'SECONDARY', image), \
                        patch.object(workflow, 'qualify_secondary', return_value=digest), \
                        patch.object(workflow, 'usb_command') as usb, \
                        patch.object(workflow, 'claim', side_effect=change if change_at == 'claim' else None), \
                        patch.object(workflow, 'prompt', side_effect=prompt):
                    with self.assertRaisesRegex(ValueError, 'changed'):
                        workflow.install_secondary()
                usb.assert_called_once_with()

    def test_install_stops_on_secondary_failure(self):
        events = Mock()
        events.secondary.side_effect = ValueError('readback mismatch')
        with patch.object(workflow, 'preflight', events.preflight), \
                patch.object(workflow, 'install_primary', events.primary), \
                patch.object(workflow, 'install_secondary', events.secondary), \
                patch.object(workflow, 'test_return', events.test_return):
            self.assertEqual(workflow.main(['install']), 1)
        self.assertEqual(events.mock_calls, [call.preflight(), call.primary(), call.secondary()])

    def test_blank_flash_probe_requires_matching_native_reference(self):
        blank = b'\xff' * 4096
        with tempfile.TemporaryDirectory() as tmp, patch.object(workflow, 'BUILD', Path(tmp)):
            def read(*args, **kwargs):
                Path(args[-1]).write_bytes(blank)
                return 'valid JEDEC'
            with self.assertRaises(ValueError):
                workflow.probe_flash(read, str, Mock())
            workflow.probe_flash(read, str, Mock(), blank)
            with self.assertRaisesRegex(ValueError, 'native SPI sample'):
                workflow.probe_flash(read, str, Mock(), bytes(4096))

    def test_factory_inspection_does_not_authorize_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'primary.bit'
            image.write_bytes(b'candidate')
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            with patch.object(workflow, 'BUILD', Path(tmp)), \
                    patch.object(workflow, 'PRIMARY', image), \
                    patch.object(workflow, 'test_primary', return_value=digest), \
                    patch.object(workflow, 'native_snapshot', return_value=(Path(tmp) / 'native.bin', b'\xff' * 0x400000)), \
                    patch.object(workflow, 'test_jtag_flash'), \
                    patch.object(workflow, 'prompt') as prompt, \
                    patch.object(workflow, 'helper') as helper:
                workflow.test_factory_flash()
                prompt.assert_not_called()
                self.assertIn('--inspect-only', helper.call_args.args)
                self.assertEqual(helper.call_args.args[-1], 'READ-ONLY')

    def test_secondary_full_chip_preserves_all_other_sectors(self):
        before = b'R' * 0x400000
        image = b'candidate'
        after = before[:0x201000] + image.ljust(4096, b'\xff') + before[0x202000:]
        workflow.verify_secondary_flash(before, after, image)
        for offset in (0, 0x80000, 0x201000, 0x201fff, 0x202000, 0x3fffff):
            changed = bytearray(after)
            changed[offset] ^= 1
            with self.assertRaisesRegex(ValueError, 'full-chip verification mismatch'):
                workflow.verify_secondary_flash(before, changed, image)

    def test_noninteractive_confirmation_fails_closed(self):
        with patch.object(workflow.sys.stdin, 'isatty', return_value=False), \
                patch('builtins.input') as read:
            with self.assertRaises(ValueError):
                workflow.prompt('write?', 'YES')
        read.assert_not_called()


if __name__ == '__main__':
    unittest.main()
