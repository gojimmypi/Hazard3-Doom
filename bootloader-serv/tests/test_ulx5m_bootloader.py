#!/usr/bin/env python3
"""Pure-Python offline integrity and fail-closed qualification tests."""
from pathlib import Path
import json
import zipfile
import subprocess
import unittest
from unittest import mock
import tempfile
import ulx5m_flash_install as installer

from ulx5m_bootloader import (
    BOOTSTRAP, BOOTSTRAP_SHA, BOOTADDR, PINMAP,
    check_clock_topology, check_timing, derive_image, fingerprint,
    rom_text, routed_clocks, sha, validate_manifest,
)
from cfgcmd_codec import (CMD_CHG_STATUS, CMD_CFGRST, CMD_FRAM, CMD_JUMP,
                          crc16, packet, parse_commands)

ROOT = Path(__file__).resolve().parents[1]

# Independent fixture requirements: changing the qualifier must not change its tests.
CFG_MHZ = 25.0
USB_MHZ = 48.0
CFG_CLOCK = 'cfg25_i.clk25'
USB_CLOCK = 'bram_i.clk'
NATIVE_CLOCK = 'clk25'
PRIMARY_ROUTED = ((CFG_CLOCK, 36.4, CFG_MHZ), (USB_CLOCK, 50.5, USB_MHZ))


def sample_netlist():
    return {'modules': {'top_ulx5m_gs_bootloader': {'cells': {
        'clocks.clk_buf_i': {'type': 'CC_IBUF',
                             'connections': {'I': [1], 'Y': [2]}},
        'clocks.cfg_clock_i': {'type': 'CC_BUFG',
                               'connections': {'I': [2], 'O': [3]}},
        'clocks.pll_i': {'type': 'CC_PLL_ADV',
                         'parameters': {bank: format(0x01cb01106400640408206082, '096b')
                                        for bank in ('PLL_CFG_A', 'PLL_CFG_B')},
                         'connections': {'CLK_REF': [2], 'CLK0': [4]}},
        'clocks.bufg_i': {'type': 'CC_BUFG',
                          'connections': {'I': [4], 'O': [5]}},
        'cfg25_i.cfg_i': {'type': 'CC_CFG_CTRL',
                          'connections': {'CLK': [3]}}
    }}}}


def timing_report(clock, actual_mhz, required_mhz, status=None):
    # An explicit status allows negative tests with inconsistent tool output.
    if status is None:
        status = 'PASS' if actual_mhz >= required_mhz else 'FAIL'
    return ("Info: Max frequency for clock '%s': %.2f MHz (%s at %.2f MHz)\n" %
            (clock, actual_mhz, status, required_mhz))


def timing_log(routed, pins, *, placement=(), routing_completed=True,
               normally_finished=True):
    # Match nextpnr's report order: pin constraints, placement, then final routing.
    text = "Info: constraining clock net '%s' to %.2f MHz\n" % (NATIVE_CLOCK, CFG_MHZ)
    for signal, pad in pins.items():
        text += "Constraining '%s' to pad '%s'\n" % (signal, pad)
    text += ''.join(timing_report(*clock) for clock in placement)
    if routing_completed:
        text += "Info: Router2 time 1.00s\n"
    text += ''.join(timing_report(*clock) for clock in routed)
    if normally_finished:
        text += "Info: Program finished normally.\n"
    return text


def sample_log(fail=False, *, routed=None, pins=PINMAP, **kwargs):
    if routed is None:
        routed = PRIMARY_ROUTED if not fail else (PRIMARY_ROUTED[0], (USB_CLOCK, 40.0, USB_MHZ))
    return timing_log(routed, pins, **kwargs)


class BootloaderOffline(unittest.TestCase):
    def test_canonical_names_and_no_flash_invocations(self):
        mk = (ROOT / 'Makefile.ulx5m-gs').read_text(encoding='ascii')
        top = (ROOT / 'rtl/top_ulx5m_gs_bootloader.v').read_text(encoding='ascii')
        self.assertIn('bootaddr 2101248', mk)
        self.assertIn('PACK-ONLY.bit', mk)
        self.assertIn('RUN := $(OUT)/bootloader', mk)
        self.assertNotIn('openFPGALoader', mk)
        self.assertNotIn('dfu-util', mk)
        self.assertNotIn('ULX5M_V79', top)
        # Only the isolated maintenance and opt-in startup diagnostic variants.
        self.assertEqual(top.count('`ifdef'), 5)
        self.assertEqual(top.count('`ifdef ULX5M_PRIMARY_MAINTENANCE'), 2)
        self.assertEqual(top.count('`ifdef ULX5M_STARTUP_DIAG'), 3)
        self.assertEqual(top.count('`elsif'), 1)
        self.assertEqual(top.count('`elsif ULX5M_STARTUP_DIAG'), 1)
        self.assertIn('PRIMARY_MAINTENANCE=0', mk)
        self.assertIn('MAINT_RUN := $(OUT)/maintenance', mk)
        self.assertIn('module top_ulx5m_gs_bootloader (', top)
        self.assertIn('build-ulx5m-gs/bootloader/ulx5m_bootloader.hex', top)
        self.assertIn('.clk25(clk_cfg25)', top)
        self.assertIn('CC_BUFG cfg_clock_i',
                      (ROOT / 'rtl/sysmgr_gatemate.v').read_text(encoding='ascii'))
        self.assertIn('build-ulx5m-gs/bootloader/cmd.hex',
                      (ROOT / 'rtl/ulx5m_cfg_autoboot_25.v').read_text(encoding='ascii'))
        self.assertNotIn('normal-boot-dfu-hw-native', mk)
        self.assertEqual(len(list(ROOT.glob('Makefile.ulx5m*'))), 1)

    def test_firmware_and_sweep_build_reproducibility(self):
        mk = (ROOT / 'Makefile.ulx5m-gs').read_text(encoding='ascii')
        fw = (ROOT / 'fw/Makefile.ulx5m-gs').read_text(encoding='ascii')
        self.assertIn('$(FW): $(wildcard fw/*.c)', mk)
        self.assertIn('fw/Makefile.ulx5m-gs force-generated | $(RUN)', mk)
        self.assertIn('$(MAKE) -B -C fw', mk)
        self.assertIn('DFU_FULL_IMAGE=$(DFU_FULL_IMAGE)', mk)
        self.assertIn('--profile $(FW_PROFILE)', mk)
        self.assertIn('$(MC): cores/usb/utils/microcode.py force-generated', mk)
        self.assertIn('EXPECTED_RISCV_GCC_VERSION ?= 12.2.0', mk)
        self.assertIn('EXPECTED_GCC_VERSION ?= 12.2.0', fw)
        self.assertIn("'$(CC)' -dumpfullversion", fw)
        self.assertIn('sha256sum $(CMD) $(JSON)', mk)
        self.assertIn('sha256sum $(FW) $(MC) $(CCF) $(SDC)', mk)

    def test_primary_runtime_profile_single_elaboration(self):
        mk = (ROOT / 'Makefile.ulx5m-gs').read_text(encoding='ascii')
        top = (ROOT / 'rtl/top_ulx5m_gs_bootloader.v').read_text(encoding='ascii')
        # Both entrypoints must set the profile before the sole synthesis pass.
        self.assertEqual(mk.count('read_verilog -defer $(PRIMARY_DEFINE) '
                                  '-Icores/usb/rtl $(SRC); synth_gatemate'), 2)
        self.assertNotIn('hierarchy -top $(TOP) -chparam', mk)
        self.assertIn('`ifndef ULX5M_RUNTIME_WINDOW\n'
                      '`define ULX5M_RUNTIME_WINDOW 0', top)
        self.assertIn('parameter integer RUNTIME_WINDOW = `ULX5M_RUNTIME_WINDOW;', top)
        self.assertIn('generate if (RUNTIME_WINDOW)', top)
        # Inspect the real Makefile expansion without requiring FPGA tools.
        extra = '.PHONY: profile-check\nprofile-check:\n\t@echo $(PRIMARY_DEFINE) $(FW_PROFILE)\n'
        for window, profile in ((0, 'FWTF'), (1, 'FWTF-RUNTIME')):
            with self.subTest(window=window):
                actual = subprocess.check_output(
                    ['make', '--no-print-directory', '-f', 'Makefile.ulx5m-gs',
                     '-f', '-', 'profile-check', 'DFU_FULL_IMAGE=1',
                     'RUNTIME_WINDOW=%d' % window], cwd=ROOT, input=extra, text=True)
                self.assertEqual(actual.strip(),
                                 '-DULX5M_RUNTIME_WINDOW=%d %s' % (window, profile))

    @staticmethod
    def fram_with_jump_crc():
        # A 0x1400-byte FRAM with the same DA A3 CRC as the production frame.
        # The first two payload bytes select that CRC without embedding an image.
        frame = bytes.fromhex('d2 14 00 8a 0e 2f 2e') + bytes(5118)
        return frame + bytes.fromhex('da a3')

    def test_fram_length_and_jump_crc(self):
        frame = self.fram_with_jump_crc()
        self.assertEqual(crc16(frame[:-2]) ^ 0xffff, 0xa3da)
        status = packet(CMD_CHG_STATUS, bytes(12))
        # Leave enough padding for the old parser to consume a spurious JUMP.
        records = parse_commands(frame + bytes(256) + status)
        self.assertEqual(records, [(0, CMD_FRAM, frame[5:-2]),
                                   (len(frame) + 256, CMD_CHG_STATUS, bytes(12))])
        for truncated in (frame[:6], frame[:-3], frame[:-1]):
            with self.assertRaisesRegex(ValueError, 'Truncated command'):
                parse_commands(truncated)

    def test_maintenance_qualifier_disallows_reconfiguration(self):
        from types import SimpleNamespace
        from ulx5m_bootloader import qualify_maintenance
        base = FullImageHostOffline.valid_secondary()
        image = base[:7] + self.fram_with_jump_crc() + base[7:]
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bit, manifest, stamp, netlist, log = (p / name for name in (
                'maintenance.bit', 'source.sha256', 'stamp.json', 'netlist.json', 'pnr.log'))

            def save_image(payload):
                bit.write_bytes(payload)
                stamp.write_text(json.dumps({'sha256': sha(payload), 'seed': 160,
                                             'profile': 'FWPM'}), encoding='ascii')

            save_image(image)
            inputs = ['rtl/top_ulx5m_gs_bootloader.v']
            manifest.write_text(fingerprint(inputs), encoding='ascii')
            data = sample_netlist()
            cells = data['modules']['top_ulx5m_gs_bootloader']['cells']
            cfg = cells.pop('cfg25_i.cfg_i')
            for i in range(4):
                cells['ram%d' % i] = {'type': 'CC_BRAM_20K'}
            netlist.write_text(json.dumps(data), encoding='ascii')
            log.write_text(timing_log(((USB_CLOCK, 50.5, USB_MHZ),), PINMAP), encoding='ascii')
            args = SimpleNamespace(bit=bit, source_sha=manifest, stamp=stamp,
                                   json=netlist, pnr_log=log, seed=160, inputs=inputs)
            qualify_maintenance(args)
            # An actual JUMP before the final status must still fail, even
            # with a matching receipt and a valid preceding FRAM.
            bad = image[:-18] + packet(CMD_JUMP, bytes(4)) + image[-18:]
            save_image(bad)
            with self.assertRaisesRegex(ValueError, 'packed JUMP'):
                qualify_maintenance(args)
            save_image(image)
            cells['cfg25_i.cfg_i'] = cfg
            netlist.write_text(json.dumps(data), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'CC_CFG_CTRL'):
                qualify_maintenance(args)
            del cells['cfg25_i.cfg_i']
            netlist.write_text(json.dumps(data), encoding='ascii')
            log.write_text(timing_log(((USB_CLOCK, 45.0, USB_MHZ),), PINMAP), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'timing failed'):
                qualify_maintenance(args)

    def test_bootstrap_rom_seed(self):
        self.assertEqual(len(BOOTSTRAP), 27)
        self.assertEqual(sha(BOOTSTRAP), BOOTSTRAP_SHA)
        self.assertEqual(len(rom_text(BOOTSTRAP).splitlines()), 27)

    def test_packed_command_codec(self):
        status = bytearray(12)
        status[0] = status[2] = 8
        packed = (packet(CMD_CHG_STATUS, bytes(status)) +
                  packet(CMD_CFGRST, b'\x00') +
                  packet(CMD_JUMP, BOOTADDR.to_bytes(4, 'little')))
        frame = derive_image(packed)
        self.assertEqual(len(frame), 27)
        self.assertEqual(frame[:2], bytes([CMD_CHG_STATUS, 12]))
        self.assertEqual(frame[-9:], bytes(4) + bytes([0x33]) + bytes(4))
        with self.assertRaises(ValueError):
            derive_image(packed[:-1])

    def test_rom_convergence_status_is_distinct_from_failure(self):
        import contextlib
        import io
        from ulx5m_bootloader import parser_main
        from ulx5m_runtime import main as runtime_main
        with tempfile.TemporaryDirectory() as td:
            bit = Path(td) / 'packed.bit'
            cmd = Path(td) / 'cmd.hex'
            for main, address in ((parser_main, BOOTADDR), (runtime_main, 0)):
                with self.subTest(address=address):
                    packed = (packet(CMD_CHG_STATUS, bytes.fromhex('1F100821C300000000000000')) +
                              packet(CMD_CFGRST, b'\x00') +
                              packet(CMD_JUMP, address.to_bytes(4, 'little')))
                    if address == 0:
                        packed = bytes.fromhex('d901ed96104dd6') + bytes(256) + packed
                    bit.write_bytes(packed)
                    cmd.write_text('00\n', encoding='ascii')
                    base = ['derive', '--bit', str(bit), '--hex', str(cmd)]
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        self.assertEqual(main(base + ['--check-convergence']), 3)
                        self.assertIn('[RETRY]', out.getvalue())
                        self.assertNotIn('[FAIL]', err.getvalue())
                        self.assertEqual(cmd.read_text(), '00\n')
                        self.assertEqual(main(base + ['--check']), 1)
                        self.assertIn('[FAIL]', err.getvalue())
                        self.assertEqual(main(base + (['--write'] if address else [])), 0)
                        self.assertEqual(main(base + ['--check-convergence']), 0)
                        bit.write_bytes(b'invalid')
                        self.assertEqual(main(base + ['--check-convergence']), 1)
                        bit.write_bytes(packed)
                        cmd.unlink()
                        self.assertEqual(main(base + ['--check-convergence']), 1)

    def test_exact_usb_pll_guard(self):
        for failure in ('legacy', 'old-a', 'old-b', 'old-both',
                        'wrong-a', 'wrong-b', 'missing', 'extra'):
            data = sample_netlist()
            cells = data['modules']['top_ulx5m_gs_bootloader']['cells']
            pll = cells['clocks.pll_i']
            if failure == 'legacy':
                pll['type'] = 'CC_PLL'
            elif failure.startswith('old-'):
                old = format(0x01cb01106400140508103082, '096b')
                if failure in ('old-a', 'old-both'):
                    pll['parameters']['PLL_CFG_A'] = old
                if failure in ('old-b', 'old-both'):
                    pll['parameters']['PLL_CFG_B'] = old
            elif failure == 'wrong-a':
                pll['parameters']['PLL_CFG_A'] = '0' * 96
            elif failure == 'wrong-b':
                pll['parameters']['PLL_CFG_B'] = '1' * 96
            elif failure == 'missing':
                del pll['parameters']['PLL_CFG_B']
            else:
                cells['second_pll'] = dict(pll)
            with self.subTest(failure=failure):
                with self.assertRaisesRegex(ValueError, 'exact USB PLL'):
                    check_clock_topology(data)

    def test_global_clock_topology(self):
        good = sample_netlist()
        self.assertTrue(check_clock_topology(good))
        raw = json.loads(json.dumps(good))
        raw['modules']['top_ulx5m_gs_bootloader']['cells']['cfg25_i.cfg_i']['connections']['CLK'] = [1]
        with self.assertRaisesRegex(ValueError, 'not supplied by CC_BUFG'):
            check_clock_topology(raw)
        wrong_pll = json.loads(json.dumps(good))
        wrong_pll['modules']['top_ulx5m_gs_bootloader']['cells']['clocks.pll_i']['connections']['CLK_REF'] = [9]
        with self.assertRaisesRegex(ValueError, 'share one input buffer'):
            check_clock_topology(wrong_pll)

    def test_timing_and_flash_pin_guards(self):
        self.assertEqual(len(check_timing(sample_log())), 2)
        with self.assertRaisesRegex(ValueError, 'timing failed'):
            check_timing(sample_log(fail=True))
        with self.assertRaisesRegex(ValueError, 'flash pad'):
            check_timing(sample_log(pins={signal: ('IO_WA_B9' if pad == 'IO_WA_B7' else pad)
                                          for signal, pad in PINMAP.items()}))
        with self.assertRaisesRegex(ValueError, '25 MHz'):
            check_timing(sample_log(routed=((CFG_CLOCK, 36.4, CFG_MHZ - 1), PRIMARY_ROUTED[1])))

    def test_timing_uses_only_completed_router2_report(self):
        # Reproduce the December toolchain's placement FAIL and routed PASS.
        placement = ((CFG_CLOCK, 58.36, CFG_MHZ), (USB_CLOCK, 25.90, USB_MHZ))
        self.assertEqual(check_timing(sample_log(placement=placement)),
                         [(36.4, 'PASS', CFG_MHZ), (50.5, 'PASS', USB_MHZ)])
        # A passing placement estimate must not hide a later routed failure.
        with self.assertRaisesRegex(ValueError, 'timing failed'):
            check_timing(sample_log(fail=True, placement=PRIMARY_ROUTED))
        with self.assertRaisesRegex(ValueError, 'routing completion marker'):
            check_timing(sample_log(placement=placement, routing_completed=False))
        with self.assertRaisesRegex(ValueError, 'normal routing completion'):
            check_timing(sample_log(placement=placement, normally_finished=False))
        with self.assertRaisesRegex(ValueError, 'missing two'):
            check_timing(sample_log(routed=PRIMARY_ROUTED[:1], placement=placement))
        with self.assertRaisesRegex(ValueError, 'duplicate routed clock'):
            check_timing(sample_log(routed=PRIMARY_ROUTED + PRIMARY_ROUTED[1:], placement=placement))

    def test_literal_nextpnr_timing_format(self):
        # Keep an independent excerpt from the December log, including its aligned clock names.
        report = ("Info: Router2 time 34.37s\n"
                  "Info: Max frequency for clock 'cfg25_i.clk25': 79.16 MHz (PASS at 25.00 MHz)\n"
                  "Info: Max frequency for clock    'bram_i.clk': 58.46 MHz (PASS at 48.00 MHz)\n"
                  "Info: Program finished normally.\n")
        self.assertEqual(routed_clocks(report), [(79.16, 'PASS', CFG_MHZ), (58.46, 'PASS', USB_MHZ)])
        # Reject either an explicit FAIL or a reported PASS below the required frequency.
        for actual, status in ((58.46, 'FAIL'), (40.0, 'PASS')):
            with self.subTest(actual=actual, status=status):
                inconsistent = sample_log(routed=(PRIMARY_ROUTED[0], (USB_CLOCK, actual, USB_MHZ, status)))
                with self.assertRaisesRegex(ValueError, 'timing failed'):
                    check_timing(inconsistent)

    def test_manifest_rejects_modified_source(self):
        names = ['Makefile.ulx5m-gs', 'rtl/sysmgr_gatemate.v']
        manifest = fingerprint(names)
        validate_manifest(manifest, names)
        with self.assertRaises(ValueError):
            validate_manifest(manifest, names[:-1])
        with self.assertRaises(ValueError):
            validate_manifest(manifest.replace('a', 'b', 1), names)

    def test_usb_status_read_and_startup_witness(self):
        usb = (ROOT / 'cores/usb/rtl/usb.v').read_text(encoding='ascii')
        startup = (ROOT / 'fw/start.S').read_text(encoding='ascii')
        self.assertIn('.s_read_0(eps_bus_read)', usb)
        self.assertNotIn('.s_read_0(eps_bus_ready)', usb)
        self.assertIn("cr_pu_ena  <= 1'b0;", usb)
        self.assertEqual(startup.count('#ifndef ULX5M_SERV_TEST'), 3)
        self.assertIn('// Light 1 LED', startup)
        self.assertIn('// Light 2 LED', startup)
        self.assertIn('// Light 3 LED', startup)

    def test_guarded_installer_primary_partition_and_authorization(self):
        source = bytes([0x33]) * installer.FLASH_SIZE
        target = b'candidate-image'
        expected = installer.expected_flash(source, target.ljust(10000, b'\0'))
        self.assertEqual(len(expected), installer.FLASH_SIZE)
        self.assertEqual(expected[installer.PRIMARY_SIZE:], source[installer.PRIMARY_SIZE:])
        self.assertEqual(expected[installer.PRIMARY_SIZE - 1], 0xff)
        with self.assertRaisesRegex(ValueError, 'secondary'):
            installer.expected_flash(bytes([0xff]) * installer.FLASH_SIZE,
                                     target.ljust(10000, b'\0'))
        with mock.patch.object(installer, 'install') as write:
            self.assertEqual(installer.main(['install', '--confirm', 'INVALID']), 1)
            write.assert_not_called()
        with mock.patch.object(installer, 'restore') as write:
            self.assertEqual(installer.main(['restore', '--session', '/tmp/untrusted',
                                             '--confirm', 'INVALID']), 1)
            write.assert_not_called()

    def test_packaged_images_require_pinned_identity_and_unique_inventory(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            directory = root / 'bin'
            directory.mkdir()
            primary, secondary = (installer.packaged_image(role) for role in ('primary', 'secondary'))
            self.assertEqual((len(primary), sha(primary)), (421539,
                'a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5'))
            self.assertEqual((len(secondary), sha(secondary)), (340730,
                '940224921daf7de0eabb9bf421d85641fce1659481208a60694de8d069bf92dc'))
            for role, data in (('primary', primary), ('secondary', secondary)):
                name, _, expected = installer.PACKAGED[role]
                (directory / name).write_bytes(data)
            manifest = directory / 'INVENTORY.sha256'
            lines = ['%s  %s\n' % (entry[2], entry[0]) for entry in installer.PACKAGED.values()]
            manifest.write_text(''.join(lines), encoding='ascii')
            with mock.patch.object(installer, 'ROOT', root / 'bootloader-serv'), \
                 mock.patch.object(installer.subprocess, 'run') as run:
                self.assertEqual(installer.packaged_image('primary'), primary)
                self.assertEqual(installer.packaged_image('secondary'), secondary)
                for bad in ('', lines[0] * 2, 'not-a-hash  ' + installer.PACKAGED['primary'][0] + '\n'):
                    manifest.write_text(bad, encoding='ascii')
                    with self.assertRaisesRegex(ValueError, 'inventory'):
                        installer.packaged_image('primary')
                manifest.write_text(''.join(lines), encoding='ascii')
                path = directory / installer.PACKAGED['primary'][0]
                path.unlink()
                with self.assertRaises(OSError):
                    installer.packaged_image('primary')
                # Wrong role, or a replacement plus regenerated inventory, cannot pass.
                path.write_bytes(bytes([primary[0] ^ 1]) + primary[1:])
                with self.assertRaisesRegex(ValueError, 'trusted release'):
                    installer.packaged_image('primary')
                path.write_bytes(secondary)
                with self.assertRaisesRegex(ValueError, 'trusted release'):
                    installer.packaged_image('primary')
                manifest.write_text('%s  %s\n' % (sha(secondary), path.name), encoding='ascii')
                with self.assertRaisesRegex(ValueError, 'inventory'):
                    installer.packaged_image('primary')
                run.assert_not_called()

    def test_primary_authorized_hash_checked_before_hardware(self):
        with mock.patch.object(installer, 'packaged_image', return_value=b'candidate'), \
             mock.patch.object(installer, 'detect') as detect:
            with self.assertRaisesRegex(ValueError, 'authorized SRAM-tested'):
                installer.install(runtime_primary=True, packaged=True, expected_sha256='0' * 64,
                                  auto_rollback=False)
            detect.assert_not_called()

    def test_primary_missing_backup_prevents_write(self):
        with tempfile.TemporaryDirectory() as td:
            original = bytes.fromhex('d901ed96') + b'R' * (installer.FLASH_SIZE - 4)
            image = b'N' * 10000
            with mock.patch.object(installer, 'BUILD', Path(td)), \
                 mock.patch.object(installer, 'candidate', return_value=(image, 160)), \
                 mock.patch.object(installer, 'detect'), \
                 mock.patch.object(installer, 'backup', return_value=original), \
                 mock.patch.object(installer, 'program') as program:
                with self.assertRaises(OSError):
                    installer.install(expected_sha256=sha(image), auto_rollback=False)
                program.assert_not_called()

    def test_canonical_primary_failure_retains_backup_without_automatic_write(self):
        with tempfile.TemporaryDirectory() as td:
            original = bytes.fromhex('d901ed96') + b'R' * (installer.FLASH_SIZE - 4)
            image = b'N' * 10000
            def dump(path):
                path.write_bytes(original)
                return original
            with mock.patch.object(installer, 'BUILD', Path(td)), \
                 mock.patch.object(installer, 'candidate', return_value=(image, 160)), \
                 mock.patch.object(installer, 'detect'), \
                 mock.patch.object(installer, 'dump', side_effect=dump), \
                 mock.patch.object(installer, 'program') as program:
                with self.assertRaisesRegex(ValueError, 'no automatic rollback'):
                    installer.install(expected_sha256=sha(image), auto_rollback=False)
                program.assert_called_once()
                session = next(Path(td).glob('flash-install-*'))
                self.assertEqual(json.loads((session / 'manifest.json').read_text())['state'], 'RECOVERY_REQUIRED')
                self.assertEqual((session / 'flash-before-a.bin').read_bytes(), original)
                self.assertEqual((session / 'flash-before-b.bin').read_bytes(), original)

    def test_diagnostic_install_pinned_artifact_and_full_reference(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            artifact = root / 'diagnostic.zip'
            reference = root / 'original.bin'
            image = bytes.fromhex('d901ed96') + b'D' * 9996
            original = bytes.fromhex('d901ed96') + b'R' * (installer.FLASH_SIZE - 4)
            reference.write_bytes(original)
            wanted = installer.expected_flash(original, image)
            with zipfile.ZipFile(artifact, 'w') as archive:
                archive.writestr('top_ulx5m_gs_bootloader-STARTUP-DIAGNOSTIC.bit', image)
                archive.writestr('build.ok', json.dumps({
                    'seed': 160, 'profile': 'FWTF-RUNTIME-STARTUP-DIAG',
                    'sha256': sha(image),
                }))
            def dump(path, reference=None):
                value = wanted if path.name == 'flash-after.bin' else original
                if reference is not None:
                    self.assertEqual(value, reference)
                path.write_bytes(value)
                return value
            with mock.patch.multiple(
                    installer, DIAG_ARCHIVE_SHA256=sha(artifact.read_bytes()),
                    DIAG_IMAGE_SHA256=sha(image), DIAG_IMAGE_BYTES=len(image),
                    DIAG_ORIGINAL_SHA256=sha(original), BUILD=root), \
                    mock.patch.object(installer, 'detect') as detect, \
                    mock.patch.object(installer, 'dump', side_effect=dump), \
                    mock.patch.object(installer, 'program') as program:
                self.assertEqual(installer.diagnostic_candidate(artifact), (image, 160))
                args = ['diagnostic-install', '--artifact', str(artifact),
                        '--native-reference', str(reference), '--confirm']
                self.assertEqual(installer.main(args + ['INVALID']), 1)
                detect.assert_not_called()
                program.assert_not_called()
                reference.write_bytes(b'wrong')
                self.assertEqual(installer.main(args + [installer.CONFIRM_DIAGNOSTIC]), 1)
                detect.assert_not_called()
                program.assert_not_called()
                reference.write_bytes(original)
                self.assertEqual(installer.main(args + [installer.CONFIRM_DIAGNOSTIC]), 0)
                program.assert_called_once()
                payload = program.call_args.args[0]
                self.assertEqual(payload.read_bytes(), wanted[:installer.PRIMARY_SIZE])
                session = payload.parent
                self.assertEqual((session / 'flash-before-a.bin').read_bytes(), original)
                self.assertEqual((session / 'flash-before-b.bin').read_bytes(), original)
                self.assertEqual((session / 'flash-after.bin').read_bytes(), wanted)
                artifact.write_bytes(b'wrong')
                with self.assertRaisesRegex(ValueError, 'archive differs'):
                    installer.diagnostic_candidate(artifact)

    def test_guarded_installer_preflight_and_stale_stamp(self):
        with tempfile.TemporaryDirectory() as td:
            bit = Path(td) / 'primary.bit'
            stamp = Path(td) / 'build.ok'
            bit.write_bytes(b'Q' * 10000)
            stamp.write_text(json.dumps({'seed': 876, 'sha256': sha(bit.read_bytes()),
                                         'profile': 'FWTF'}), encoding='ascii')
            with mock.patch.object(installer, 'BIT', bit), \
                 mock.patch.object(installer, 'STAMP', stamp), \
                 mock.patch.object(installer.subprocess, 'run') as run:
                image, seed = installer.candidate()
                self.assertEqual((image, seed), (bit.read_bytes(), 876))
                self.assertIn('SEED=876', run.call_args.args[0])
                self.assertIn('DFU_FULL_IMAGE=1', run.call_args.args[0])
                bit.write_bytes(b'Z' * 10000)
                with self.assertRaisesRegex(ValueError, 'does not match'):
                    installer.candidate()
                self.assertEqual(run.call_count, 1)

    def test_installer_rejects_non_full_image_profile(self):
        with tempfile.TemporaryDirectory() as td:
            bit = Path(td) / 'primary.bit'
            stamp = Path(td) / 'build.ok'
            bit.write_bytes(b'Q' * 10000)
            for profile in (None, 'FWTN'):
                receipt = {'seed': 160, 'sha256': sha(bit.read_bytes())}
                if profile:
                    receipt['profile'] = profile
                stamp.write_text(json.dumps(receipt), encoding='ascii')
                with mock.patch.object(installer, 'BIT', bit), \
                     mock.patch.object(installer, 'STAMP', stamp), \
                     mock.patch.object(installer.subprocess, 'run') as run:
                    with self.assertRaisesRegex(ValueError, 'FWTF full-image'):
                        installer.candidate()
                    run.assert_not_called()

    def test_primary_stamp_has_explicit_build_profile(self):
        from ulx5m_bootloader import parser_main, qualify
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as td:
            bit, stamp = (Path(td) / name for name in ('primary.bit', 'build.ok'))
            bit.write_bytes(b'Q' * 10000)
            self.assertEqual(parser_main(['stamp', '--bit', str(bit), '--output',
                                          str(stamp), '--seed', '160',
                                          '--profile', 'FWTF']), 0)
            receipt = json.loads(stamp.read_text(encoding='ascii'))
            self.assertEqual(receipt['profile'], 'FWTF')
            args = SimpleNamespace(bit=bit, stamp=stamp, seed=160, profile='FWTN')
            with self.assertRaisesRegex(ValueError, 'stamp'):
                qualify(args)

    def test_jtag_flash_id_requires_correct_alignment(self):
        good = 'Read Flash JEDEC ID: 0x1f4216\nDetected: Renesas AT25QL321\n'
        old_good = ('Read Flash Detail:\nJedec ID          : 1f\n'
                    'memory type       : 42\nmemory capacity   : 16\n')
        for output in (good, old_good):
            installer.require_flash_id(output, 0)
        for output in ('Read Flash Detail:\nJedec ID          : 0f\n'
                       'memory type       : a1\nmemory capacity   : 0b\n',
                       'Read Flash Detail:\nJedec ID          : 8f\n'
                       'memory type       : a1\nmemory capacity   : 0b\n',
                       'Read Flash JEDEC ID: 0x0fa10b\n', ''):
            with self.assertRaises(ValueError) as caught:
                installer.require_flash_id(output, 0x20000)
            self.assertIn('possible one-bit receive shift', str(caught.exception))

    def test_jtag_dump_refuses_shifted_chunk(self):
        for bad_chunk in (0, 1):
            with self.subTest(bad_chunk=bad_chunk), tempfile.TemporaryDirectory() as td:
                path = Path(td) / 'backup.bin'
                reads = []
                def fake_jtag(*options, capture=False, log=None):
                    self.assertTrue(capture)
                    reads.append(options)
                    path.with_name(path.name + '.chunk').write_bytes(b'12345678')
                    if len(reads) - 1 == bad_chunk:
                        return ('Read Flash Detail:\nJedec ID          : 0f\n'
                                'memory type       : a1\nmemory capacity   : 0b\n')
                    return 'Read Flash JEDEC ID: 0x1f4216\n'
                with mock.patch.object(installer, 'FLASH_SIZE', 16), \
                     mock.patch.object(installer, 'FLASH_READ_CHUNK', 8), \
                     mock.patch.object(installer, 'jtag', side_effect=fake_jtag), \
                     mock.patch.object(installer, 'toolpath', return_value='fake'):
                    with self.assertRaises(ValueError) as caught:
                        installer.dump(path)
                self.assertIn('possible one-bit receive shift', str(caught.exception))
                self.assertEqual(len(reads), bad_chunk + 1)
                self.assertFalse(path.exists())
                self.assertFalse(path.with_name(path.name + '.partial').exists())

    def test_jtag_rejects_zero_exit_errors_and_incomplete_transfer(self):
        good = 'Read Flash JEDEC ID: 0x1f4216\nRead flash : 100.00%\nDone\n'
        for output in (good + 'Error: flash read failed\n',
                       good.replace('100.00%', '50.00%'),
                       good.replace('Done\n', '')):
            with self.subTest(output=output), tempfile.TemporaryDirectory() as td:
                log = Path(td) / 'jtag.log'
                result = subprocess.CompletedProcess(['fake'], 0, stdout=output)
                with mock.patch.object(installer, 'PROGRAMMER', Path(__file__)), \
                     mock.patch.object(installer.subprocess, 'run', return_value=result):
                    with self.assertRaises(ValueError):
                        installer.jtag('--dump-flash', capture=True, log=log)
                self.assertIn(output, log.read_text())
                self.assertIn('[EXIT] 0', log.read_text())
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / 'jtag.log'
            result = subprocess.CompletedProcess(['fake'], 0, stdout=good)
            with mock.patch.object(installer, 'PROGRAMMER', Path(__file__)), \
                 mock.patch.object(installer.subprocess, 'run', return_value=result):
                self.assertEqual(installer.jtag('--dump-flash', capture=True, log=log), good)
            self.assertIn(good, log.read_text())

    def test_jtag_rejects_conflicting_identity(self):
        good = 'Read Flash JEDEC ID: 0x1f4216\n'
        for extra in ('Read Flash JEDEC ID: 0x0fa10b\n',
                      'JEDEC ID: 0f\nMemory type: a1\nMemory capacity: 0b\n',
                      'Memory type: unknown\n'):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                installer.require_flash_id(good + extra, 0)

    def test_jtag_dump_rejects_stale_missing_or_wrong_chunk_immediately(self):
        for mode in ('stale', 'missing', 'short', 'wrong', 'success'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as td:
                path = Path(td) / 'backup.bin'
                chunk = path.with_name(path.name + '.chunk')
                path.write_bytes(b'old backup')
                chunk.write_bytes(b'12345678')
                reads = []
                def fake_jtag(*options, capture=False, log=None):
                    self.assertFalse(chunk.exists())
                    reads.append(options)
                    if mode not in ('stale', 'missing'):
                        chunk.write_bytes(b'bad' if mode == 'short' else
                                          b'87654321' if mode == 'wrong' else b'12345678')
                    return 'Read Flash JEDEC ID: 0x1f4216\n'
                with mock.patch.object(installer, 'FLASH_SIZE', 16), \
                     mock.patch.object(installer, 'FLASH_READ_CHUNK', 8), \
                     mock.patch.object(installer, 'jtag', side_effect=fake_jtag), \
                     mock.patch.object(installer, 'toolpath', return_value='fake'):
                    if mode == 'success':
                        self.assertEqual(installer.dump(path, reference=b'12345678' * 2), b'12345678' * 2)
                        self.assertEqual(len(reads), 2)
                    else:
                        with self.assertRaises(ValueError):
                            installer.dump(path, reference=b'12345678' * 2)
                        self.assertEqual(len(reads), 1)
                        self.assertFalse(path.exists())
                self.assertFalse(chunk.exists())
                self.assertFalse(path.with_name(path.name + '.partial').exists())

    def test_guarded_installer_rejects_identical_shifted_backups(self):
        with tempfile.TemporaryDirectory() as td:
            shifted = bytes.fromhex('6c80f6cb') + b'R' * (installer.FLASH_SIZE - 4)
            with mock.patch.object(installer, 'dump', return_value=shifted):
                with self.assertRaises(ValueError) as caught:
                    installer.backup(Path(td))
            self.assertIn('invalid GateMate sync', str(caught.exception))

    def test_guarded_installer_rollback_after_primary_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            original = bytes.fromhex('d901ed96') + b'R' * (installer.FLASH_SIZE - 4)
            image = b'N' * 10000
            flash = bytearray(original)
            with mock.patch.object(installer, 'BUILD', base), \
                 mock.patch.object(installer, 'candidate', return_value=(image, 123)), \
                 mock.patch.object(installer, 'detect'), \
                 mock.patch.object(installer, 'dump') as dump, \
                 mock.patch.object(installer, 'program') as program:
                def do_dump(path):
                    data = bytes(flash)
                    path.write_bytes(data)
                    return data
                def do_program(path):
                    payload = path.read_bytes()
                    flash[:installer.PRIMARY_SIZE] = payload
                    if path.name == 'primary-new.bin':
                        flash[200] ^= 1
                dump.side_effect = do_dump
                program.side_effect = do_program
                with self.assertRaisesRegex(ValueError, 'original flash was restored'):
                    installer.install()
                self.assertEqual(bytes(flash), original)
                self.assertEqual(program.call_count, 2)
                sessions = list(base.glob('flash-install-*'))
                self.assertEqual(len(sessions), 1)
                meta = json.loads((sessions[0] / 'manifest.json').read_text())
                self.assertEqual(meta['state'], 'ROLLED_BACK_FULL_CHIP_VERIFIED')

    def test_guarded_installer_verified_write_and_protected_region_stop(self):
        for damage_protected in (False, True):
            with self.subTest(damage_protected=damage_protected):
                with tempfile.TemporaryDirectory() as td:
                    base = Path(td)
                    original = bytes.fromhex('d901ed96') + b'R' * (installer.FLASH_SIZE - 4)
                    image = b'N' * 10000
                    flash = bytearray(original)
                    with mock.patch.object(installer, 'BUILD', base), \
                         mock.patch.object(installer, 'candidate', return_value=(image, 123)), \
                         mock.patch.object(installer, 'detect'), \
                         mock.patch.object(installer, 'dump') as dump, \
                         mock.patch.object(installer, 'program') as program:
                        def do_dump(path):
                            data = bytes(flash)
                            path.write_bytes(data)
                            return data
                        def do_program(path):
                            flash[:installer.PRIMARY_SIZE] = path.read_bytes()
                            if damage_protected:
                                flash[installer.PRIMARY_SIZE + 1] ^= 1
                        dump.side_effect = do_dump
                        program.side_effect = do_program
                        if damage_protected:
                            with self.assertRaisesRegex(RuntimeError, 'Protected region differs'):
                                installer.install()
                        else:
                            installer.install()
                        self.assertEqual(program.call_count, 1)
                        session = next(base.glob('flash-install-*'))
                        meta = json.loads((session / 'manifest.json').read_text())
                        self.assertEqual(meta['state'],
                                         'RECOVERY_REQUIRED_PROTECTED_REGION_CHANGED'
                                         if damage_protected else 'INSTALLED_FULL_CHIP_VERIFIED')
                        self.assertEqual(flash[:len(image)], image)
                        self.assertEqual(flash[installer.PRIMARY_SIZE - 1], 0xff)
                        self.assertEqual((session / 'flash-before-a.bin').read_bytes(), original)
                        self.assertEqual((session / 'flash-before-b.bin').read_bytes(), original)

    def test_factory_install_blank_or_existing_with_missing_secondary(self):
        blank = b'\xff' * installer.FLASH_SIZE
        valid = bytes.fromhex('d901ed96') + blank[4:]
        existing = valid[:installer.PRIMARY_SIZE] + b'R' * (installer.FLASH_SIZE - installer.PRIMARY_SIZE)
        for original in (blank, valid, existing):
            for inspect_only, failure in ((True, False), (False, False), (False, True)):
                with self.subTest(kind=installer.factory_flash_kind(original), inspect=inspect_only, failure=failure), tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    reference = root / 'native.bin'
                    reference.write_bytes(original)
                    image = b'N' * 10000
                    flash = bytearray(original)
                    def dump(path, reference=None):
                        path.write_bytes(flash)
                        return bytes(flash)
                    def program(path):
                        flash[:installer.PRIMARY_SIZE] = path.read_bytes()
                        if failure:
                            flash[200] ^= 1
                    with mock.patch.object(installer, 'BUILD', root), \
                         mock.patch.object(installer, 'packaged_image', return_value=image), \
                         mock.patch.object(installer, 'detect'), \
                         mock.patch.object(installer, 'dump', side_effect=dump), \
                         mock.patch.object(installer, 'program', side_effect=program) as write:
                        options = dict(runtime_primary=True, packaged=True, expected_sha256=sha(image),
                                       auto_rollback=False, native_reference=reference,
                                       native_sha256=sha(original), inspect_only=inspect_only)
                        if failure:
                            with self.assertRaisesRegex(ValueError, 'no automatic rollback'):
                                installer.install(**options)
                        else:
                            installer.install(**options)
                        self.assertEqual(write.call_count, 0 if inspect_only else 1)
                    session = next(root.glob('flash-install-*'))
                    retained, record = installer.load_backups(session)
                    self.assertEqual(retained, original)
                    self.assertEqual(record['initial_flash'], installer.factory_flash_kind(original))
                    self.assertEqual(record['state'], 'BACKED_UP_NOT_WRITTEN' if inspect_only else
                                     'RECOVERY_REQUIRED' if failure else 'INSTALLED_FULL_CHIP_VERIFIED')
                    self.assertEqual(flash[installer.PRIMARY_SIZE:], original[installer.PRIMARY_SIZE:])
                    (session / 'flash-before-native.bin').write_bytes(b'corrupt')
                    with self.assertRaisesRegex(ValueError, 'independent native SPI'):
                        installer.load_backups(session)

    def test_factory_rejects_false_blank_and_unrecognized_flash(self):
        blank = b'\xff' * installer.FLASH_SIZE
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            reference = root / 'native.bin'
            reference.write_bytes(blank)
            image = b'N' * 10000
            # Two identical all-FF JTAG reads alone are insufficient.
            wrong = bytes.fromhex('d901ed96') + blank[4:]
            with mock.patch.object(installer, 'BUILD', root), \
                 mock.patch.object(installer, 'packaged_image', return_value=image), \
                 mock.patch.object(installer, 'detect'), \
                 mock.patch.object(installer, 'dump', return_value=wrong), \
                 mock.patch.object(installer, 'program') as write:
                with self.assertRaisesRegex(ValueError, 'differ from independent native SPI'):
                    installer.install(runtime_primary=True, packaged=True, expected_sha256=sha(image),
                                      auto_rollback=False, native_reference=reference, native_sha256=sha(blank))
                with self.assertRaisesRegex(ValueError, 'SHA256 mismatch'):
                    installer.install(runtime_primary=True, packaged=True, expected_sha256=sha(image),
                                      auto_rollback=False, native_reference=reference, native_sha256='0' * 64)
                write.assert_not_called()
            with self.assertRaisesRegex(ValueError, 'unrecognized primary'):
                installer.factory_flash_kind(blank[:-1] + b'R')

    def test_firmware_does_not_compete_for_configuration_flash(self):
        firmware = (ROOT / 'fw/ulx5m_bootloader.c').read_text(encoding='ascii')
        self.assertIn('Autonomous 25 MHz CC_CFG_CTRL owns', firmware)
        self.assertIn('MISC_LEDS = 1u;', firmware)
        self.assertNotIn('ulx5m_spi_active_boot_run', firmware)
        self.assertNotIn('ulx5m_normal_boot_run', firmware)
        self.assertNotIn('CFG_REBOOT_EXEC', firmware)



class FullImageHostOffline(unittest.TestCase):
    @staticmethod
    def valid_secondary():
        from cfgcmd_codec import CMD_CHG_STATUS
        import ulx5m_dfu_update as updater
        prefix = bytes.fromhex('d901ed96104dd6')
        image = prefix + bytes(256 - len(prefix) - 18) + packet(CMD_CHG_STATUS, bytes(12))
        updater.check_image(image)
        return image

    def test_secondary_preflight_and_primary_rejection(self):
        import ulx5m_dfu_update as updater
        image = self.valid_secondary()
        self.assertEqual(updater.check_image(image), updater.zlib.crc32(image))
        with self.assertRaisesRegex(ValueError, 'synchronization'):
            updater.check_image(b'X' + image[1:])
        with self.assertRaisesRegex(ValueError, '256'):
            updater.check_image(image[:255])
        with self.assertRaisesRegex(ValueError, 'secondary'):
            updater.check_image(image[:-18] + bytes(8) +
                                packet(CMD_JUMP, updater.START.to_bytes(4, 'little')))
        with self.assertRaisesRegex(ValueError, 'Truncated'):
            updater.check_image(image + b'\x01')
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / 'secondary.bit'
            file.write_bytes(image)
            self.assertEqual(updater.main(['--image', str(file)]), 0)
            self.assertEqual(updater.main(['--image', str(file), '--execute']), 1)
            from contextlib import redirect_stderr
            from io import StringIO
            with mock.patch.dict('sys.modules', {'usb': None, 'usb.core': None}):
                # Reject unapproved/mismatched images before touching USB.
                for argv, reason in (
                    (['--image', str(file), '--execute', '--confirm', updater.CONFIRM],
                     'matching --expected-sha256'),
                    (['--image', str(file), '--execute', '--confirm', updater.CONFIRM,
                      '--expected-sha256', '0' * 64], 'matching --expected-sha256'),
                    (['--image', str(file), '--execute', '--confirm', updater.CONFIRM,
                      '--expected-sha256', updater.hashlib.sha256(image).hexdigest()],
                     'pyusb and a working libusb backend are required'),
                ):
                    errors = StringIO()
                    with redirect_stderr(errors):
                        self.assertEqual(updater.main(argv), 1)
                    self.assertIn(reason, errors.getvalue())

    def test_read_only_probe_and_mismatch(self):
        import struct
        import ulx5m_dfu_update as updater
        image = self.valid_secondary()

        class ReadOnlyDevice:
            def __init__(self, profile=b'FWTN', corrupt=False):
                self.profile = profile
                self.corrupt = corrupt
                self.requests = []

            def ctrl_transfer(self, direction, command, value, index, data, timeout=0):
                # Any OUT request (including ARM/FINISH) fails the test.
                self.requests.append((direction, command))
                if direction != 0xc0:
                    raise AssertionError('probe attempted an OUT request')
                if command == 0x5d:
                    return self.profile + struct.pack('<5I', 0, 0, 0, 0, 0)
                if command == 0x5a:
                    return b'A251\x1f\x42\x16\x00'
                if command == 0x5b:
                    offset = ((index << 16) | value) - updater.START
                    result = bytearray(image[offset:offset + data])
                    if self.corrupt and offset == 0:
                        result[0] ^= 1
                    return result
                raise AssertionError('unexpected probe request')

        for profile in (b'FWTN', b'FWTF'):
            device = ReadOnlyDevice(profile)
            self.assertEqual(updater.probe(device, image),
                             updater.hashlib.sha256(image).hexdigest())
            self.assertTrue(all(direction == 0xc0 for direction, _ in device.requests))
        with self.assertRaisesRegex(ValueError, 'unexpected DFU writer profile'):
            updater.probe(ReadOnlyDevice(b'FWT1'), image)
        with self.assertRaisesRegex(ValueError, 'readback mismatch'):
            updater.probe(ReadOnlyDevice(corrupt=True), image)

    def test_vendor_transport_and_independent_readback(self):
        import struct
        import ulx5m_dfu_update as updater
        image = self.valid_secondary()

        class MockDevice:
            def __init__(self):
                self.phase = 0
                self.received = bytearray()
                self.expected_crc = 0
                self.image_length = 0
                self.corrupted = False
                self.verify_polls = 0
                self.verify_error = False
                self.block_busy = False
                self.busy_polls = 0

            def ctrl_transfer(self, direction, command, value, index, data, timeout=0):
                if (direction, command) == (0xc0, 0x5d):
                    if self.phase == 4:
                        self.verify_polls += 1
                        if self.verify_polls >= 3:
                            self.phase = 3 if self.verify_error else 2
                    return b'FWTF' + struct.pack('<5I', self.phase,
                                                  self.image_length, self.expected_crc,
                                                  len(self.received),
                                                  5 if self.phase == 3 else 0)
                if (direction, command) == (0xc0, 0x5a):
                    return b'A251\x1f\x42\x16\x00'
                if (direction, command) == (0x40, 0x5c):
                    assert (value, index) == (1, 0x2000)
                    assert bytes(data[:4]) == b'U5WF'
                    self.image_length, self.expected_crc, token = struct.unpack('<3I', data[4:])
                    assert token == updater.TOKEN
                    self.phase = 1
                    return len(data)
                if (direction, command) == (0x21, 1):
                    assert self.phase == 1 and value == len(self.received) // 64
                    self.received.extend(data)
                    self.block_busy = True
                    return len(data)
                if (direction, command) == (0xa1, 3):
                    if self.block_busy:
                        self.block_busy = False
                        self.busy_polls += 1
                        return bytes((0, 1, 0, 0, 4, 0))
                    return bytes((0, 0, 0, 0, 5, 0))
                if (direction, command) == (0x40, 0x5e):
                    assert (value, index) == (0x5afe, 0x2026)
                    assert len(self.received) == self.image_length
                    assert updater.zlib.crc32(self.received) == self.expected_crc
                    self.phase = 4
                    return 0
                if (direction, command) == (0xc0, 0x5b):
                    assert self.phase == 2
                    offset = ((index << 16) | value) - updater.START
                    result = bytearray(self.received[offset:offset + data])
                    if self.corrupted and offset == 0:
                        result[0] ^= 1
                    return result
                raise AssertionError('unexpected request %s' % ((direction, command),))

        ok = MockDevice()
        self.assertEqual(updater.update(ok, image),
                         updater.hashlib.sha256(image).hexdigest())
        self.assertGreaterEqual(ok.verify_polls, 3)
        self.assertGreater(ok.busy_polls, 0)
        failed = MockDevice()
        failed.verify_error = True
        with self.assertRaisesRegex(ValueError, 'verification failed'):
            updater.update(failed, image)
        bad = MockDevice()
        bad.corrupted = True
        with self.assertRaisesRegex(ValueError, 'readback mismatch'):
            updater.update(bad, image)


class NativeSecondaryOffline(unittest.TestCase):
    def test_native_led_source_and_independent_build_target(self):
        mk = (ROOT / 'Makefile.ulx5m-gs').read_text(encoding='ascii')
        rtl = (ROOT / 'rtl/top_ulx5m_gs_secondary.v').read_text(encoding='ascii')
        ccf = (ROOT / 'data/ulx5m-gs-native-secondary.ccf').read_text(encoding='ascii')
        self.assertIn('native-secondary-build:', mk)
        self.assertIn('native-secondary-qualify:', mk)
        self.assertIn('$(GMPACK) $(abspath $(NATIVE_IMPL)) $(abspath $(NATIVE_BIT))', mk)
        self.assertNotIn('openFPGALoader', mk)
        self.assertIn('position <= (position == 6) ? 0', rtl)
        self.assertIn('assign led_n = {7\'b0000001 << position, heartbeat}', rtl)
        self.assertEqual(ccf.count('Pin_out "led_n['), 8)
        self.assertIn('Pin_in  "clk25"', ccf)

    def test_native_qualifier_rejects_stale_and_wrong_pins(self):
        from types import SimpleNamespace
        from ulx5m_bootloader import qualify_native
        image = FullImageHostOffline.valid_secondary()
        pins = ('IO_SB_A0', 'IO_SB_B0', 'IO_SB_A1', 'IO_SB_B1',
                'IO_SB_B2', 'IO_SB_A2', 'IO_SB_B3', 'IO_SB_A3')
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bit, manifest, stamp, netlist, log = (p / n for n in (
                'native.bit', 'source.sha256', 'stamp.json', 'route.json', 'pnr.log'))
            bit.write_bytes(image)
            manifest.write_text(fingerprint(['rtl/top_ulx5m_gs_secondary.v']), encoding='ascii')
            stamp.write_text(json.dumps({'sha256': sha(image), 'seed': 160}), encoding='ascii')
            netlist.write_text(json.dumps({'modules': {'top_ulx5m_gs_secondary': {
                'ports': {'clk25': {'direction': 'input', 'bits': [1]},
                          'led_n': {'direction': 'output', 'bits': list(range(2, 10))}},
                'cells': {}}}}), encoding='ascii')
            native_pins = {}
            for i, pad in enumerate(pins):
                # Real nextpnr GateMate logs use led_n_7..led_n, not [7]..[0].
                signal = 'led_n' if i == 0 else 'led_n_%d' % i
                native_pins['$iopadmap$top_ulx5m_gs_secondary.%s' % signal] = pad
            placement = ((NATIVE_CLOCK, 20.0, CFG_MHZ),)
            routed = ((NATIVE_CLOCK, 40.0, CFG_MHZ),)
            valid_log = timing_log(routed, native_pins, placement=placement)
            log.write_text(valid_log, encoding='ascii')
            args = SimpleNamespace(bit=bit, source_sha=manifest, stamp=stamp,
                                   json=netlist, pnr_log=log, seed=160,
                                   inputs=['rtl/top_ulx5m_gs_secondary.v'])
            qualify_native(args)
            log.write_text(timing_log(placement, native_pins, placement=routed), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'native routed timing failed'):
                qualify_native(args)
            log.write_text(valid_log, encoding='ascii')
            args.seed = 161
            with self.assertRaisesRegex(ValueError, 'stamp'):
                qualify_native(args)
            args.seed = 160
            wrong_pins = dict(native_pins)
            wrong_pins['$iopadmap$top_ulx5m_gs_secondary.led_n'] = pins[1]
            log.write_text(timing_log(routed, wrong_pins, placement=placement), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'pin changed'):
                qualify_native(args)
            log.write_text(valid_log, encoding='ascii')
            manifest.write_text('0' * 64 + '  rtl/top_ulx5m_gs_secondary.v\n', encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'source/firmware/constraint'):
                qualify_native(args)


if __name__ == '__main__':
    unittest.main(verbosity=2)
