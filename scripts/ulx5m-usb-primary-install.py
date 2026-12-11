#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Guarded primary replacement through SRAM-only FWPM native USB firmware.

Plan is offline. Install and restore require a fresh, disarmed maintenance
image, verified backup files, a whole-chip live comparison, and interactive
operator authorization. An interrupted write is never automatically retried.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import sys
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
BOOT = ROOT / 'bootloader-serv'
BUILD = BOOT / 'build-ulx5m-gs'
MAINT = BUILD / 'maintenance/top_ulx5m_gs_bootloader-SRAM-MAINTENANCE.bit'
PRIMARY = BUILD / 'bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit'
PRIMARY_SIZE = 0x80000
SECONDARY = 0x201000
CONFIRM_INSTALL = 'I_AUTHORIZE_NATIVE_USB_PRIMARY_512K'
CONFIRM_RESTORE = 'I_AUTHORIZE_NATIVE_USB_PRIMARY_512K_RESTORE'
m = runpy.run_path(str(ROOT / 'scripts/ulx5m-usb-maintenance.py'))
require, digest = m['require'], m['digest']


def check_hash(value):
    require(isinstance(value, str) and len(value) == 64 and
            all(c in '0123456789abcdef' for c in value), 'Expected lowercase SHA256')
    return value


def local_session(name, prefix):
    require(isinstance(name, str) and Path(name).name == name and name.startswith(prefix),
            'Invalid recovery directory name')
    result = BUILD / name
    require(result.resolve().parent == BUILD.resolve(), 'Recovery directory must be under build-ulx5m-gs')
    return result


def read_backup(name, sample):
    directory = local_session(name, 'usb-maintenance-')
    m['verified_backup'](directory, check_hash(sample))
    data = (directory / 'flash-before-a.bin').read_bytes()
    record = json.loads((directory / 'manifest.json').read_text(encoding='ascii'))
    require(len(data) == m['FLASH_SIZE'] and digest(data) == record['original_sha256'],
            'Backup changed after validation')
    return data


def save_json(path, record):
    m['save_file'](path, (json.dumps(record, indent=2) + '\n').encode('ascii'))


def qualify_maintenance(expected):
    workflow = runpy.run_path(str(ROOT / 'scripts/factory-install-ulx5m-bootloader.py'))
    workflow['make']('maintenance-qualify', workflow['seed_from_receipt'](MAINT))
    require(digest(MAINT.read_bytes()) == check_hash(expected),
            'Maintenance image differs from physically probed image')


def qualified_primary(expected):
    # Reuse the normal primary qualifier, not the SRAM maintenance build.
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_flash_install import candidate
    image, _ = candidate(runtime_primary=True)
    require(digest(image) == check_hash(expected), 'Primary differs from physically tested image')
    return image


def create_plan(backup_name, sample, tested_primary, tested_maintenance):
    original = read_backup(backup_name, sample)
    qualify_maintenance(tested_maintenance)
    image = qualified_primary(tested_primary)
    require(10000 <= len(image) <= PRIMARY_SIZE and image.startswith(m['SYNC']),
            'Invalid normal primary image')
    require(original[SECONDARY:SECONDARY + 4] == m['SYNC'],
            'Backup lacks a native secondary sync at 0x201000')
    payload = image.ljust(PRIMARY_SIZE, b'\xff')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    session = BUILD / ('usb-primary-install-' + stamp)
    session.mkdir(parents=True, exist_ok=False)
    m['save_file'](session / 'primary-new.bin', payload)
    record = {'state': 'PREPARED_NO_WRITE', 'backup': backup_name, 'sample_sha256': sample,
              'original_sha256': digest(original), 'primary_sha256': tested_primary,
              'primary_length': len(image), 'payload_sha256': digest(payload),
              'maintenance_sha256': tested_maintenance,
              'expected_flash_sha256': digest(payload + original[PRIMARY_SIZE:])}
    save_json(session / 'plan.json', record)
    print('[PLAN] No USB or flash access:', session, flush=True)
    return session


def load_plan(name):
    session = local_session(name, 'usb-primary-install-')
    record = json.loads((session / 'plan.json').read_text(encoding='ascii'))
    require(record['state'] == 'PREPARED_NO_WRITE', 'Invalid plan state')
    original = read_backup(record['backup'], record['sample_sha256'])
    require(digest(original) == record['original_sha256'], 'Backup differs from prepared plan')
    payload = (session / 'primary-new.bin').read_bytes()
    length = record['primary_length']
    require(type(length) is int and 10000 <= length <= PRIMARY_SIZE and
            len(payload) == PRIMARY_SIZE and payload.startswith(m['SYNC']) and
            payload[length:] == b'\xff' * (PRIMARY_SIZE - length) and
            digest(payload[:length]) == check_hash(record['primary_sha256']) and
            digest(payload) == record['payload_sha256'] and
            digest(payload + original[PRIMARY_SIZE:]) == record['expected_flash_sha256'],
            'Prepared primary payload or checksum changed')
    return session, record, original, payload


def writer_status(device):
    report = bytes(device.ctrl_transfer(0xc0, 0x5d, 0, 0, 24, timeout=30000))
    require(len(report) == 24 and report[:4] == b'FWPM', 'Wrong writer status identity')
    return struct.unpack_from('<5I', report, 4)


def fresh_writer(device):
    m['writer_identity'](device)
    intf = device[0][(0, 0)]
    require((intf.bInterfaceClass, intf.bInterfaceSubClass,
             intf.bInterfaceProtocol) == (0xfe, 1, 2), 'Not a DFU-mode maintenance device')
    require(bytes(device.ctrl_transfer(0xa1, 5, 0, 0, 1, timeout=30000)) == b'\x02',
            'Maintenance device not in dfuIDLE; reload the SRAM image')
    m['status'](device)


def send_partition(device, payload):
    require(len(payload) == PRIMARY_SIZE and payload.startswith(m['SYNC']),
            'Writer requires exactly 512 KiB with native GateMate sync')
    fresh_writer(device)
    crc = zlib.crc32(payload) & 0xffffffff
    arm = b'U5WP' + struct.pack('<III', PRIMARY_SIZE, crc, 0xc01d504d)
    require(device.ctrl_transfer(0x40, 0x5c, 1, 0x504d, arm, timeout=30000) == len(arm),
            'Short ARM transfer')
    require(writer_status(device) == (1, PRIMARY_SIZE, crc, 0, 0), 'ARM not acknowledged')
    sys.path.insert(0, str(BOOT / 'tests'))
    from ulx5m_dfu_update import dfu_getstatus
    for offset in range(0, PRIMARY_SIZE, 64):
        chunk = payload[offset:offset + 64]
        require(device.ctrl_transfer(0x21, 1, offset // 64, 0, chunk, timeout=30000) == len(chunk),
                'Short DFU write; never retry the block blindly')
        dfu_getstatus(device)
        if (offset + 64) % 0x10000 == 0:
            print('[WRITE] %d/%d bytes' % (offset + 64, PRIMARY_SIZE), flush=True)
    require(writer_status(device) == (1, PRIMARY_SIZE, crc, PRIMARY_SIZE, 0),
            'Writer did not acknowledge complete primary')
    require(device.ctrl_transfer(0x40, 0x5e, 0x5afe, 0x504d, b'', timeout=30000) == 0,
            'Unexpected FINISH transfer length')
    deadline = time.monotonic() + 180
    while True:
        phase, size, reported_crc, count, error = writer_status(device)
        require((size, reported_crc, count, error) == (PRIMARY_SIZE, crc, PRIMARY_SIZE, 0),
                'Firmware verification failed')
        if phase == 2:
            return
        require(phase == 4 and time.monotonic() < deadline, 'Firmware FINISH failed or timed out')
        time.sleep(0.02)


def progress(done, total):
    print('[READ] %d/%d bytes' % (done, total), flush=True)


def authorize(token):
    require(sys.stdin.isatty(), 'Flash writes require an interactive terminal')
    require(input('Type %s to continue: ' % token).strip() == token,
            'Authorization cancelled')


def perform(device, session, original, payload, restore=False):
    # An attempt marker is durable BEFORE ARM; an interrupted run must not
    # silently repeat a destructive operation, even if its response was lost.
    marker = session / ('restore-attempt.json' if restore else 'install-attempt.json')
    require(not marker.exists(), 'Operation already attempted; inspect recovery session')
    require(not restore or (session / 'install-attempt.json').is_file(),
            'No recorded primary installation attempt to restore')
    fresh_writer(device)
    live = m['read_flash'](device, 0, m['FLASH_SIZE'], progress)
    if restore:
        require(live[PRIMARY_SIZE:] == original[PRIMARY_SIZE:],
                'Protected flash differs from backup; refusing primary-only restore')
        target = original[:PRIMARY_SIZE]
    else:
        require(live == original, 'Live full-chip flash differs from verified backup; refusing write')
        target = payload
    require(target.startswith(m['SYNC']) and len(target) == PRIMARY_SIZE, 'Invalid target partition')
    print('[CHECK] Target primary SHA256:', digest(target), flush=True)
    authorize(CONFIRM_RESTORE if restore else CONFIRM_INSTALL)
    save_json(marker, {'state': 'WRITE_ATTEMPTED', 'target_sha256': digest(target),
                       'before_sha256': digest(live)})
    send_partition(device, target)
    after = m['read_flash'](device, 0, m['FLASH_SIZE'], progress)
    m['save_file'](session / ('flash-after-restore.bin' if restore else 'flash-after-install.bin'), after)
    require(after[PRIMARY_SIZE:] == original[PRIMARY_SIZE:],
            'Protected bytes changed; STOP, do not attempt further writes')
    require(after[:PRIMARY_SIZE] == target, 'Primary readback differs; retain session for guarded restore')
    save_json(session / ('restore-verified.json' if restore else 'install-verified.json'),
              {'state': 'FULL_CHIP_VERIFIED', 'sha256': digest(after)})
    print('[PASS] Whole-chip readback verified; protected 3.5 MiB unchanged:', digest(after), flush=True)
    print('[NOTE] No reconfiguration requested; leave board powered until results reviewed.', flush=True)


def native_run(session, original, payload, restore):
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
        devices = list(usb.core.find(find_all=True, idVendor=m['VID'], idProduct=m['PID'], backend=backend))
        require(len(devices) == 1, 'Connect exactly one maintenance device')
        try:
            perform(devices[0], session, original, payload, restore)
        finally:
            usb.util.dispose_resources(devices[0])
    finally:
        if dll_handle is not None:
            dll_handle.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    plan = sub.add_parser('plan', help='Offline qualified plan; no USB access')
    plan.add_argument('--backup-session', type=Path, required=True)
    plan.add_argument('--expected-sha256', required=True)
    plan.add_argument('--tested-primary-sha256', required=True)
    plan.add_argument('--tested-maintenance-sha256', required=True)
    for mode in ('install', 'restore'):
        op = sub.add_parser(mode)
        op.add_argument('--plan-session', type=Path, required=True)
        op.add_argument('--native', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        if args.mode == 'plan':
            require(sys.platform == 'linux', 'Run offline qualification from WSL or native Linux')
            backup = local_session(args.backup_session.name, 'usb-maintenance-')
            require(args.backup_session.resolve() == backup.resolve(), 'Wrong backup directory')
            create_plan(backup.name, args.expected_sha256, args.tested_primary_sha256,
                        args.tested_maintenance_sha256)
            return 0
        session, record, original, payload = load_plan(args.plan_session.name)
        require(args.plan_session.resolve() == session.resolve(), 'Wrong plan directory')
        restore = args.mode == 'restore'
        # WSL qualifies the local source and image before delegating USB to Windows.
        if not args.native:
            require(sys.platform == 'linux', 'Start this operation from WSL or native Linux')
            qualify_maintenance(record['maintenance_sha256'])
            if not restore:
                require(qualified_primary(record['primary_sha256']) == payload[:record['primary_length']],
                        'Qualified primary differs from plan')
            # Load the exact qualified FWPM image rather than trusting the
            # USB revision alone. Recovery uses the same volatile load even
            # if the original primary was interrupted or is no longer bootable.
            marker = session / ('restore-attempt.json' if restore else 'install-attempt.json')
            require(not marker.exists(), 'Operation already attempted; inspect recovery session')
            require(not restore or (session / 'install-attempt.json').is_file(),
                    'No recorded primary installation attempt to restore')
            m['sram_writer_probe']()
            require(digest(MAINT.read_bytes()) == record['maintenance_sha256'], 'Maintenance image changed')
            if m['is_wsl']():
                launcher = shutil.which('py.exe')
                require(launcher is not None, 'Native Windows py.exe not found')
                path = subprocess.check_output(['wslpath', '-w', str(Path(__file__).resolve())], text=True).strip()
                win_session = subprocess.check_output(['wslpath', '-w', str(session)], text=True).strip()
                subprocess.run([launcher, '-3', path, args.mode, '--plan-session', win_session, '--native'],
                               cwd=ROOT, check=True)
                return 0
        else:
            require(sys.platform == 'win32', 'Internal native USB delegation requires Windows')
            require(digest(MAINT.read_bytes()) == record['maintenance_sha256'], 'Maintenance image changed')
            if not restore:
                require(digest(PRIMARY.read_bytes()) == record['primary_sha256'], 'Normal primary image changed')
        native_run(session, original, payload, restore)
        return 0
    except Exception as exc:
        # PyUSB errors and disconnects may occur after an erase has started.
        print('[STOP] %s. Inspect attempt markers; do not blindly retry or power-cycle.' % exc,
              file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
