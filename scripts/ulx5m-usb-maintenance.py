#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Read-only ULX5M maintenance transport qualification and flash backups.

The existing primary provides the native SPI reader. This utility never
programs flash, sends DFU download requests, or uses the JTAG-SPI bypass.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
VID, PID = 0x1d50, 0x614b
FLASH_SIZE = 0x400000
SAMPLE_SIZE = 4096
READ_SIZE = 32  # Existing firmware's vendor request limit, not EP0 packet size.
SYNC = bytes.fromhex('d901ed96')
JEDEC = b'A251\x1f\x42\x16'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def status(device):
    report = bytes(device.ctrl_transfer(0xc0, 0x5a, 0, 0, 8, timeout=30000))
    require(len(report) == 8 and report[:7] == JEDEC,
            'Invalid native SPI JEDEC response: ' + report.hex(' '))
    require(not report[7] & 3, 'Flash is busy or write-enabled')
    return report


def read_flash(device, address, length, progress=None):
    require(0 <= address < FLASH_SIZE and 0 < length <= FLASH_SIZE - address,
            'Flash read is outside 4 MiB device')
    status(device)
    data = bytearray()
    for offset in range(0, length, READ_SIZE):
        start = address + offset
        count = min(READ_SIZE, length - offset)
        chunk = bytes(device.ctrl_transfer(0xc0, 0x5b, start & 0xffff,
                                          start >> 16, count, timeout=30000))
        require(len(chunk) == count, 'Short USB flash read at 0x%06x' % start)
        data.extend(chunk)
        if progress and (len(data) % 0x40000 == 0 or len(data) == length):
            progress(len(data), length)
    status(device)
    return bytes(data)


def probe(device, expected=None, sram=False):
    # The original installed primary and the claim-capable candidate have
    # distinct device revisions. Require the latter after a guided SRAM load.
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


def native_usb(args):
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
        backend = usb.backend.libusb1.get_backend()
        require(backend is not None, 'No native libusb backend')
        devices = list(usb.core.find(find_all=True, idVendor=VID, idProduct=PID, backend=backend))
        require(len(devices) == 1, 'Connect exactly one ULX5M primary; found %d' % len(devices))
        device = devices[0]
        try:
            if args.mode == 'backup':
                stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
                backup(device, ROOT / 'bootloader-serv/build-ulx5m-gs' /
                       ('usb-maintenance-' + stamp), args.expected_sha256)
            else:
                probe(device, args.expected_sha256, sram=args.sram)
        finally:
            usb.util.dispose_resources(device)
    finally:
        if dll_handle is not None:
            dll_handle.close()


def delegate(argv):
    launcher = shutil.which('py.exe')
    require(launcher is not None, 'Native Windows py.exe not found')
    path = subprocess.check_output(['wslpath', '-w', str(Path(__file__).resolve())],
                                   text=True).strip()
    subprocess.run([launcher, '-3', path, *argv], cwd=ROOT, check=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('probe', 'sram-probe', 'backup'))
    parser.add_argument('--expected-sha256', help='SHA256 of independent first 4 KiB flash sample')
    parser.add_argument('--sram', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        if args.expected_sha256 is not None:
            args.expected_sha256 = args.expected_sha256.lower()
            require(len(args.expected_sha256) == 64 and
                    all(c in '0123456789abcdef' for c in args.expected_sha256),
                    'Expected SHA256 must contain 64 hexadecimal characters')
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
