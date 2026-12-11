#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Staged ULX5M runtime installation using the existing guarded tools.

Run from WSL (Windows USB/JTAG) or native Linux. No flash writes by default.
"""

import argparse
import hashlib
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
PRIMARY = BUILD / 'bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit'
SECONDARY = BUILD / 'runtime-secondary/top_ulx5m_gs_runtime_secondary-SOURCE-CANDIDATE.bit'
PRIMARY_CONFIRM = 'I_AUTHORIZE_ULX5M_RUNTIME_PRIMARY_512K_WITH_VERIFIED_ROLLBACK'
SECONDARY_CONFIRM = 'REPLACE-SECONDARY-0x201000'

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
        if usb.backend.libusb1.get_backend() is None:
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


def qualify_primary():
    helper('ulx5m_flash_install.py', 'preflight', '--runtime-primary')


def qualify_secondary():
    make('runtime-secondary-qualify', seed_from_receipt(SECONDARY))
    helper('ulx5m_dfu_update.py', '--runtime-image', '--image', SECONDARY)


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
    qualify_primary()
    digest = hashlib.sha256(PRIMARY.read_bytes()).hexdigest()
    usb_command()
    prompt('Power off both boards; set SW1 ON/ON. Power ULX5M then Tigard.\n'
           'Do not press BTN2 yet.', 'READY')
    # Reuse the guarded installer's JTAG ID check and path conversion. SRAM only.
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import detect, jtag, toolpath
    detect_with_retry(detect)
    prompt('Hold BTN2 BEFORE starting the SRAM load and keep holding until it finishes.', 'READY')
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after qualification')
    jtag('-m', toolpath(PRIMARY))
    prompt('Keep BTN2 held until the primary has started (D4 lights), then release.\n'
           'Keep both boards powered and native USB connected.', 'READY')
    claim()
    print('[CHECK] Verify DFU remains available beyond the startup window.', flush=True)
    time.sleep(15)
    claim()
    print('[PASS] SRAM primary USB claim and hold verified; no flash written.')
    return digest


def probe_flash(jtag, toolpath, require_flash_id):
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
            if len(data) != 4096 or data[:4] != bytes.fromhex('d901ed96'):
                raise ValueError('Invalid flash sample length or GateMate sync; no flash written')
            if reference is not None and data != reference:
                raise ValueError('Repeated flash samples differ; no flash written')
            reference = data
        print('[PASS] Six identical 4096-byte flash reads; SHA256:',
              hashlib.sha256(reference).hexdigest(), flush=True)


def test_jtag_flash():
    prompt('Power off both boards completely. Reseat BOTH SW1 sections fully OFF then ON.\n'
           'Leave SW1 ON/ON. Power ULX5M then Tigard, WITHOUT pressing BTN2.\n'
           'Keep Tigard connected. This stage only reads flash.', 'READY')
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import detect, jtag, toolpath, require_flash_id
    detect_with_retry(detect)
    probe_flash(jtag, toolpath, require_flash_id)


def install_tested_primary(digest):
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after SRAM test; retest before writing')
    # Cold JTAG access and correct SPI alignment are distinct checks. Perform
    # both before requesting authorization, then let the guarded installer
    # independently check all 4 MiB twice before any persistent write.
    test_jtag_flash()
    prompt('Keep both boards powered; do not change SW1 or press BTN2.\n'
           'The guarded installer will check JTAG, retain two 4 MiB backups,\n'
           'replace only the 512 KiB primary, and verify all flash.\n'
           'Retain its recovery session. Do not disconnect power during writes.\n'
           'Tested primary SHA256: ' + digest, PRIMARY_CONFIRM)
    if hashlib.sha256(PRIMARY.read_bytes()).hexdigest() != digest:
        raise ValueError('Primary image changed after SRAM test; retest before writing')
    helper('ulx5m_flash_install.py', 'install', '--runtime-primary', '--confirm', PRIMARY_CONFIRM)
    print('[PASS] Primary installer completed; retain its recovery directory.')


def install_primary():
    install_tested_primary(test_primary())


def resume_primary(digest):
    # The operator supplies the digest printed by a previously successful
    # physical SRAM/USB test on this board; this is not a new hardware test.
    qualify_primary()
    print('[CHECK] Operator-attested prior SRAM test SHA256:', digest, flush=True)
    install_tested_primary(digest)


def install_secondary():
    qualify_secondary()
    usb_command()
    prompt('Power off both boards; set SW1 OFF/OFF. Leave Tigard off.\n'
           'Hold BTN2 before powering ULX5M, release after D4 lights.\n'
           'Connect native USB and keep the board powered.', 'READY')
    claim()
    digest = hashlib.sha256(SECONDARY.read_bytes()).hexdigest()
    prompt('Replace secondary at 0x201000 (not atomic). SHA256: ' + digest + '\n'
           'Keep power connected; on failure recover with BTN2, not normal boot.', SECONDARY_CONFIRM)
    # The updater independently checks this hash, firmware profile and JEDEC.
    usb_command('ulx5m_dfu_update.py', '--runtime-image', '--image', SECONDARY,
                '--expected-sha256', digest, '--confirm', SECONDARY_CONFIRM, '--execute')
    print('[PASS] Secondary written and independently read back.')


def test_return():
    usb_command()
    prompt('With SW1 OFF/OFF, power-cycle ULX5M WITHOUT holding BTN2.\n'
           'Wait for the walking LEDs and runtime USB enumeration (after the boot window).', 'READY')
    usb_command('ulx5m_runtime.py', 'enter-dfu')
    time.sleep(15)
    claim()
    print('[PASS] USB-only return to primary DFU verified; board left in DFU.')


def install():
    preflight()
    install_primary()
    install_secondary()
    test_return()


def main(argv=None):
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
        'preflight', 'build', 'claim', 'test-primary', 'test-jtag-flash', 'install-primary',
        'resume-primary', 'install-secondary', 'test-return', 'enter-dfu', 'install'),
        help='install guides both writes; other modes allow safe stage-by-stage use')
    parser.add_argument('--seed', type=int, help='build only; default 160, existing receipts used otherwise')
    parser.add_argument('--tested-primary-sha256', help='resume-primary only; SHA256 from a successful physical SRAM/USB test on this board')
    parser.add_argument('--verbose', action='store_true', help='enter-dfu only; trace USB discovery and claim attempts')
    args = parser.parse_args(argv)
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
    if sys.platform != 'linux' and not (sys.platform == 'win32' and
                                         args.mode in ('claim', 'enter-dfu')):
        parser.error('Use WSL or native Linux for build/install; Windows supports claim and enter-dfu.')
    if not __debug__:
        parser.error('Do not run with Python optimization enabled.')
    try:
        if args.mode == 'build':
            build(args.seed if args.seed is not None else 160)
        elif args.mode == 'resume-primary':
            resume_primary(args.tested_primary_sha256)
        elif args.mode == 'enter-dfu':
            usb_command('ulx5m_runtime.py', 'enter-dfu', *(['--verbose'] if args.verbose else []))
        else:
            {'preflight': preflight, 'claim': claim, 'test-primary': test_primary, 'test-jtag-flash': test_jtag_flash,
             'install-primary': install_primary, 'install-secondary': install_secondary,
             'test-return': test_return, 'install': install}[args.mode]()
    except (OSError, ValueError, RuntimeError, ImportError, KeyError, EOFError, subprocess.CalledProcessError) as exc:
        print('[STOP]', exc, file=sys.stderr)
        print('No further stages run. If a flash write was attempted, retain backups and\n'
              'use the guarded recovery procedure; do not blindly repeat the full install.', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\n[STOP] Interrupted. Retain recovery backups; do not blindly retry.', file=sys.stderr)
        return 130
    return 0


if __name__ == '__main__':
    sys.exit(main())
