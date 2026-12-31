#!/usr/bin/env python3
"""Guarded ULX5M-GS primary flash installer. Run from bootloader-serv.

Never writes without an explicit confirmation. Uses a locally qualified,
image-derived PACK-ONLY bitstream, two identical full-chip backups, and
whole-chip post-write verification. Secondary/factory sectors are untouched.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import io
import zipfile
import os
from pathlib import Path
import shutil
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'scripts'))
from openfpgaloader_defaults import (WINDOWS_FILENAME, REFERENCE_WINDOWS_FILENAME,
                                    verify_programmer)

BUILD = ROOT / 'build-ulx5m-gs'
RUN = BUILD / 'bootloader'
BIT = RUN / 'top_ulx5m_gs_bootloader-PACK-ONLY.bit'
STAMP = RUN / 'build.ok'
FLASH_SIZE = 0x400000
PRIMARY_SIZE = 0x80000
FLASH_READ_CHUNK = 0x20000
SECONDARY = 0x201000
CONFIRM_INSTALL = 'I_AUTHORIZE_ULX5M_PRIMARY_512K_WITH_VERIFIED_ROLLBACK'
CONFIRM_RUNTIME_INSTALL = 'I_AUTHORIZE_ULX5M_RUNTIME_PRIMARY_512K_WITH_VERIFIED_ROLLBACK'
CONFIRM_RESTORE = 'I_AUTHORIZE_ULX5M_PRIMARY_512K_ROLLBACK'
CONFIRM_DIAGNOSTIC = 'I_AUTHORIZE_ULX5M_STARTUP_DIAGNOSTIC_PRIMARY_ONLY'
# Temporary, independently qualified PR #30 CI artifact; never a release image.
DIAG_ARCHIVE_SHA256 = 'f9793fc9d3795a8e8145a35838b5afa4c9cd3440c662275bd5f7aec5dc72a363'
DIAG_IMAGE_SHA256 = '1d459278fba0358d701c7ae2d199d7d2d33f1088c3e3c5deae8d8608db71d114'
DIAG_IMAGE_BYTES = 351120
DIAG_ORIGINAL_SHA256 = 'eb0abc54e14def9d7f6e6390f5ecd07a8cf280055610ff2b117f921594c2e67d'


def is_wsl():
    release = Path('/proc/sys/kernel/osrelease')
    return sys.platform == 'linux' and release.is_file() and (
        'microsoft' in release.read_text(encoding='ascii').lower())


def uses_windows_programmer():
    return is_wsl() or sys.platform == 'win32'


PROGRAMMER = ((ROOT.parent / 'bin' / WINDOWS_FILENAME).resolve() if uses_windows_programmer()
              else Path(shutil.which('openFPGALoader') or 'openFPGALoader'))
REFERENCE_PROGRAMMER = False


def select_reference_programmer():
    # Historical acceptance must use the same executable for detection and writes.
    global PROGRAMMER, REFERENCE_PROGRAMMER
    REFERENCE_PROGRAMMER = True
    if uses_windows_programmer():
        PROGRAMMER = (ROOT.parent / 'bin' / REFERENCE_WINDOWS_FILENAME).resolve()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


# Release identities are independent of the editable inventory. A regenerated
# manifest must not authorize a different image or the historical FWTN primary.
PACKAGED = {
    'primary': ('fpga_ulx5m_gs_bootloader.bit', 421539,
                'a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5'),
    'secondary': ('fpga_ulx5m_gs_runtime.bit', 340730,
                  '940224921daf7de0eabb9bf421d85641fce1659481208a60694de8d069bf92dc'),
}


def packaged_image(role):
    name, size, expected = PACKAGED[role]
    directory = ROOT.parent / 'bin'
    manifest = directory / 'INVENTORY.sha256'
    matches = [line.partition('  ')[0] for line in manifest.read_text(encoding='utf-8').splitlines()
               if line.partition('  ')[2] == name]
    require(matches == [expected], 'missing, duplicate or invalid release inventory entry: ' + name)
    image = (directory / name).read_bytes()
    require(len(image) == size and digest(image) == expected and
            image[:4] == bytes.fromhex('d901ed96'), 'packaged image does not match trusted release: ' + name)
    return image


def candidate(runtime_primary=False):
    stamp = json.loads(STAMP.read_text(encoding='ascii'))
    seed = stamp['seed']
    require(type(seed) is int and seed >= 0, 'invalid build seed')
    image = BIT.read_bytes()
    require(10000 <= len(image) <= PRIMARY_SIZE,
            'packed bitstream does not fit the 512 KiB primary partition')
    profile = 'FWTF-RUNTIME' if runtime_primary else 'FWTF'
    require(stamp.get('profile') == profile,
            'primary installation requires an explicit FWTF full-image build receipt')
    require(stamp['sha256'] == digest(image), 'candidate does not match build.ok')
    # Invoke the existing canonical qualifier (includes command ROM, timing,
    # source fingerprints and flash pinout). Never substitute sweep results.
    command = ['make', '-f', 'Makefile.ulx5m-gs', 'qualify',
               'SEED=%d' % seed, 'DFU_FULL_IMAGE=1']
    if runtime_primary:
        command.append('RUNTIME_WINDOW=1')
    subprocess.run(command, cwd=ROOT, check=True)
    require(BIT.read_bytes() == image and json.loads(STAMP.read_text(encoding='ascii')) == stamp,
            'primary image or receipt changed during qualification')
    return image, seed


def diagnostic_candidate(artifact):
    data = Path(artifact).read_bytes()
    require(digest(data) == DIAG_ARCHIVE_SHA256,
            'diagnostic archive differs from independently verified CI artifact')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        image = archive.read('top_ulx5m_gs_bootloader-STARTUP-DIAGNOSTIC.bit')
        receipt = json.loads(archive.read('build.ok'))
    require(len(image) == DIAG_IMAGE_BYTES and digest(image) == DIAG_IMAGE_SHA256 and
            image.startswith(bytes.fromhex('d901ed96')),
            'diagnostic image identity invalid')
    require(receipt == {'seed': 160, 'profile': 'FWTF-RUNTIME-STARTUP-DIAG',
                        'sha256': DIAG_IMAGE_SHA256},
            'diagnostic build receipt mismatch')
    return image, 160


def expected_flash(original, image, factory=False):
    require(len(original) == FLASH_SIZE, 'expected 4 MiB pre-install dump')
    require(10000 <= len(image) <= PRIMARY_SIZE, 'invalid primary size')
    if not factory:
        require(any(b != 0xff for b in original[SECONDARY:SECONDARY + 256]),
                'secondary at 0x201000 appears erased; refusing primary update')
    return image.ljust(PRIMARY_SIZE, b'\xff') + original[PRIMARY_SIZE:]


def safe_session(path):
    session = Path(path).resolve()
    require(session.parent == BUILD.resolve() and session.name.startswith('flash-install-'),
            'recovery session must be directly under build-ulx5m-gs/flash-install-*')
    return session


def factory_flash_kind(data):
    require(len(data) == FLASH_SIZE, 'expected 4 MiB flash reference')
    if data == b'\xff' * FLASH_SIZE:
        return 'ERASED'
    require(data.startswith(bytes.fromhex('d901ed96')),
            'unrecognized primary contents; explicit recovery analysis required')
    return 'GATEMATE'


def load_backups(session):
    meta = json.loads((session / 'manifest.json').read_text(encoding='ascii'))
    a = (session / 'flash-before-a.bin').read_bytes()
    b = (session / 'flash-before-b.bin').read_bytes()
    require(len(a) == FLASH_SIZE and a == b, 'full-chip recovery backups differ')
    if 'native_sha256' in meta:
        native = (session / 'flash-before-native.bin').read_bytes()
        require(native == a and digest(native) == meta['native_sha256'],
                'independent native SPI backup differs from retained JTAG backups')
        require(factory_flash_kind(a) == meta.get('initial_flash'),
                'initial flash classification differs from manifest')
    else:
        require(a[:4] == bytes.fromhex('d901ed96'),
                'recovery backup has invalid GateMate sync; possible shifted JTAG read')
    require(digest(a) == meta['original_sha256'], 'recovery backup checksum mismatch')
    return a, meta


def toolpath(path):
    if not is_wsl():
        return str(path.resolve())
    return subprocess.check_output(['wslpath', '-w', str(path.resolve())],
                                   text=True).strip()


def clean_programmer_output(output):
    # Progress uses carriage returns and may include terminal color escapes.
    return re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', output)


def require_clean_output(output):
    text = clean_programmer_output(output)
    # The programmer can report an error but still return exit status zero.
    for line in text.splitlines():
        if re.search(r"\b(error|failed|failure|unable|timeout|timed out|cannot|can't|short read)\b",
                     line, re.IGNORECASE):
            raise ValueError('openFPGALoader reported an error: ' + line.strip())


def require_transfer_complete(output):
    require_clean_output(output)
    text = clean_programmer_output(output)
    require('100.00%' in text and any(line.strip() == 'Done' for line in text.splitlines()),
            'openFPGALoader did not report a complete transfer')


def jtag(*options, capture=False, log=None):
    require(PROGRAMMER.is_file(), 'openFPGALoader missing: %s' % PROGRAMMER)
    cmd = [str(PROGRAMMER), '-c', 'tigard', '--freq', '1000k', *options]
    if not capture or log is None:
        print('[JTAG]', ' '.join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, errors='replace')
    if log is not None:
        with log.open('a', encoding='utf-8') as stream:
            stream.write('[JTAG] ' + subprocess.list2cmdline(cmd) + '\n')
            stream.write(result.stdout + '\n[EXIT] %d\n' % result.returncode)
    try:
        result.check_returncode()
        require_clean_output(result.stdout)
        if '--dump-flash' in options or '-m' in options:
            require_transfer_complete(result.stdout)
    except (ValueError, subprocess.CalledProcessError):
        print(result.stdout, end='', flush=True)
        if log is not None:
            print('[LOG]', log, flush=True)
        raise
    if not capture or log is None:
        print(result.stdout, end='', flush=True)
    return result.stdout


def require_flash_id(output, offset):
    # An unknown JEDEC ID does not make openFPGALoader v1.2.0 fail a dump.
    # Reject shifted IDs before accepting any chunk as a recovery backup.
    require_clean_output(output)
    values = {}
    for line in clean_programmer_output(output).splitlines():
        key, sep, value = line.partition(':')
        if sep and value.strip():
            key = key.strip().lower()
            if key in ('read flash jedec id', 'jedec id', 'memory type',
                       'memory capacity'):
                try:
                    parsed = int(value.strip().split()[0], 16)
                except ValueError as exc:
                    raise ValueError('Malformed JTAG flash JEDEC field at offset 0x%06x' % offset) from exc
                require(key not in values or values[key] == parsed,
                        'Conflicting JTAG flash JEDEC field at offset 0x%06x' % offset)
                values[key] = parsed
    full = values.get('read flash jedec id')
    short = values.get('jedec id')
    detail = (short, values.get('memory type'), values.get('memory capacity'))
    recognized = (full == 0x1f4216 or short == 0x1f4216 or detail == (0x1f, 0x42, 0x16))
    recognized = (recognized and full in (None, 0x1f4216) and
                  (short is None or short == 0x1f4216 or detail == (0x1f, 0x42, 0x16)) and
                  values.get('memory type') in (None, 0x42) and
                  values.get('memory capacity') in (None, 0x16))
    require(recognized, 'invalid JTAG flash JEDEC ID at offset 0x%06x; '
            'possible one-bit receive shift; refusing dump' % offset)


def detect():
    if is_wsl():
        windows_root = toolpath(ROOT)
        require(len(windows_root) >= 3 and windows_root[0].isascii() and
                windows_root[0].isalpha() and windows_root[1:3] == ':\\',
                'under WSL use a repository on a Windows-mounted drive')
    version = verify_programmer(PROGRAMMER, windows=uses_windows_programmer(),
                                reference=REFERENCE_PROGRAMMER)
    print('[PROGRAMMER PATH]', PROGRAMMER, flush=True)
    print('[PROGRAMMER]', version, flush=True)
    cmd = [str(PROGRAMMER), '-c', 'tigard', '--freq', '1000k', '--detect']
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                            check=True)
    print(result.stdout, end='')
    require_clean_output(result.stdout + result.stderr)
    require('0x20000001' in (result.stdout + result.stderr).lower(),
            'incorrect/missing GateMate JTAG IDCODE; do not write flash')


def dump(path, reference=None, *, require_geometry=False):
    # openFPGALoader v1.2.0 uses two variable-length stack buffers for a
    # single SPI read. A full-chip dump can exhaust the Windows stack.
    # Read bounded, offset-addressed chunks and publish the result only
    # after every chunk has the expected length.
    part = path.with_name(path.name + '.partial')
    chunk = path.with_name(path.name + '.chunk')
    for temp in (part, chunk):
        if temp.exists():
            temp.unlink()
    if path.exists():
        path.unlink()
    require(reference is None or len(reference) == FLASH_SIZE, 'Invalid full-chip reference length')
    log = path.parent / 'jtag.log'
    print('[READ] %s; programmer log: %s' % (path.name, log), flush=True)
    try:
        with part.open('xb') as out:
            for offset in range(0, FLASH_SIZE, FLASH_READ_CHUNK):
                length = min(FLASH_READ_CHUNK, FLASH_SIZE - offset)
                try:
                    require(not chunk.exists(), 'Unexpected stale flash chunk: %s' % chunk)
                    output = jtag('--dump-flash', '--file-size', str(length), '-o',
                                  str(offset), toolpath(chunk), capture=True, log=log)
                    require_flash_id(output, offset)
                    if require_geometry:
                        geometry = re.findall(r'^\s*(?:Read Flash\s+)?Detected:[ \t]*(.+?)[ \t]*$',
                                              clean_programmer_output(output), re.MULTILINE | re.IGNORECASE)
                        require(geometry and all(re.fullmatch(r'Renesas\s+AT25QL321\s+64\s+sectors'
                                                              r'\s+size:\s+32Mb', value, re.IGNORECASE)
                                                 for value in geometry),
                                'Expected AT25QL321 with 64 sectors and 4 MiB at offset 0x%06x' % offset)
                except subprocess.CalledProcessError as exc:
                    raise ValueError('flash dump failed at offset 0x%06x (exit %d)' %
                                     (offset, exc.returncode)) from exc
                require(chunk.is_file() and chunk.stat().st_size == length,
                        'flash read failed at offset 0x%06x: expected %d bytes' %
                        (offset, length))
                with chunk.open('rb') as source:
                    data = source.read()
                require(len(data) == length,
                        'short flash read at offset 0x%06x' % offset)
                if reference is not None:
                    expected = reference[offset:offset + length]
                    if data != expected:
                        first = next(i for i, (actual, wanted) in enumerate(zip(data, expected))
                                     if actual != wanted)
                        raise ValueError('JTAG chunk differs from independent native SPI at offset 0x%06x; '
                                         'first differing byte 0x%06x: got %02x, expected %02x; '
                                         'stopping immediately' % (offset, offset + first,
                                                                  data[first], expected[first]))
                with log.open('a', encoding='utf-8') as stream:
                    stream.write('[VERIFIED] %s offset=0x%06x bytes=%d SHA256=%s%s\n' %
                                 (path.name, offset, length, digest(data),
                                  ' native-match' if reference is not None else ''))
                out.write(data)
                chunk.unlink()
                if (offset + length) % 0x100000 == 0 or offset + length == FLASH_SIZE:
                    print('[READ] %s: %d/%d flash bytes%s' %
                          (path.name, offset + length, FLASH_SIZE,
                           ' match native SPI' if reference is not None else ''), flush=True)
            out.flush()
            os.fsync(out.fileno())
        require(part.stat().st_size == FLASH_SIZE,
                'incomplete 4 MiB flash backup: %s' % path)
        part.replace(path)
        return path.read_bytes()
    finally:
        for temp in (part, chunk):
            if temp.exists():
                temp.unlink()


def program(path):
    require(path.stat().st_size == PRIMARY_SIZE,
            'refusing to write anything other than exactly 512 KiB')
    jtag('-f', '-o', '0', toolpath(path), log=path.parent / 'jtag.log')


def unique_session():
    name = 'flash-install-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    session = BUILD / name
    session.mkdir(parents=True, exist_ok=False)
    return session


def backup(session, native=None):
    if native is not None:
        a = dump(session / 'flash-before-a.bin', reference=native)
        require(a == native, 'JTAG backups differ from independent native SPI read; no write performed')
        b = dump(session / 'flash-before-b.bin', reference=native)
    else:
        a = dump(session / 'flash-before-a.bin')
        b = dump(session / 'flash-before-b.bin')
    require(a == b, 'the two complete flash reads differ; no write performed')
    if native is not None:
        require(b == native, 'JTAG backups differ from independent native SPI read; no write performed')
        print('[PASS] Initial flash:', factory_flash_kind(a))
        (session / 'flash-before-native.bin').write_bytes(native)
    else:
        require(a[:4] == bytes.fromhex('d901ed96'),
                'primary has invalid GateMate sync; possible shifted JTAG read')
        require(any(v != 0xff for v in a[:256]), 'primary appears erased; do not install')
    print('[PASS] matching 4 MiB pre-install dumps:', digest(a))
    return a


def save_manifest(session, original, image, seed, native=None):
    record = {
        'flash_bytes': FLASH_SIZE,
        'primary_bytes': PRIMARY_SIZE,
        'secondary_address': SECONDARY,
        'seed': seed,
        'image_bytes': len(image),
        'image_sha256': digest(image),
        'original_sha256': digest(original),
        'state': 'BACKED_UP_NOT_WRITTEN',
    }
    if native is not None:
        record['native_sha256'] = digest(native)
        record['initial_flash'] = factory_flash_kind(original)
    (session / 'manifest.json').write_text(
        json.dumps(record, indent=2, sort_keys=True) + '\n', encoding='ascii')
    return record


def state(session, record, value):
    record['state'] = value
    (session / 'manifest.json').write_text(
        json.dumps(record, indent=2, sort_keys=True) + '\n', encoding='ascii')


def install(runtime_primary=False, packaged=False, expected_sha256=None, auto_rollback=True,
            native_reference=None, native_sha256=None, inspect_only=False,
            startup_diagnostic=None):
    if startup_diagnostic is not None:
        require(runtime_primary and not packaged and not auto_rollback and not inspect_only and
                expected_sha256 == DIAG_IMAGE_SHA256 and native_reference is not None and
                native_sha256 == DIAG_ORIGINAL_SHA256,
                'diagnostic requires exact candidate, verified original full flash and explicit recovery')
        image, seed = diagnostic_candidate(startup_diagnostic)
    elif packaged:
        require(runtime_primary, 'packaged primary requires FWTF-RUNTIME profile')
        image, seed = packaged_image('primary'), 160
    else:
        image, seed = candidate(runtime_primary=True) if runtime_primary else candidate()
    if expected_sha256 is not None:
        require(digest(image) == expected_sha256, 'primary differs from authorized SRAM-tested SHA256')
    native = None
    if native_reference is not None:
        require(runtime_primary and not auto_rollback and expected_sha256 is not None,
                'factory provisioning requires a tested runtime primary and explicit recovery')
        native = Path(native_reference).read_bytes()
        require(digest(native) == native_sha256, 'native SPI reference SHA256 mismatch')
        factory_flash_kind(native)
    require(not inspect_only or native is not None, 'factory inspection requires native SPI reference')
    detect()
    session = unique_session()
    print('[RECOVERY] Session:', session, flush=True)
    original = backup(session, native)
    expected = expected_flash(original, image, factory=native is not None and startup_diagnostic is None)
    record = save_manifest(session, original, image, seed, native)
    # Verify the retained files, not just the in-memory readbacks, before any write.
    retained, _ = load_backups(session)
    require(retained == original, 'retained recovery backups changed; no write performed')
    if inspect_only:
        print('[PASS] Factory flash inspection and three matching full-chip reads; no write performed')
        return
    payload = session / 'primary-new.bin'
    payload.write_bytes(expected[:PRIMARY_SIZE])
    require(payload.read_bytes() == expected[:PRIMARY_SIZE], 'primary payload differs from authorized image')
    print('[READY] Only 0x000000..0x07ffff may change; flash at/after 0x080000 is protected')
    print('[READY] New image: %d bytes SHA256 %s' % (len(image), digest(image)))
    print('[READY] Recovery backups are retained at', session, flush=True)
    state(session, record, 'WRITE_ATTEMPTED')
    try:
        program(payload)
        after = dump(session / 'flash-after.bin')
        if after == expected:
            state(session, record, 'INSTALLED_FULL_CHIP_VERIFIED')
            print('[PASS] Full 4 MiB readback matches expected; non-primary bytes unchanged')
            print('[PASS] Primary SHA256:', digest(after[:PRIMARY_SIZE]))
            print('[RECOVERY] Backup:', session)
            return
        if after[PRIMARY_SIZE:] != original[PRIMARY_SIZE:]:
            state(session, record, 'RECOVERY_REQUIRED_PROTECTED_REGION_CHANGED')
            print('[CRITICAL] Protected flash region changed; refusing any further automatic writes',
                  file=sys.stderr)
            raise RuntimeError('Protected region differs; recovery requires separate analysis: %s' % session)
        raise ValueError('primary verification mismatch')
    except (subprocess.CalledProcessError, OSError, ValueError) as exc:
        print('[FAIL] install incomplete:', exc, file=sys.stderr, flush=True)
        if not auto_rollback:
            state(session, record, 'RECOVERY_REQUIRED')
            raise ValueError('primary installation failed; no automatic rollback; retain recovery files at %s' % session) from exc
        print('[RECOVERY] Attempting rollback of original 512 KiB primary', flush=True)
        old = session / 'primary-original.bin'
        old.write_bytes(original[:PRIMARY_SIZE])
        try:
            detect()
            program(old)
            recovered = dump(session / 'flash-rollback-check.bin')
            require(recovered == original, 'full-chip recovery verification mismatch')
            state(session, record, 'ROLLED_BACK_FULL_CHIP_VERIFIED')
            print('[PASS] Full 4 MiB flash restored and verified')
        except (subprocess.CalledProcessError, OSError, ValueError) as restore_exc:
            state(session, record, 'RECOVERY_REQUIRED')
            raise ValueError('INSTALL FAILED; AUTOMATIC ROLLBACK FAILED: %s; '
                             'recovery files at %s' % (restore_exc, session)) from restore_exc
        raise ValueError('install failed but original flash was restored: %s' % exc) from exc


def restore(session):
    session = safe_session(session)
    original, record = load_backups(session)
    detect()
    now = dump(session / 'flash-before-restore.bin')
    if now == original:
        print('[PASS] Original 4 MiB flash already installed; no write needed')
        return
    require(now[PRIMARY_SIZE:] == original[PRIMARY_SIZE:],
            'protected flash differs from backup; refusing primary-only restore')
    old = session / 'primary-original.bin'
    old.write_bytes(original[:PRIMARY_SIZE])
    state(session, record, 'ROLLBACK_WRITE_ATTEMPTED')
    program(old)
    recovered = dump(session / 'flash-rollback-check.bin')
    require(recovered == original, 'rollback full-chip readback mismatch; recovery still required')
    state(session, record, 'ROLLED_BACK_FULL_CHIP_VERIFIED')
    print('[PASS] Original 4 MiB flash restored byte-for-byte')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference-programmer', action='store_true',
                   help='use the pinned stock programmer for historical acceptance')
    modes = p.add_subparsers(dest='mode', required=True)
    preflight_parser = modes.add_parser('preflight', help='Offline qualify local bitstream, no hardware access')
    preflight_parser.add_argument('--runtime-primary', action='store_true')
    preflight_parser.add_argument('--packaged', action='store_true', help='use the pinned release primary')
    install_parser = modes.add_parser('install', help='Back up, guarded-write, verify and roll back on failure')
    install_parser.add_argument('--confirm', required=True)
    install_parser.add_argument('--runtime-primary', action='store_true')
    install_parser.add_argument('--packaged', action='store_true')
    install_parser.add_argument('--expected-sha256', help='bind the write to the tested image')
    install_parser.add_argument('--no-auto-rollback', action='store_true', help='stop after a failed write')
    install_parser.add_argument('--native-reference', type=Path, help='independent full-chip native SPI read')
    install_parser.add_argument('--native-sha256', help='SHA256 of independent native SPI read')
    install_parser.add_argument('--inspect-only', action='store_true', help='verify factory backups without writing')
    diagnostic_preflight = modes.add_parser('diagnostic-preflight', help='Verify exact CI diagnostic artifact offline')
    diagnostic_preflight.add_argument('--artifact', type=Path, required=True)
    diagnostic_install = modes.add_parser('diagnostic-install', help='Temporarily replace only the primary from pinned CI artifact')
    diagnostic_install.add_argument('--artifact', type=Path, required=True)
    diagnostic_install.add_argument('--native-reference', type=Path, required=True)
    diagnostic_install.add_argument('--confirm', required=True)
    restore_parser = modes.add_parser('restore', help='Restore from retained full-chip backups')
    restore_parser.add_argument('--session', required=True)
    restore_parser.add_argument('--confirm', required=True)
    args = p.parse_args(argv)
    try:
        if args.reference_programmer:
            select_reference_programmer()
        if args.mode == 'preflight':
            if args.packaged:
                require(args.runtime_primary, 'packaged primary requires --runtime-primary')
                image, seed = packaged_image('primary'), 160
            else:
                image, seed = candidate(runtime_primary=True) if args.runtime_primary else candidate()
            print('[PASS] Offline-qualified seed %d: %d bytes; SHA256 %s' %
                  (seed, len(image), digest(image)))
            print('[SAFETY] No hardware was accessed')
        elif args.mode == 'diagnostic-preflight':
            image, seed = diagnostic_candidate(args.artifact)
            print('[PASS] Diagnostic seed %d: %d bytes; SHA256 %s' %
                  (seed, len(image), digest(image)))
            print('[SAFETY] No hardware was accessed')
        elif args.mode == 'diagnostic-install':
            require(args.confirm == CONFIRM_DIAGNOSTIC, 'explicit diagnostic authorization missing')
            install(runtime_primary=True, expected_sha256=DIAG_IMAGE_SHA256,
                    auto_rollback=False, native_reference=args.native_reference,
                    native_sha256=DIAG_ORIGINAL_SHA256, startup_diagnostic=args.artifact)
        elif args.mode == 'install':
            expected = CONFIRM_RUNTIME_INSTALL if args.runtime_primary else CONFIRM_INSTALL
            require(args.confirm == expected or (args.inspect_only and args.confirm == 'READ-ONLY'),
                    'explicit install authorization missing')
            require((args.native_reference is None) == (args.native_sha256 is None),
                    'native reference and SHA256 must be supplied together')
            require(not args.inspect_only or args.native_reference is not None,
                    'factory inspection requires a native reference')
            if args.packaged or args.no_auto_rollback or args.expected_sha256 is not None or args.native_reference is not None:
                require(args.expected_sha256 is not None and len(args.expected_sha256) == 64 and
                        all(c in '0123456789abcdef' for c in args.expected_sha256),
                        'exact authorized primary SHA256 required')
                require(not args.packaged or args.no_auto_rollback,
                        'packaged installation requires explicit recovery after failure')
                install(runtime_primary=args.runtime_primary, packaged=args.packaged,
                        expected_sha256=args.expected_sha256, auto_rollback=not args.no_auto_rollback,
                        native_reference=args.native_reference, native_sha256=args.native_sha256,
                        inspect_only=args.inspect_only)
            elif args.runtime_primary:
                install(runtime_primary=True)
            else:
                install()
        else:
            require(args.confirm == CONFIRM_RESTORE, 'explicit rollback authorization missing')
            restore(args.session)
    except (OSError, ValueError, subprocess.CalledProcessError, KeyError,
            TypeError, RuntimeError) as exc:
        print('[FAIL]', exc, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
