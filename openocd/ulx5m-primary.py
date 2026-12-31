"""Single-session ULX5M-GS V005 ID check or volatile primary load. No flash writer."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
IMAGE = Path('bin/fpga_ulx5m_gs_bootloader.bit')
SHA = 'a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5'


def run(load, port):
    if load:
        if not isinstance(port, str) or not re.fullmatch(r'[1-9][0-9]*-[1-9][0-9]*(?:\.[1-9][0-9]*)*', port):
            raise ValueError('Expected native Linux physical USB path BUS-PORT')
        import usb.core
        import usb.util
        sys.path.insert(0, str(ROOT / 'bootloader-serv/tests'))
        import ulx5m_runtime as runtime
        from ulx5m_dfu_update import status

        def devices():
            return list(usb.core.find(find_all=True, idVendor=runtime.VID, idProduct=runtime.PID))

        if devices():
            raise ValueError('Unexpected pre-existing USB identity; require clean startup')
    with tempfile.TemporaryDirectory() as tmp:
        if load:
            image = (ROOT / IMAGE).read_bytes()
            if hashlib.sha256(image).hexdigest() != SHA:
                raise ValueError('Unqualified primary')
            target = Path(tmp) / IMAGE
            target.parent.mkdir()
            target.write_bytes(image)
        cmd = ['openocd', '-s', str(ROOT / 'openocd'), '-c', 'gdb_port disabled; telnet_port disabled; tcl_port disabled',
               '-f', 'interface/ftdi/tigard.cfg', '-c', f'set volatile_primary {int(load)}',
               '-f', str(ROOT / 'openocd/ulx5m-primary.cfg')]
        subprocess.run(cmd, cwd=tmp, check=True, timeout=30)
    if not load:
        return
    # A single enumeration check within the 11.2 s claim window. No retries.
    time.sleep(4)
    device, = devices()
    try:
        bus, ports = runtime.device_path(device)
        if f"{bus}-" + '.'.join(map(str, ports)) != port:
            raise ValueError('Unexpected physical USB port')
        runtime.claim(device)  # Verifies revision 0002, DFU interface and dfuIDLE.
        if status(device) != (0, 0, 0, 0, 0):
            raise ValueError('Expected freshly disarmed FWTF')
        time.sleep(16)
        state = bytes(runtime.control_transfer(device, 0xa1, 5, 0, 0, 1, timeout=1000))
        if state != b'\x02' or status(device) != (0, 0, 0, 0, 0):
            raise ValueError('Expected retained dfuIDLE and idle FWTF')
        print('PASS: pinned primary %s claimed at %s (REV_0002); FWTF idle after 16 seconds' %
              (SHA, port))
    finally:
        usb.util.dispose_resources(device)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--volatile-primary-at', metavar='BUS-PORT',
                        help='load SRAM once and verify USB at this physical path')
    args = parser.parse_args()
    run(args.volatile_primary_at is not None, args.volatile_primary_at)
