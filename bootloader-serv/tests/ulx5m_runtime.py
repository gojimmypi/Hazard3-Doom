#!/usr/bin/env python3
"""Offline runtime return-ROM qualification and explicit USB-only DFU entry."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from cfgcmd_codec import CMD_CHG_STATUS, CMD_CFGRST, CMD_JUMP, packet, parse_commands
from ulx5m_bootloader import (BOOTSTRAP, cells_by_type, check_usb_pll, pin,
                              routed_clocks, sha, validate_manifest)

VID, PID = 0x1d50, 0x614b  # inherited, bench-only identity
RUNTIME_REVISION, PRIMARY_REVISION = 0x0100, 0x0002
PRIMARY_ADDR = 0
USB_RETRY_EXIT = 75  # Distinct from argparse usage errors (2).


def derive_return(image):
    """Require a packed reconfig image whose hardware boot target is primary.

    Use the same 27-byte CHG_STATUS/execute waveform as the existing primary.
    The packed JUMP sets the target before the fabric runs; do not insert a
    second JUMP in the runtime stream or accept an arbitrary target address.
    """
    if not 256 <= len(image) <= 0x400000 - 0x201000:
        raise ValueError('runtime secondary length outside application partition')
    if image[:4] != bytes.fromhex('d901ed96'):
        raise ValueError('runtime secondary synchronization missing')
    records = parse_commands(image)  # validates CRCs of the terminal commands
    if len(records) < 3 or [record[1] for record in records[-3:]] != [
            CMD_CHG_STATUS, CMD_CFGRST, CMD_JUMP]:
        raise ValueError('runtime secondary requires terminal status/reset/jump')
    if any(record[1] == CMD_JUMP for record in records[:-1]):
        raise ValueError('unexpected earlier JUMP')
    if records[-1][2] != PRIMARY_ADDR.to_bytes(4, 'little') or records[-2][2] != b'\x00':
        raise ValueError('runtime secondary must return to primary address zero')
    status = bytearray(records[-3][2])
    if len(status) != 12 or status[0] & 0x0c != 0x0c or status[1] != 0x10:
        raise ValueError('runtime secondary requires SPI-active reconfig status')
    # Disable fabric configuration access, retain SPI-active reconfiguration,
    # and enable the autonomous configuration clock, as in the primary ROM.
    status[0] &= ~0x08
    status[2] &= ~0x08
    status[4] |= 0x04
    status[5] |= 0x01
    return packet(CMD_CHG_STATUS, bytes(status)) + b'\x00'*4 + b'\x33' + b'\x00'*4


def rom_text(frame):
    if len(frame) != 27:
        raise ValueError('expected 27 return command bytes')
    return ''.join('%02X\n' % value for value in frame)


def qualify(args):
    image = args.bit.read_bytes()
    if json.loads(args.stamp.read_text(encoding='ascii')) != {
            'sha256': sha(image), 'seed': args.seed}:
        raise ValueError('runtime build receipt is missing or stale')
    validate_manifest(args.source_sha.read_text(encoding='ascii'), args.inputs)
    if args.hex.read_text(encoding='ascii') != rom_text(derive_return(image)):
        raise ValueError('runtime command ROM differs from packed image')
    data = json.loads(args.json.read_text(encoding='utf-8'))
    ports = data['modules']['top_ulx5m_gs_runtime_secondary']['ports']
    if set(ports) != {'clk25', 'led_n', 'usb_dp', 'usb_dn', 'usb_pull_p'}:
        raise ValueError('unexpected runtime ports; flash access is prohibited')
    if (ports['clk25']['direction'] != 'input' or
            ports['led_n']['direction'] != 'output' or
            len(ports['led_n']['bits']) != 8) or any(ports[name]['direction'] != 'inout'
            for name in ('usb_dp', 'usb_dn', 'usb_pull_p')):
        raise ValueError('runtime LED or USB ports missing')
    cfg, pll = cells_by_type(data, 'CC_CFG_CTRL'), check_usb_pll(data)
    bufg, ibuf = cells_by_type(data, 'CC_BUFG'), cells_by_type(data, 'CC_IBUF')
    if len(cfg) != 1 or len(pll) != 1:
        raise ValueError('runtime requires one CFG controller and one USB PLL')
    ref = pin(pll[0][1], 'CLK_REF')
    if not any(pin(c, 'Y') == ref for _, c in ibuf) or not any(
            pin(c, 'I') == ref and pin(c, 'O') == pin(cfg[0][1], 'CLK') for _, c in bufg):
        raise ValueError('runtime CFG clock must be independent of USB PLL')
    if not any(pin(c, 'I') == pin(pll[0][1], 'CLK0') for _, c in bufg):
        raise ValueError('USB PLL has no global clock buffer')
    log = args.pnr_log.read_text(encoding='utf-8')
    if not re.search(r"constraining clock net 'clk25' to 25\.00 MHz", log, re.I):
        raise ValueError('runtime external oscillator constraint missing')
    clocks = routed_clocks(log)
    if not clocks or any(result != 'PASS' or actual < required
                         for actual, result, required in clocks):
        raise ValueError('runtime routed timing failed')
    for required in (25.0, 48.0):
        if not any(abs(c[2] - required) < 0.01 for c in clocks):
            raise ValueError('runtime %.0f MHz timing report missing' % required)
    pads = ('IO_SB_A0', 'IO_SB_B0', 'IO_SB_A1', 'IO_SB_B1',
            'IO_SB_B2', 'IO_SB_A2', 'IO_SB_B3', 'IO_SB_A3')
    for i, pad in enumerate(pads):
        # Match the routed LED cell, not merely the presence of its pad.
        suffix = r'led_n(?:_0|\[0\])?' if i == 0 else r'led_n(?:_%d|\[%d\])' % (i, i)
        if not re.search(r"Constraining '[^']*\." + suffix + r"' to pad '" + pad + "'", log):
            raise ValueError('runtime LED pin changed or unconstrained: D%d' % i)
    for cell, pad in (('dp_iobuf', 'IO_EA_A1'), ('dn_iobuf', 'IO_EA_B1'),
                      ('attach_i', 'IO_EA_A2')):
        if not re.search(r"Constraining '[^']*\." + cell + r"' to pad '" + pad + "'", log):
            raise ValueError('runtime USB pin changed or unconstrained: ' + cell)
    print('[PASS] runtime secondary %d bytes; SHA256 %s' % (len(image), sha(image)))
    print('[PASS] return target 0x000000; image-derived ROM and 25/48 MHz timing')
    print('[LIMIT] PACK-ONLY; USB detach and SPI-active return require board validation')


def device_path(device):
    """Match the same physical USB port across disconnect/re-enumeration."""
    bus, ports = getattr(device, 'bus', None), getattr(device, 'port_numbers', None)
    if bus is None or not ports:
        raise ValueError('USB backend does not expose a physical port path; refuse detach')
    return bus, tuple(ports)


def check_interface(device, protocol):
    intf = device[0][(0, 0)]
    if (intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol) != (
            0xfe, 1, protocol):
        raise ValueError('unexpected ULX5M DFU interface')


def control_transfer(device, request_type, request, value, index, data, timeout):
    """Report the exact failed request, without retrying or reopening USB."""
    try:
        return device.ctrl_transfer(request_type, request, value, index, data,
                                    timeout=timeout)
    except OSError as exc:
        length = data if isinstance(data, int) else len(data)
        print('[USB FAIL] bus=%s address=%s type=0x%02x request=0x%02x '
              'value=0x%04x index=0x%04x length=%d errno=%s backend=%s: %s' %
              (getattr(device, 'bus', None), getattr(device, 'address', None),
               request_type, request, value, index, length, exc.errno,
               getattr(exc, 'backend_error_code', None), exc),
              file=sys.stderr, flush=True)
        raise


def claim(device, *, allow_download_idle=False):
    if device.bcdDevice != PRIMARY_REVISION:
        if device.bcdDevice == RUNTIME_REVISION:
            raise ValueError('runtime REV_0100 is active; use enter-dfu, not claim')
        raise ValueError('unsupported USB revision REV_%04X; not the opt-in claim-capable primary' % device.bcdDevice)
    check_interface(device, 2)
    device.set_configuration()
    if control_transfer(device, 0x40, 0x70, 0x554c, 0, b'', timeout=1000) != 0:
        raise ValueError('unexpected primary claim response')
    # A successful GETSTATE independently verifies that DFU traffic is admitted.
    state = bytes(control_transfer(device, 0xa1, 5, 0, 0, 1, timeout=1000))
    # After FINISH the stream can remain dfuDNLOAD_IDLE. Only a read-only
    # factory snapshot may admit this state, and it must check writer phase 2.
    allowed = (b'\x02', b'\x05') if allow_download_idle else (b'\x02',)
    if state not in allowed:
        raise ValueError('primary not in dfuIDLE after claim: %r' % state)
    return state


def trace(verbose, message):
    if verbose:
        print('[USB] ' + message, flush=True)


def detach_runtime(find_devices, dispose):
    devices = list(find_devices())
    if not devices:
        raise ValueError('no matching ULX5M USB device; check power and native USB connection')
    if len(devices) != 1:
        raise ValueError('multiple matching USB devices; connect exactly one ULX5M before DETACH')
    runtime = devices[0]
    try:
        if runtime.bcdDevice == PRIMARY_REVISION:
            raise ValueError('primary REV_0002 is already active; use claim, or power-cycle to runtime before DETACH')
        if runtime.bcdDevice != RUNTIME_REVISION:
            raise ValueError('unsupported USB revision REV_%04X; refuse DETACH' % runtime.bcdDevice)
        path = device_path(runtime)
        check_interface(runtime, 1)
        runtime.set_configuration()
        state = bytes(runtime.ctrl_transfer(0xa1, 5, 0, 0, 1, timeout=1000))
        if state != b'\x00':
            raise ValueError('runtime is not in appIDLE')
        if runtime.ctrl_transfer(0x21, 0, 1000, 0, b'', timeout=1000) != 0:
            raise ValueError('unexpected DFU_DETACH response')
        return path
    finally:
        dispose(runtime)


def claim_returned_primary(find_devices, dispose, usb_error, path, verbose=False):
    devices = list(find_devices())
    if len(devices) > 1:
        raise ValueError('multiple matching USB devices; refuse claim')
    if not devices:
        trace(verbose, 'No matching device')
        return False
    device = devices[0]
    try:
        if device_path(device) != path:
            raise ValueError('device appeared on a different physical USB port')
        trace(verbose, 'REV_%04X at %r' % (device.bcdDevice, path))
        if device.bcdDevice == RUNTIME_REVISION:
            return False
        if device.bcdDevice != PRIMARY_REVISION:
            raise ValueError('unexpected USB device revision; refuse claim')
        try:
            claim(device)
        except usb_error as exc:
            # OS driver binding may still be settling; stay within timeout.
            trace(verbose, 'Primary USB not ready: %s' % exc)
            return False
        trace(verbose, 'Primary claimed in dfuIDLE')
        return True
    finally:
        dispose(device)


def parse_port_path(value):
    # The internal worker receives only the bus and port chain, never a USB address
    # (the address may change when the FPGA re-enumerates).
    path = json.loads(value)
    if (not isinstance(path, list) or len(path) != 2 or
            type(path[0]) is not int or path[0] < 0 or
            not isinstance(path[1], list) or not path[1] or
            any(type(port) is not int or port <= 0 for port in path[1])):
        raise ValueError('invalid physical USB port path')
    return path[0], tuple(path[1])


def fresh_windows_claim(path, remaining, verbose=False):
    # Windows libusb can retain the runtime descriptor across FPGA reconfiguration.
    # A fresh native Python process uses a fresh backend, while the existing
    # launcher supplies the repository DLL and its Windows DLL search directory.
    launcher = Path(__file__).resolve().parents[2] / 'scripts/factory-install-ulx5m-bootloader.py'
    command = [sys.executable, str(launcher), '_windows-usb', 'ulx5m_runtime.py',
               '_claim-returned-primary', json.dumps(path)]
    if verbose:
        command.append('--verbose')
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=remaining)
    except subprocess.TimeoutExpired as exc:
        raise ValueError('primary USB discovery timed out; recover with BTN2 if needed') from exc
    if verbose and result.stdout:
        print(result.stdout, end='', flush=True)
    # Only the worker's explicit retry result is transient. Other errors stop
    # immediately rather than retrying a mismatched device or invalid claim.
    if result.returncode == USB_RETRY_EXIT:
        return False
    if result.returncode != 0:
        raise ValueError('primary USB discovery failed: ' +
                         (result.stderr.strip() or result.stdout.strip() or
                          'exit status %d' % result.returncode))
    return True


def enter_dfu(find_devices, dispose, usb_error, timeout=30, verbose=False, fresh_claim=None):
    path = detach_runtime(find_devices, dispose)
    trace(verbose, 'DETACH sent at %r; runtime handle released' % (path,))
    start = time.monotonic()
    deadline = start + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        trace(verbose, 'Rediscovery at %.3fs after DETACH' % (timeout - remaining))
        if fresh_claim is not None:
            ready = fresh_claim(path, remaining, verbose)
        else:
            ready = claim_returned_primary(find_devices, dispose, usb_error, path, verbose)
        if ready:
            return
        time.sleep(min(0.1, max(0, deadline - time.monotonic())))
    raise ValueError('claim-capable primary did not enter DFU; recover with BTN2 if needed')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    b = modes.add_parser('bootstrap')
    b.add_argument('--hex', type=Path, required=True)
    d = modes.add_parser('derive')
    d.add_argument('--bit', type=Path, required=True)
    d.add_argument('--hex', type=Path, required=True)
    check = d.add_mutually_exclusive_group()
    check.add_argument('--check', action='store_true')
    check.add_argument('--check-convergence', action='store_true',
                       help='Return 3 only for a valid packed ROM mismatch during iterative build')
    q = modes.add_parser('qualify')
    for name in ('bit', 'hex', 'json', 'pnr-log', 'source-sha', 'stamp'):
        q.add_argument('--' + name, type=Path, required=True)
    q.add_argument('--seed', type=int, required=True)
    q.add_argument('--inputs', nargs='+', required=True)
    enter = modes.add_parser('enter-dfu', help='DETACH runtime, wait for same-port primary, claim DFU')
    enter.add_argument('--verbose', action='store_true', help='Trace USB discovery and claim attempts')
    worker = modes.add_parser('_claim-returned-primary', help='Internal same-port discovery worker')
    worker.add_argument('port_path', help='JSON bus and physical port chain')
    worker.add_argument('--verbose', action='store_true')
    modes.add_parser('claim-dfu', help='Claim an already enumerated opt-in primary')
    modes.add_parser('require-no-device', help='Require no matching USB device before SRAM load')
    args = parser.parse_args(argv)
    try:
        if args.mode == 'bootstrap':
            args.hex.write_text(rom_text(BOOTSTRAP), encoding='ascii')
        elif args.mode == 'derive':
            text = rom_text(derive_return(args.bit.read_bytes()))
            if args.check or args.check_convergence:
                if args.hex.read_text(encoding='ascii') != text:
                    if args.check_convergence:
                        print('[RETRY] packed runtime return ROM differs; rebuild with derived ROM')
                        return 3
                    raise ValueError('packed runtime return ROM differs')
            else:
                args.hex.write_text(text, encoding='ascii')
        elif args.mode == 'qualify':
            qualify(args)
        else:
            try:
                import usb.core
                import usb.util
            except ImportError as exc:
                raise ValueError('PyUSB and a working libusb backend are required') from exc

            def find_devices():
                return usb.core.find(find_all=True, idVendor=VID, idProduct=PID)

            if args.mode == 'require-no-device':
                devices = list(find_devices())
                for device in devices:
                    usb.util.dispose_resources(device)
                if devices:
                    raise ValueError('ULX5M USB already present before SRAM load; check SW1, power and other devices')
                print('[PASS] No matching USB device before SRAM load')
                return 0
            if args.mode == 'enter-dfu':
                # Linux retains in-process polling; WSL delegates here to native Windows.
                fresh = fresh_windows_claim if sys.platform == 'win32' else None
                enter_dfu(find_devices, usb.util.dispose_resources, usb.core.USBError,
                          verbose=args.verbose, fresh_claim=fresh)
            elif args.mode == '_claim-returned-primary':
                ready = claim_returned_primary(find_devices, usb.util.dispose_resources,
                                               usb.core.USBError, parse_port_path(args.port_path),
                                               args.verbose)
                return 0 if ready else USB_RETRY_EXIT
            else:
                devices = list(find_devices())
                if not devices:
                    raise ValueError('no matching ULX5M USB device; check power and native USB connection')
                if len(devices) != 1:
                    raise ValueError('multiple matching USB devices; connect exactly one claim-capable primary')
                try:
                    claim(devices[0])
                finally:
                    usb.util.dispose_resources(devices[0])
            print('[PASS] claim-capable primary in dfuIDLE; no flash commands issued')
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        print('[FAIL] %s' % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
