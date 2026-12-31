#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Read-only ULX5M maintenance transport qualification and flash backups.

The existing primary provides the native SPI reader. This utility never
programs flash, sends DFU download requests, or uses the JTAG-SPI bypass.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import runpy
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
VID, PID = 0x1d50, 0x614b
FLASH_SIZE = 0x400000
SAMPLE_SIZE = 4096
READ_SIZE = 32  # Existing firmware's vendor request limit, not EP0 packet size.
SYNC = bytes.fromhex('d901ed96')
JEDEC = b'A251\x1f\x42\x16'

sys.path.insert(0, str(ROOT / 'bootloader-serv/tests'))
from ulx5m_runtime import claim, control_transfer


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def status(device):
    report = bytes(control_transfer(device, 0xc0, 0x5a, 0, 0, 8, timeout=30000))
    require(len(report) == 8 and report[:7] == JEDEC,
            'Invalid native SPI JEDEC response: ' + report.hex(' '))
    require(not report[7] & 3, 'Flash is busy or write-enabled')
    return report


def read_chunk(device, start, count, *, retry=True):
    """Retry only idempotent vendor IN reads on the same open device.

    Never rediscover a disconnected device or retry a short/corrupt response.
    EIO and timeout can be ambiguous for writes; this helper must not be used
    by any mutating request. Keep the address fixed until an exact read succeeds.
    """
    for attempt in range(4):
        try:
            chunk = bytes(control_transfer(device, 0xc0, 0x5b, start & 0xffff,
                                              start >> 16, count, timeout=30000))
        except OSError as exc:
            if not retry or exc.errno not in (errno.EIO, errno.ETIMEDOUT) or attempt == 3:
                raise
            print('[RETRY] read 0x%06x (%d bytes), attempt %d/4: %s' %
                  (start, count, attempt + 2, exc), file=sys.stderr, flush=True)
            time.sleep(0.02 * (attempt + 1))
            continue
        require(len(chunk) == count, 'Short USB flash read at 0x%06x' % start)
        return chunk


def read_flash(device, address, length, progress=None, *, retry=True):
    require(0 <= address < FLASH_SIZE and 0 < length <= FLASH_SIZE - address,
            'Flash read is outside 4 MiB device')
    status(device)
    data = bytearray()
    for offset in range(0, length, READ_SIZE):
        start = address + offset
        count = min(READ_SIZE, length - offset)
        chunk = read_chunk(device, start, count, retry=retry)
        data.extend(chunk)
        if progress and (len(data) % 0x40000 == 0 or len(data) == length):
            progress(len(data), length)
    status(device)
    return bytes(data)


def writer_identity(device):
    require(device.bcdDevice == 0x0003, 'Expected SRAM maintenance revision 0x0003')
    report = bytes(control_transfer(device, 0xc0, 0x5d, 0, 0, 24, timeout=30000))
    require(len(report) == 24 and report[:4] == b'FWPM', 'Unexpected maintenance identity')
    phase, size, crc, received, error = struct.unpack_from('<5I', report, 4)
    # A read-only probe must never accept an armed, failed or active writer.
    require((phase, size, crc, received, error) == (0, 0, 0, 0, 0),
            'Maintenance writer is not freshly disarmed')
    layout = bytes(control_transfer(device, 0xc0, 0x58, 0, 0, 32, timeout=30000))
    require(layout == b'FLM1' + struct.pack('<7I', FLASH_SIZE, 4096, 256,
                                           0x80000, FLASH_SIZE - 0x80000, 1, 0),
            'Maintenance protected range does not match 512 KiB primary-only policy')
    print('[PASS] FWPM identity and disarmed primary-only policy', flush=True)


def probe(device, expected=None, sram=False, writer=False):
    # The original installed primary and the claim-capable candidate have
    # distinct device revisions. Require the latter after a guided SRAM load.
    if writer:
        writer_identity(device)
    else:
        require(device.bcdDevice in ((0x0002,) if sram else (0x0001, 0x0002)),
                'Unexpected USB primary revision')
    intf = device[0][(0, 0)]
    require((intf.bInterfaceClass, intf.bInterfaceSubClass,
             intf.bInterfaceProtocol) == (0xfe, 1, 2), 'Not a DFU-mode primary')
    report = status(device)
    reference = read_flash(device, 0, SAMPLE_SIZE)
    require(reference.startswith(SYNC), 'Invalid GateMate sync in USB flash read')
    if expected is not None:
        require(digest(reference) == expected, 'USB sample differs from independent reference')
    for _ in range(2):
        require(read_flash(device, 0, SAMPLE_SIZE) == reference,
                'Repeated USB flash samples differ')
    print('[PASS] Native SPI JEDEC:', report[4:7].hex(' ').upper(), flush=True)
    print('[PASS] Three identical 4 KiB reads; SHA256:', digest(reference), flush=True)
    return reference


def save_file(path, data):
    # Exclusive creation prevents a new backup from replacing an old one.
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def factory_read(device, output, *, require_idle=False):
    # A factory chip need not contain a sync word. Require the qualified
    # primary USB identity and independent native SPI JEDEC instead.
    require(device.bcdDevice == 0x0002, 'Expected claim-capable primary revision 0x0002')
    intf = device[0][(0, 0)]
    require((intf.bInterfaceClass, intf.bInterfaceSubClass,
             intf.bInterfaceProtocol) == (0xfe, 1, 2), 'Not a DFU-mode primary')
    # The factory launcher previously claimed in a different process.
    # A re-enumeration can invalidate that claim. Admit this exact handle
    # before any vendor traffic; never reclaim or rediscover after a failure.
    print('[USB] factory-read bus=%s address=%s revision=%04x' %
          (getattr(device, 'bus', None), getattr(device, 'address', None),
           device.bcdDevice), flush=True)
    state = claim(device, allow_download_idle=not require_idle)
    report = bytes(control_transfer(device, 0xc0, 0x5d, 0, 0, 24, timeout=30000))
    require(len(report) == 24 and report[:4] == b'FWTF', 'Expected FWTF primary')
    phase, _, _, _, error = struct.unpack_from('<5I', report, 4)
    require(phase in ((0,) if require_idle else (0, 2)) and error == 0,
            'Primary writer is active or failed, or not idle for update')
    require(state == b'\x02' or phase == 2,
            'DFU download-idle without verified writer completion')
    print('[PASS] Same-session claim, DFU state and writer status verified', flush=True)
    reference = read_flash(device, 0, SAMPLE_SIZE, retry=False)
    for _ in range(2):
        require(read_flash(device, 0, SAMPLE_SIZE, retry=False) == reference,
                'Repeated native SPI flash samples differ')
    data = read_flash(device, 0, FLASH_SIZE,
                      lambda done, total: print('[NATIVE READ] %d/%d bytes' % (done, total), flush=True),
                      retry=False)
    require(data[:SAMPLE_SIZE] == reference, 'Native full dump differs from sample')
    save_file(output, data)
    print('[PASS] Independent native SPI full-chip read SHA256:', digest(data), flush=True)
    return data


def backup(device, directory, expected=None):
    reference = probe(device, expected)
    directory.mkdir(parents=True, exist_ok=False)
    print('[RECOVERY] Session:', directory, flush=True)
    def progress(done, total):
        print('[READ] %d/%d bytes' % (done, total), flush=True)
    first = read_flash(device, 0, FLASH_SIZE, progress)
    require(first[:SAMPLE_SIZE] == reference, 'Full dump differs from sample')
    save_file(directory / 'flash-before-a.bin', first)
    second = read_flash(device, 0, FLASH_SIZE, progress)
    save_file(directory / 'flash-before-b.bin', second)
    require(first == second, 'Full-chip dumps differ; no verified backup manifest created')
    record = {'flash_bytes': FLASH_SIZE, 'original_sha256': digest(first),
              'sample_sha256': digest(reference), 'transport': 'native-usb-spi',
              'state': 'READ_ONLY_BACKUP_VERIFIED'}
    save_file(directory / 'manifest.json', (json.dumps(record, indent=2) + '\n').encode('ascii'))
    print('[PASS] Two matching 4 MiB backups; SHA256:', digest(first), flush=True)
    return record


def is_wsl():
    release = Path('/proc/sys/kernel/osrelease')
    return release.is_file() and 'microsoft' in release.read_text(encoding='ascii').lower()


@contextmanager
def native_device():
    # Keep the Windows DLL search path alive for the entire USB session.
    dll_handle = None
    if sys.platform == 'win32':
        bin_dir = ROOT / 'bin'
        require((bin_dir / 'libusb-1.0.dll').is_file(), 'Missing repository libusb-1.0.dll')
        os.environ['PATH'] = str(bin_dir) + os.pathsep + os.environ.get('PATH', '')
        dll_handle = os.add_dll_directory(str(bin_dir))
    try:
        import usb.core
        import usb.util
        import usb.backend.libusb1
        backend = (usb.backend.libusb1.get_backend(
            find_library=lambda _: str(bin_dir / 'libusb-1.0.dll'))
            if sys.platform == 'win32' else usb.backend.libusb1.get_backend())
        require(backend is not None, 'No native libusb backend')
        devices = list(usb.core.find(find_all=True, idVendor=VID, idProduct=PID, backend=backend))
        require(len(devices) == 1, 'Connect exactly one ULX5M primary; found %d' % len(devices))
        device = devices[0]
        try:
            yield device
        finally:
            usb.util.dispose_resources(device)
    finally:
        if dll_handle is not None:
            dll_handle.close()


def native_usb(args):
    with native_device() as device:
        if args.mode == 'factory-read':
            factory_read(device, args.output)
        elif args.mode == 'backup':
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            backup(device, ROOT / 'bootloader-serv/build-ulx5m-gs' /
                   ('usb-maintenance-' + stamp), args.expected_sha256)
        else:
            probe(device, args.expected_sha256, sram=args.sram,
                  writer=args.mode == 'writer-probe')


def delegate(argv):
    launcher = shutil.which('py.exe')
    require(launcher is not None, 'Native Windows py.exe not found')
    path = subprocess.check_output(['wslpath', '-w', str(Path(__file__).resolve())],
                                   text=True).strip()
    subprocess.run([launcher, '-3', path, *argv], cwd=ROOT, check=True)


def verified_backup(directory, expected):
    record = json.loads((directory / 'manifest.json').read_text(encoding='ascii'))
    require(record.get('state') == 'READ_ONLY_BACKUP_VERIFIED' and
            record.get('transport') == 'native-usb-spi' and
            record.get('flash_bytes') == FLASH_SIZE, 'Not a verified native USB backup')
    first = (directory / 'flash-before-a.bin').read_bytes()
    second = (directory / 'flash-before-b.bin').read_bytes()
    require(len(first) == FLASH_SIZE and first == second, 'Full-chip backup pair differs or is incomplete')
    require(digest(first) == record.get('original_sha256'), 'Backup manifest checksum mismatch')
    require(first.startswith(SYNC) and digest(first[:SAMPLE_SIZE]) == expected ==
            record.get('sample_sha256'), 'Backup does not match the independent flash sample')
    print('[PASS] Verified two complete backup files and their manifest:', directory, flush=True)


def sram_writer_probe():
    # Reuse only the existing read-only detection, qualification and volatile
    # JTAG operations. Never invoke the flash installer or send an ARM request.
    workflow = runpy.run_path(str(ROOT / 'scripts/factory-install-ulx5m-bootloader.py'))
    boot = ROOT / 'bootloader-serv'
    image = boot / 'build-ulx5m-gs/maintenance/top_ulx5m_gs_bootloader-SRAM-MAINTENANCE.bit'
    seed = workflow['seed_from_receipt'](image)
    workflow['make']('maintenance-qualify', seed)
    tested_hash = digest(image.read_bytes())
    workflow['usb_command']()
    workflow['prompt']('Power off both boards; set SW1 ON/ON. Power ULX5M then Tigard.\n'
                       'Do not press BTN2 yet.', 'READY')
    sys.path.insert(0, str(boot / 'tests'))
    from ulx5m_flash_install import detect, jtag, toolpath
    workflow['detect_with_retry'](detect)
    workflow['prompt']('Hold BTN2 before loading SRAM and until D4 lights.', 'READY')
    require(digest(image.read_bytes()) == tested_hash, 'Maintenance image changed after qualification')
    jtag('-m', toolpath(image))
    workflow['prompt']('Release BTN2 once D4 lights. Leave both boards powered.', 'READY')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('probe', 'sram-probe', 'backup', 'writer-probe', 'sram-writer-probe', 'factory-read'))
    parser.add_argument('--expected-sha256', help='SHA256 of independent first 4 KiB flash sample')
    parser.add_argument('--sram', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--backup-session', type=Path, help='Verified full-chip backup directory required before SRAM writer probe')
    parser.add_argument('--output', type=Path, help='factory-read only: new full-chip dump file')
    args = parser.parse_args(argv)
    if (args.mode == 'factory-read') != (args.output is not None):
        parser.error('factory-read requires --output; other modes do not accept it')
    try:
        if args.expected_sha256 is not None:
            args.expected_sha256 = args.expected_sha256.lower()
            require(len(args.expected_sha256) == 64 and
                    all(c in '0123456789abcdef' for c in args.expected_sha256),
                    'Expected SHA256 must contain 64 hexadecimal characters')
        if args.mode in ('writer-probe', 'sram-writer-probe'):
            require(args.expected_sha256 is not None, 'Writer probe requires independent reference SHA256')
        if args.mode == 'sram-writer-probe':
            require(sys.platform == 'linux', 'Run sram-writer-probe from WSL or native Linux')
            require(args.backup_session is not None, 'Complete --backup-session required before SRAM writer probe')
            verified_backup(args.backup_session, args.expected_sha256)
            sram_writer_probe()
            args.mode = 'writer-probe'
        if args.mode == 'sram-probe':
            require(sys.platform == 'linux', 'Run sram-probe from WSL or native Linux')
            require(args.expected_sha256 is not None, 'sram-probe requires independent reference SHA256')
            # Existing installer only loads SRAM and claims DFU in this mode.
            # Do not invoke install, resume-primary, or the JTAG flash probe.
            subprocess.run([sys.executable, str(ROOT / 'scripts/install-ulx5m-runtime.py'),
                            'test-primary'], cwd=ROOT, check=True)
            args.mode = 'probe'
            args.sram = True
        if is_wsl():
            command = [args.mode]
            if args.expected_sha256:
                command += ['--expected-sha256', args.expected_sha256]
            if args.sram:
                command.append('--sram')
            if args.output is not None:
                command += ['--output', subprocess.check_output(
                    ['wslpath', '-w', str(args.output.resolve())], text=True).strip()]
            delegate(command)
        else:
            native_usb(args)
        print('[PASS] Read-only maintenance operation; no flash writes.', flush=True)
        return 0
    except (OSError, ValueError, ImportError, subprocess.CalledProcessError) as exc:
        print('[STOP] %s; no flash write requested.' % exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
