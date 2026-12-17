#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline orchestration regression tests; never access USB, JTAG or flash."""

import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, call, patch

import openfpgaloader_defaults as programmer_defaults

spec = importlib.util.spec_from_file_location(
    'workflow', Path(__file__).with_name('install-ulx5m-runtime.py'))
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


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
    def test_factory_rejects_current_package_before_detection(self):
        factory = Path(__file__).with_name('factory-install-ulx5m-bootloader.py')
        with patch('sys.platform', 'linux'), patch.dict('os.environ', {}, clear=True), \
                patch('platform.release', return_value='Linux'), \
                patch('shutil.which', return_value=str(factory)), \
                patch('subprocess.check_output', return_value='openFPGALoader ' + programmer_defaults.UPSTREAM_VERSION) as loader, \
                patch('subprocess.run', side_effect=AssertionError('unexpected JTAG')):
            with self.assertRaisesRegex(SystemExit, 'Legacy FWTN pair required'):
                runpy.run_path(str(factory))
            self.assertEqual(loader.call_count, 1)
            self.assertEqual(loader.call_args.args[0][-1], '--version')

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
            with patch.object(workflow, 'PRIMARY', image), \
                    patch.object(workflow, 'test_primary', events.test), \
                    patch.object(workflow, 'test_jtag_flash', events.probe), \
                    patch.object(workflow, 'prompt', events.prompt), \
                    patch.object(workflow, 'helper', events.helper):
                workflow.install_primary()
            self.assertEqual([entry[0] for entry in events.mock_calls],
                             ['test', 'probe', 'prompt', 'helper'])
            message, token = events.prompt.call_args.args
            self.assertIn('Keep both boards powered', message)
            self.assertIn('do not change SW1 or press BTN2', message)
            self.assertIn(digest, message)
            self.assertEqual(token, workflow.PRIMARY_CONFIRM)
            events.helper.assert_called_once_with(
                'ulx5m_flash_install.py', 'install', '--runtime-primary',
                '--confirm', workflow.PRIMARY_CONFIRM)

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
            with patch.object(workflow, 'PRIMARY', image), \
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
                                 ['qualify', 'probe', 'prompt', 'helper'])
                events.sram.assert_not_called()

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
            with patch.object(workflow, 'SECONDARY', image), \
                    patch.object(workflow, 'qualify_secondary', events.qualify), \
                    patch.object(workflow, 'usb_command', events.usb), \
                    patch.object(workflow, 'claim', events.claim), \
                    patch.object(workflow, 'prompt', events.prompt):
                workflow.install_secondary()
            self.assertEqual([entry[0] for entry in events.mock_calls],
                             ['qualify', 'usb', 'prompt', 'claim', 'prompt', 'usb'])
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
        sleep.assert_called_once_with(15)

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

    def test_noninteractive_confirmation_fails_closed(self):
        with patch.object(workflow.sys.stdin, 'isatty', return_value=False), \
                patch('builtins.input') as read:
            with self.assertRaises(ValueError):
                workflow.prompt('write?', 'YES')
        read.assert_not_called()


if __name__ == '__main__':
    unittest.main()
