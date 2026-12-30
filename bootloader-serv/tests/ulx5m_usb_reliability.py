#!/usr/bin/env python3
"""Strict USB reliability stress on an already qualified ULX5M-GS (native Linux)."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import struct
import sys
import time

from ulx5m_runtime import (VID, PID, PRIMARY_REVISION, RUNTIME_REVISION,
                           check_interface, claim, control_transfer, device_path)

TRANSFERS = 10000
SECONDS = 3600
READS = 100
FLASH_SIZE = 0x400000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_evidence(evidence, role, reference):
    """Validate an operator's qualification record, not the hardware itself."""
    for key in ('source_sha', 'primary_sha256', 'runtime_sha256', 'flash_sha256'):
        require(isinstance(evidence.get(key), str) and
                re.fullmatch('[0-9a-f]{40}' if key == 'source_sha' else '[0-9a-f]{64}',
                             evidence[key]), 'Missing or invalid ' + key)
    require(evidence.get('direct_usb') is True and
            evidence.get('claim_fix_verified') is True and
            evidence.get('startup_passed') is True and
            type(evidence.get('cold_boots_passed')) is int and
            evidence['cold_boots_passed'] >= 10, 'Startup/direct USB/claim prerequisites not met')
    if role == 'primary':
        require(reference is not None and len(reference) == FLASH_SIZE and
                hashlib.sha256(reference).hexdigest() == evidence['flash_sha256'],
                'Expected independently verified 4 MiB flash reference')


def primary_status(device):
    report = bytes(control_transfer(device, 0xc0, 0x5d, 0, 0, 24, timeout=1000))
    require(len(report) == 24 and report[:4] == b'FWTF' and
            struct.unpack_from('<5I', report, 4) == (0, 0, 0, 0, 0),
            'Primary writer is not freshly disarmed')
    jedec = bytes(control_transfer(device, 0xc0, 0x5a, 0, 0, 8, timeout=1000))
    require(len(jedec) == 8 and jedec[:7] == b'A251\x1f\x42\x16' and
            not jedec[7] & 3, 'Unexpected JEDEC or flash busy/write-enabled')


def stress(device, role, reference, *, transfers=TRANSFERS, seconds=SECONDS,
           reads=READS):
    """One device handle; never rediscover or retry a failing transfer."""
    primary = role == 'primary'
    revision = PRIMARY_REVISION if primary else RUNTIME_REVISION
    require(device.bcdDevice == revision, 'Unexpected device revision for ' + role)
    print('[USB] role=%s port=%r address=%s revision=%04x' %
          (role, device_path(device), device.address, revision), flush=True)
    if primary:
        claim(device)
        primary_status(device)
    else:
        check_interface(device, 1)
        device.set_configuration()
    expected = b'\x02' if primary else b'\x00'
    start = last = time.monotonic()
    count = completed_reads = 0
    try:
        while count < transfers or time.monotonic() - start < seconds:
            state = bytes(control_transfer(device, 0xa1, 5, 0, 0, 1, timeout=1000))
            require(state == expected, 'Unexpected GETSTATE response: %r' % state)
            count += 1
            if primary and completed_reads < reads and count >= (
                    (completed_reads + 1) * transfers // reads):
                # Spread aligned 32-byte samples from start to end of flash.
                address = ((FLASH_SIZE // 32 - 1) * completed_reads // max(1, reads - 1)) * 32
                data = bytes(control_transfer(device, 0xc0, 0x5b, address & 0xffff,
                                              address >> 16, 32, timeout=30000))
                require(data == reference[address:address + 32],
                        'Flash mismatch at 0x%06x' % address)
                completed_reads += 1
            now = time.monotonic()
            if now - last >= 30:
                print('[USB] elapsed=%.1fs GETSTATE=%d flash_samples=%d' %
                      (now - start, count, completed_reads), flush=True)
                last = now
            time.sleep(0.1)
        if primary:
            primary_status(device)
            require(completed_reads == reads, 'Incomplete flash sampling')
    finally:
        print('[USB] elapsed=%.1fs GETSTATE=%d flash_samples=%d' %
              (time.monotonic() - start, count, completed_reads), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role', choices=('runtime', 'primary'), required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--reference', type=Path, help='Independent 4 MiB SPI dump (primary only)')
    args = parser.parse_args(argv)
    try:
        require(sys.platform == 'linux' and 'microsoft' not in
                platform.release().lower(), 'Use native Linux, not WSL')
        require((args.reference is not None) == (args.role == 'primary'),
                'Supply --reference for primary only')
        raw = args.evidence.read_bytes()
        evidence = json.loads(raw)
        reference = args.reference.read_bytes() if args.reference else None
        validate_evidence(evidence, args.role, reference)
        print('[EVIDENCE] SHA256=' + hashlib.sha256(raw).hexdigest(), flush=True)
        import usb.core
        import usb.util
        devices = list(usb.core.find(find_all=True, idVendor=VID, idProduct=PID))
        try:
            require(len(devices) == 1, 'Connect exactly one ULX5M-GS')
            stress(devices[0], args.role, reference)
        finally:
            for device in devices:
                usb.util.dispose_resources(device)
        print('[PASS] Host transfer stress only; review kernel logs; PLL/reset attribution is separate')
        return 0
    except (OSError, ValueError, ImportError, KeyError, TypeError, AttributeError) as exc:
        print('[STOP] %s' % exc, file=sys.stderr, flush=True)
        return 1
    except KeyboardInterrupt:
        print('[STOP] Interrupted; not qualified', file=sys.stderr)
        return 130


if __name__ == '__main__':
    sys.exit(main())
