#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Guarded ULX5M-GS bootloader and runtime installation.

Packaged images by default; --from-build selects qualified local outputs.
Default preflight is offline. No flash writes without separate authorization.
"""

import argparse
import hashlib
import importlib.util
from functools import partial
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
BOOT = ROOT / 'bootloader-serv'
BUILD = BOOT / 'build-ulx5m-gs'
BUILD_PRIMARY = BUILD / 'bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit'
BUILD_SECONDARY = BUILD / 'runtime-secondary/top_ulx5m_gs_runtime_secondary-SOURCE-CANDIDATE.bit'
PACKAGE_PRIMARY = ROOT / 'bin/fpga_ulx5m_gs_bootloader.bit'
PACKAGE_SECONDARY = ROOT / 'bin/fpga_ulx5m_gs_runtime.bit'
PRIMARY = PACKAGE_PRIMARY
SECONDARY = PACKAGE_SECONDARY
FROM_BUILD = False
WRITE_POSSIBLE = False
PRIMARY_CONFIRM = 'I_AUTHORIZE_ULX5M_RUNTIME_PRIMARY_512K_WITH_VERIFIED_ROLLBACK'
SECONDARY_CONFIRM = 'REPLACE-SECONDARY-0x201000'
BOOTSTRAP_CONFIRM = 'WRITE-BLANK-ULX5M-PRIMARY-512K'

# Only these existing host utilities can be delegated to Windows Python.
USB_HELPERS = ('ulx5m_runtime.py', 'ulx5m_dfu_update.py')


def is_wsl():
    release = Path('/proc/sys/kernel/osrelease')
    return release.is_file() and 'microsoft' in release.read_text(encoding='ascii').lower()


def run(*args):
    command = [str(arg) for arg in args]
    print('[RUN]', subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, cwd=BOOT, check=True)


def winpath(path):
    return subprocess.check_output(['wslpath', '-w', str(path.resolve())], text=True).strip()


def windows_usb(script=None, *args):
    # Keep the DLL directory handle alive throughout the delegated USB call.
    # The tests directory must be importable when using runpy rather than -c.
    bin_dir = ROOT / 'bin'
    if not (bin_dir / 'libusb-1.0.dll').is_file():
        raise ValueError('Missing repository bin/libusb-1.0.dll')
    os.environ['PATH'] = str(bin_dir) + os.pathsep + os.environ.get('PATH', '')
    with os.add_dll_directory(str(bin_dir)):
        import usb.backend.libusb1
        if usb.backend.libusb1.get_backend(
                find_library=lambda _: str(bin_dir / 'libusb-1.0.dll')) is None:
            raise ValueError('No Windows libusb backend; check repository DLL and PyUSB.')
        if script:
            if script not in USB_HELPERS:
                raise ValueError('Unknown USB helper')
            path = BOOT / 'tests' / script
            sys.path.insert(0, str(path.parent))
            sys.argv = [str(path), *(str(arg) for arg in args)]
            runpy.run_path(str(path), run_name='__main__')


def usb_command(script=None, *args):
    if is_wsl():
        launcher = shutil.which('py.exe')
        if launcher is None:
            raise ValueError('Windows py.exe not found on WSL PATH; install native Windows Python.')
        # Invoke this same file rather than forwarding a multi-line -c command
        # through WSL/Windows quoting. Never require USB passthrough to WSL.
        command = [launcher, '-3', winpath(Path(__file__)), '_windows-usb']
        if script:
            command += [script, *(winpath(arg) if isinstance(arg, Path) else arg for arg in args)]
        run(*command)
    elif sys.platform == 'win32':
        command = [sys.executable, Path(__file__).resolve(), '_windows-usb']
        if script:
            command += [script, *args]
        run(*command)
    elif script:
        run(sys.executable, BOOT / 'tests' / script, *args)
    else:
        run(sys.executable, '-c', 'import usb.backend.libusb1, sys; '
            'sys.exit(0) if usb.backend.libusb1.get_backend() else sys.exit(1)')


def helper(script, *args):
    run(sys.executable, BOOT / 'tests' / script, *args)


def make(target, seed, primary=False):
    args = ['make', '-f', 'Makefile.ulx5m-gs', target, 'SEED=%d' % seed]
    if primary:
        args += ['DFU_FULL_IMAGE=1', 'RUNTIME_WINDOW=1']
    run(*args)


def seed_from_receipt(image):
    receipt = json.loads((image.parent / 'build.ok').read_text(encoding='ascii'))
    seed = receipt['seed']
    if type(seed) is not int or seed < 0:
        raise ValueError('Invalid seed in receipt for ' + str(image))
    return seed


def image_digest(image):
    return hashlib.sha256(image.read_bytes()).hexdigest()


def primary_options():
    return () if FROM_BUILD else ('--packaged',)


def qualify_primary():
    digest = image_digest(PRIMARY)
    helper('ulx5m_flash_install.py', 'preflight', '--runtime-primary', *primary_options())
    if image_digest(PRIMARY) != digest:
        raise ValueError('Primary image changed during qualification')
    return digest


def qualify_secondary():
    digest = image_digest(SECONDARY)
    if FROM_BUILD:
        make('runtime-secondary-qualify', seed_from_receipt(SECONDARY))
    else:
        sys.path.insert(0, str(BOOT / 'tests'))
        from ulx5m_flash_install import packaged_image
        if hashlib.sha256(packaged_image('secondary')).hexdigest() != digest:
            raise ValueError('Secondary image differs from trusted package')
    helper('ulx5m_dfu_update.py', '--runtime-image', '--image', SECONDARY)
    if image_digest(SECONDARY) != digest:
        raise ValueError('Secondary image changed during qualification')
    return digest


def preflight():
    qualify_primary()
    qualify_secondary()
    print('[PASS] Both images qualified offline; no hardware accessed.')


def build(seed):
    run('bash', ROOT / 'scripts/check-ulx5m-oss-cad-suite.sh')
    make('build', seed, primary=True)
    make('runtime-secondary-build', seed)
    preflight()


def prompt(message, token):
    # Require interactive, separate authorization; EOF or a wrong answer stops.
    if not sys.stdin.isatty():
        raise ValueError('Hardware stages require an interactive terminal.')
    print('\n' + message, flush=True)
    answer = input('Type %s to continue: ' % token).strip()
    # Readiness is case-insensitive; flash-write authorization remains exact.
    if (answer.upper() if token == 'READY' else answer) != token:
        raise ValueError('Cancelled; no further operations performed.')


def claim():
    usb_command('ulx5m_runtime.py', 'claim-dfu')


def detect_with_retry(detect):
    # Retry only the read-only IDCODE check; never retry SRAM or flash writes.
    # A missing tool or invalid tool version is not a transient JTAG failure.
    while True:
        for attempt in range(1, 4):
            print('[CHECK] JTAG detection %d/3' % attempt, flush=True)
            try:
                detect()
                return
            except subprocess.CalledProcessError as exc:
                for output in (exc.stdout, exc.stderr):
                    if output:
                        print(output, end='' if output.endswith('\n') else '\n', flush=True)
                print('[WARN]', exc, flush=True)
            except ValueError as exc:
                if 'incorrect/missing GateMate JTAG IDCODE' not in str(exc):
                    raise
                print('[WARN]', exc, flush=True)
            if attempt < 3:
                time.sleep(2)
        prompt('JTAG detection failed. Check Tigard USB and power-cycle both boards.\n'
               'SW1 ON/ON; power ULX5M then Tigard, without pressing BTN2.\n'
               'Type READY to retry detection, or press Enter to cancel.', 'READY')


def test_primary():
    digest = qualify_primary()
    usb_command()
    prompt('Power off both boards; set SW1 ON/ON. Power ULX5M then Tigard.\n'
           'Do not press BTN2 yet.', 'READY')
    # Reuse the guarded installer's JTAG ID check and path conversion. SRAM only.
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import detect, jtag, toolpath
    detect_with_retry(detect)
    # A pre-existing USB primary is not proof of a successful SRAM load.
    usb_command('ulx5m_runtime.py', 'require-no-device')
    prompt('Hold BTN2 BEFORE starting the SRAM load and keep holding until it finishes.', 'READY')
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after qualification')
    BUILD.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='factory-sram-', dir=BUILD))
    log = directory / 'jtag.log'
    print('[LOG] SRAM programmer output:', log, flush=True)
    jtag('-m', toolpath(PRIMARY), log=log)
    print('[CHECK] JTAG transfer complete; FPGA execution is not yet verified.', flush=True)
    prompt('Keep BTN2 held until D4 lights and D7 blinks, then release BTN2.\n'
           'If the user LEDs remain dark or D7 does not blink, press Enter to abort.\n'
           'Do not confirm based on the configuration LEDs or programmer Done alone.\n'
           'Keep both boards powered and native USB connected.', 'PRIMARY-RUNNING')
    claim()
    print('[CHECK] Verify DFU remains available beyond the startup window.', flush=True)
    time.sleep(15)
    claim()
    print('[PASS] SRAM primary USB claim and hold verified; no flash written.')
    print('[PASS] SRAM-tested primary SHA256:', digest)
    return digest


def probe_flash(jtag, toolpath, require_flash_id, native_sample=None):
    # Use the same 1 MHz path as the guarded installer. An IDCODE alone does
    # not establish SPI receive alignment; reject shifted or differing reads.
    BUILD.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jtag-probe-', dir=BUILD) as directory:
        sample = Path(directory) / 'sample.bin'
        reference = None
        for attempt in range(1, 7):
            if sample.exists():
                sample.unlink()
            print('[CHECK] Read-only flash sample %d/6' % attempt, flush=True)
            output = jtag('--dump-flash', '--file-size', '4096', '-o', '0',
                          toolpath(sample), capture=True)
            require_flash_id(output, 0)
            data = sample.read_bytes()
            if len(data) != 4096 or (native_sample is None and data[:4] != bytes.fromhex('d901ed96')):
                raise ValueError('Invalid flash sample length or GateMate sync; no flash written')
            if native_sample is not None and data != native_sample:
                raise ValueError('JTAG sample differs from native SPI sample; no flash written')
            if reference is not None and data != reference:
                raise ValueError('Repeated flash samples differ; no flash written')
            reference = data
        print('[PASS] Six identical 4096-byte flash reads; SHA256:',
              hashlib.sha256(reference).hexdigest(), flush=True)


def test_jtag_flash(native_sample=None):
    prompt('Power off both boards completely; confirm SW1 is ON/ON.\n'
           'Power ULX5M then Tigard, WITHOUT pressing BTN2.\n'
           'Keep Tigard connected. User LEDs may remain dark; this stage only reads flash.', 'READY')
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import detect, jtag, toolpath, require_flash_id
    detect_with_retry(detect)
    BUILD.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='factory-jtag-probe-', dir=BUILD))
    log = directory / 'jtag.log'
    print('[LOG] JTAG sample programmer output:', log, flush=True)
    probe_flash(partial(jtag, log=log), toolpath, require_flash_id, native_sample)


def native_snapshot(directory, name):
    output = directory / name
    if output.exists():
        raise ValueError('Refusing existing native SPI snapshot: ' + str(output))
    run(sys.executable, ROOT / 'scripts/ulx5m-usb-maintenance.py',
        'factory-read', '--output', output)
    data = output.read_bytes()
    if len(data) != 0x400000:
        raise ValueError('Incomplete independent native SPI flash read')
    return output, data


def install_tested_primary(digest, inspect_only=False):
    global WRITE_POSSIBLE
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after SRAM test; retest before writing')
    # Read the flash through the SRAM-loaded primary before resetting it for
    # JTAG. All-FF alone cannot establish correct JTAG receive alignment.
    BUILD.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='factory-native-', dir=BUILD))
    print('[RECOVERY] Native SPI reference:', directory, flush=True)
    native_path, native = native_snapshot(directory, 'flash-before-native.bin')
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import factory_flash_kind
    print('[CHECK] Initial flash:', factory_flash_kind(native), flush=True)
    # Cold JTAG access and correct SPI alignment are distinct checks. Perform
    # both before requesting authorization, then let the guarded installer
    # independently check all 4 MiB twice before any persistent write.
    test_jtag_flash(native[:4096])
    reference_args = ('--native-reference', native_path, '--native-sha256',
                      hashlib.sha256(native).hexdigest())
    if inspect_only:
        helper('ulx5m_flash_install.py', 'install', '--runtime-primary', *primary_options(),
               '--expected-sha256', digest, '--no-auto-rollback', *reference_args,
               '--inspect-only', '--confirm', 'READ-ONLY')
        return
    prompt('Keep both boards powered; do not change SW1 or press BTN2.\n'
           'The guarded installer will check JTAG, retain two 4 MiB backups,\n'
           'replace only the 512 KiB primary, and verify all flash.\n'
           'Retain its recovery session. Do not disconnect power during writes.\n'
           'Tested primary SHA256: ' + digest, PRIMARY_CONFIRM)
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after SRAM test; retest before writing')
    WRITE_POSSIBLE = True
    helper('ulx5m_flash_install.py', 'install', '--runtime-primary', *primary_options(),
           '--expected-sha256', digest, '--no-auto-rollback', *reference_args, '--confirm', PRIMARY_CONFIRM)
    print('[PASS] Primary installer completed; retain its recovery directory.')


def install_primary():
    install_tested_primary(test_primary())


def test_factory_flash():
    install_tested_primary(test_primary(), inspect_only=True)


def resume_primary(digest):
    # Repeat the volatile test so the independent native SPI snapshot is
    # obtained from the tested image on this board, not a stale USB session.
    if qualify_primary() != digest:
        raise ValueError('Primary image changed since previous SRAM test')
    if test_primary() != digest:
        raise ValueError('Primary image changed during repeated SRAM test')
    install_tested_primary(digest)


def bootstrap_blank():
    global WRITE_POSSIBLE
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import (PRIMARY_SIZE, detect, dump, expected_flash,
                                      factory_flash_kind, packaged_image, program)

    image = packaged_image('primary')
    digest = hashlib.sha256(image).hexdigest()
    prompt('Connect only the designated already-erased ULX5M. Do not erase a provisioned board.\n'
           'Set SW1 ON/ON before power-up; '
           'keep this same board connected until the command finishes.', 'READY')
    detect()
    BUILD.mkdir(parents=True, exist_ok=True)
    session = Path(tempfile.mkdtemp(prefix='factory-bootstrap-', dir=BUILD))
    print('[RECOVERY] Bootstrap session:', session, flush=True)
    backup = session / 'flash-before.bin'
    check = session / 'flash-before-confirmed.bin'
    original = dump(backup, require_geometry=True)
    if factory_flash_kind(original) != 'ERASED':
        raise ValueError('Flash is not entirely erased; use the existing maintenance routes')
    if dump(check, require_geometry=True) != original:
        raise ValueError('The two blank-board reads differ')
    expected = expected_flash(original, image, factory=True)
    payload = session / 'primary-new.bin'
    payload.write_bytes(expected[:PRIMARY_SIZE])
    print('[BACKUP] Blank 4 MiB SHA256:', hashlib.sha256(original).hexdigest(), flush=True)
    prompt('Program packaged primary SHA256 ' + digest + ' on the same blank board.\n'
           'Only 0x000000–0x07FFFF may change. Keep board and Tigard powered and connected.',
           BOOTSTRAP_CONFIRM)
    if (packaged_image('primary') != image or backup.read_bytes() != original or
            check.read_bytes() != original or payload.read_bytes() != expected[:PRIMARY_SIZE]):
        raise ValueError('Primary or retained bootstrap evidence changed after authorization')
    WRITE_POSSIBLE = True
    program(payload)
    after = dump(session / 'flash-after-jtag.bin', reference=expected, require_geometry=True)
    if after != expected:
        raise ValueError('Complete JTAG bootstrap readback differs; keep the recovery session')
    print('[PASS] Primary-only JTAG readback matches all 4 MiB. Independent USB verification pending.')
    print('[NEXT] finish-bootstrap --bootstrap-session', session, flush=True)


def finish_bootstrap(session, verify_only=False, already_running=False):
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import expected_flash, factory_flash_kind, packaged_image

    session = session.resolve()
    if session.parent != BUILD.resolve() or not session.name.startswith('factory-bootstrap-'):
        raise ValueError('Expected a factory-bootstrap session directly under build-ulx5m-gs')
    original = (session / 'flash-before.bin').read_bytes()
    if (factory_flash_kind(original) != 'ERASED' or
            (session / 'flash-before-confirmed.bin').read_bytes() != original):
        raise ValueError('Bootstrap session does not contain two matching blank backups')
    expected = expected_flash(original, packaged_image('primary'), factory=True)
    if (session / 'flash-after-jtag.bin').read_bytes() != expected:
        raise ValueError('Bootstrap session has no matching full JTAG readback')
    if already_running:
        continue_secondary(expected, verify_only=verify_only)
    else:
        install_secondary(expected_before=expected, verify_only=verify_only)


def verify_secondary_flash(before, after, image):
    # The firmware erases only sectors touched by the image. The remainder
    # of the last sector must be erased; all other bytes must be unchanged.
    start = 0x201000
    end = start + ((len(image) + 4095) // 4096) * 4096
    expected = before[:start] + image.ljust(end - start, b'\xff') + before[end:]
    if len(before) != 0x400000 or len(after) != 0x400000 or end > 0x400000 or after != expected:
        raise ValueError('Secondary full-chip verification mismatch; retain recovery files')


def maintenance_module():
    path = ROOT / 'scripts/ulx5m-usb-maintenance.py'
    spec = importlib.util.spec_from_file_location('ulx5m_usb_maintenance', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def continue_secondary(expected_before, *, verify_only=False):
    """Continue a verified blank bootstrap on one native USB handle."""
    global WRITE_POSSIBLE
    from ulx5m_dfu_update import update
    from ulx5m_runtime import control_transfer

    digest = None if verify_only else qualify_secondary()
    if not verify_only:
        image = SECONDARY.read_bytes()
        if hashlib.sha256(image).hexdigest() != digest:
            raise ValueError('Secondary image changed after qualification')
    maintenance = maintenance_module()
    prompt('Keep the already-running primary powered in DFU mode (SW1 OFF/OFF). No write authorized yet.'
           '\nLeave Tigard disconnected. Do not reset or reconnect the board.', 'READY')
    BUILD.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='factory-secondary-', dir=BUILD))
    print('[RECOVERY] Secondary flash reference:', directory, flush=True)
    before_path = directory / 'flash-before-secondary.bin'
    with maintenance.native_device() as device:
        # The backup, authorization, programming and postverify use the same
        # handle. Any failure stops this invocation; never rediscover or retry.
        before = maintenance.factory_read(device, before_path,
                                          require_idle=not verify_only)
        if before != expected_before:
            raise ValueError('Native USB full-chip read differs from expected primary-only bootstrap')
        print('[PASS] Flash-booted primary and untouched tail verified independently over native USB.')
        if verify_only:
            return
        prompt('Replace secondary at 0x201000 (not atomic). SHA256: ' + digest + '\n'
               'Keep power connected; on failure recover with BTN2, not normal boot.', SECONDARY_CONFIRM)
        if image_digest(SECONDARY) != digest or before_path.read_bytes() != before:
            raise ValueError('Secondary image or retained native backup changed after authorization')
        # Recheck state on the existing claim; do not reconfigure or reclaim.
        state = bytes(control_transfer(device, 0xa1, 5, 0, 0, 1, timeout=1000))
        if state != bytes([2]):
            raise ValueError('Primary no longer in dfuIDLE after authorization')
        WRITE_POSSIBLE = True
        update(device, image, progress=print, runtime_image=True)
        after = maintenance.read_flash(device, 0, maintenance.FLASH_SIZE,
                                       lambda done, total: print('[NATIVE READ] %d/%d bytes' %
                                                                 (done, total), flush=True),
                                       retry=False)
        maintenance.save_file(directory / 'flash-after-secondary.bin', after)
        verify_secondary_flash(before, after, image)
        print('[PASS] Secondary and entire 4 MiB flash verified; bytes outside touched sectors unchanged.')


def install_secondary(*, expected_before=None, verify_only=False):
    global WRITE_POSSIBLE
    digest = None if verify_only else qualify_secondary()
    usb_command()
    prompt('Power off both boards; set SW1 OFF/OFF. Leave Tigard off.\n'
           'Hold BTN2 before powering ULX5M, release after D4 lights.\n'
           'Connect native USB and keep the board powered.', 'READY')
    claim()
    if not verify_only:
        if image_digest(SECONDARY) != digest:
            raise ValueError('Secondary image changed after qualification')
        image = SECONDARY.read_bytes()
        if hashlib.sha256(image).hexdigest() != digest:
            raise ValueError('Secondary image changed before native SPI backup')
    BUILD.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='factory-secondary-', dir=BUILD))
    print('[RECOVERY] Secondary flash reference:', directory, flush=True)
    _, before = native_snapshot(directory, 'flash-before-secondary.bin')
    if expected_before is not None:
        if before != expected_before:
            raise ValueError('Native USB full-chip read differs from expected primary-only bootstrap')
        print('[PASS] Flash-booted primary and untouched tail verified independently over native USB.')
    if verify_only:
        return
    prompt('Replace secondary at 0x201000 (not atomic). SHA256: ' + digest + '\n'
           'Keep power connected; on failure recover with BTN2, not normal boot.', SECONDARY_CONFIRM)
    # The updater independently checks this hash, firmware profile and JEDEC.
    if image_digest(SECONDARY) != digest:
        raise ValueError('Secondary image changed after authorization')
    WRITE_POSSIBLE = True
    usb_command('ulx5m_dfu_update.py', '--runtime-image', '--image', SECONDARY,
                '--expected-sha256', digest, '--confirm', SECONDARY_CONFIRM, '--execute')
    _, after = native_snapshot(directory, 'flash-after-secondary.bin')
    verify_secondary_flash(before, after, image)
    print('[PASS] Secondary and entire 4 MiB flash verified; bytes outside touched sectors unchanged.')


def test_return():
    usb_command()
    prompt('With SW1 OFF/OFF, power-cycle ULX5M WITHOUT holding BTN2.\n'
           'Wait for the walking LEDs and runtime USB enumeration (after the boot window).', 'READY')
    usb_command('ulx5m_runtime.py', 'enter-dfu')
    time.sleep(20)
    claim()
    print('[PASS] USB-only return to primary DFU verified; board left in DFU.')


def install():
    preflight()
    install_primary()
    install_secondary()
    test_return()


def report_stop():
    if WRITE_POSSIBLE:
        print('No further stages run. Flash may have changed; retain recovery backups.\n'
              'Do not blindly repeat the full install.', file=sys.stderr)
    else:
        print('No flash programming was attempted by this invocation.', file=sys.stderr)


def main(argv=None, legacy=False):
    global PRIMARY, SECONDARY, FROM_BUILD, WRITE_POSSIBLE
    WRITE_POSSIBLE = False
    # Internal subprocess entry point for native Windows USB access from WSL.
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['_windows-usb']:
        if sys.platform != 'win32':
            print('[STOP] Windows USB helper requires native Windows Python.', file=sys.stderr)
            return 1
        try:
            windows_usb(*argv[1:])
        except (OSError, ValueError, ImportError) as exc:
            print('[STOP]', exc, file=sys.stderr)
            return 1
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', nargs='?', default='preflight', choices=(
        'preflight', 'build', 'claim', 'test-primary', 'test-jtag-flash', 'test-factory-flash', 'install-primary',
        'resume-primary', 'install-secondary', 'test-return', 'enter-dfu', 'install',
        'bootstrap-blank', 'finish-bootstrap'),
        help='install guides both writes; other modes allow safe stage-by-stage use')
    parser.add_argument('--from-build', action='store_true', help='use both locally qualified build outputs')
    parser.add_argument('--seed', type=int, help='build only; default 160, existing receipts used otherwise')
    parser.add_argument('--tested-primary-sha256', help='resume-primary only; SHA256 from a successful physical SRAM/USB test on this board')
    parser.add_argument('--verbose', action='store_true', help='enter-dfu only; trace USB discovery and claim attempts')
    parser.add_argument('--bootstrap-session', type=Path, help='finish-bootstrap only; retained JTAG session')
    parser.add_argument('--verify-only', action='store_true', help='finish-bootstrap only; native readback without writing runtime')
    parser.add_argument('--already-running', action='store_true',
                        help='finish-bootstrap only; keep the running primary powered and use one native USB handle')
    args = parser.parse_args(argv)
    if args.already_running and args.mode != 'finish-bootstrap':
        parser.error('--already-running is only valid with finish-bootstrap')
    if (args.mode == 'finish-bootstrap') != (args.bootstrap_session is not None):
        parser.error('finish-bootstrap requires --bootstrap-session; other modes do not accept it')
    if args.verify_only and args.mode != 'finish-bootstrap':
        parser.error('--verify-only is only valid with finish-bootstrap')
    if args.verbose and args.mode != 'enter-dfu':
        parser.error('--verbose is only valid with enter-dfu')
    if args.mode == 'resume-primary':
        digest = args.tested_primary_sha256 or ''
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            parser.error('resume-primary requires the lowercase SHA256 of the physically tested primary')
    elif args.tested_primary_sha256 is not None:
        parser.error('--tested-primary-sha256 is only valid with resume-primary')
    if args.seed is not None and (args.mode != 'build' or args.seed < 1):
        parser.error('--seed must be positive and is only valid with build')
    image_modes = ('preflight', 'build', 'test-primary', 'test-factory-flash', 'install-primary', 'resume-primary',
                   'install-secondary', 'install')
    if args.from_build and args.mode not in image_modes:
        parser.error('--from-build is only valid for image qualification and installation stages')
    source = args.mode == 'build' or args.from_build or (legacy and args.mode in image_modes)
    if sys.platform not in ('linux', 'win32'):
        parser.error('Use Windows, WSL or native Linux.')
    if sys.platform == 'win32' and source:
        parser.error('Use WSL or native Linux for source-build qualification and installation.')
    if not __debug__:
        parser.error('Do not run with Python optimization enabled.')
    previous = PRIMARY, SECONDARY, FROM_BUILD
    PRIMARY, SECONDARY = (BUILD_PRIMARY, BUILD_SECONDARY) if source else (PACKAGE_PRIMARY, PACKAGE_SECONDARY)
    FROM_BUILD = source
    try:
        if args.mode == 'build':
            build(args.seed if args.seed is not None else 160)
        elif args.mode == 'resume-primary':
            resume_primary(args.tested_primary_sha256)
        elif args.mode == 'bootstrap-blank':
            bootstrap_blank()
        elif args.mode == 'finish-bootstrap':
            if args.already_running and is_wsl():
                # Native Windows owns the complete session including the
                # interactive write authorization. Preserve its exit status.
                launcher = shutil.which('py.exe')
                if launcher is None:
                    raise ValueError('Windows py.exe not found on WSL PATH')
                command = [launcher, '-3', winpath(Path(__file__)), 'finish-bootstrap',
                           '--bootstrap-session', winpath(args.bootstrap_session),
                           '--already-running']
                if args.verify_only:
                    command.append('--verify-only')
                # If interrupted, the parent cannot know whether the child
                # reached its separate authorization. Report conservatively.
                WRITE_POSSIBLE = not args.verify_only
                return subprocess.run(command, cwd=BOOT).returncode
            finish_bootstrap(args.bootstrap_session, verify_only=args.verify_only,
                             already_running=args.already_running)
        elif args.mode == 'enter-dfu':
            usb_command('ulx5m_runtime.py', 'enter-dfu', *(['--verbose'] if args.verbose else []))
        else:
            {'preflight': preflight, 'claim': claim, 'test-primary': test_primary, 'test-jtag-flash': test_jtag_flash,
             'test-factory-flash': test_factory_flash, 'install-primary': install_primary, 'install-secondary': install_secondary,
             'test-return': test_return, 'install': install}[args.mode]()
    except (OSError, ValueError, RuntimeError, ImportError, KeyError, EOFError, subprocess.CalledProcessError) as exc:
        print('[STOP]', exc, file=sys.stderr)
        report_stop()
        return 1
    except KeyboardInterrupt:
        print('\n[STOP] Interrupted.', file=sys.stderr)
        report_stop()
        return 130
    finally:
        PRIMARY, SECONDARY, FROM_BUILD = previous
    return 0


if __name__ == '__main__':
    sys.exit(main())
