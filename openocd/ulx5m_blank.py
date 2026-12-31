"""Read-only evidence gates. No discovery, erase, program, claim or automatic retries."""
from hashlib import sha256
import re
import struct
import subprocess
import json

from ulx5m_evidence import FLASH_SIZE, STOCK, primary, require
from ulx5m_flash_install import FLASH_READ_CHUNK, require_flash_id
from ulx5m_runtime import VID, PID, PRIMARY_REVISION, check_interface, device_path
from ulx5m_dfu_update import status as writer_status

ID = b'A251\x1f\x42\x16'
LAYOUT = b'FLM1' + struct.pack('<7I', FLASH_SIZE, 4096, 256, 0, 0x201000, 1, 0)
BLANK = b'\xff' * FLASH_SIZE


def checked_output(result):
    result.check_returncode()
    text = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', result.stdout)
    require(not re.search(r"\b(?:error|fail(?:ed|ure)?|timeout|timed out|stuck|unknown|"
                          r"unable|cannot|can't|short read|mismatch|unexpected|warning)\b",
                          text, re.I), 'Programmer diagnostic')
    return [line.strip() for line in text.splitlines() if line.strip()]


def check_chunk(result, offset):
    lines = checked_output(result)
    require_flash_id('\n'.join(lines), offset)
    evidence = [line for line in lines if re.search('jedec|memory type|memory capacity|detected:', line, re.I)]
    require(evidence == ['Read Flash JEDEC ID: 0x1f4216',
                         'Detected: Renesas AT25QL321 64 sectors size: 32Mb'],
            'Missing or contradictory identity or geometry')
    require(len(lines) >= 2 and lines[-1] == 'Done' and
            re.fullmatch(r'Read flash\s*:\s*\[=+\]\s*100\.00%', lines[-2]),
            'Incomplete flash read')


def read_jtag(stock, session):
    """Acquire post-erase evidence in a new directory before any SRAM load."""
    stock = stock.resolve()
    require(sha256(stock.read_bytes()).hexdigest() == STOCK, 'Unpinned reader')
    session.mkdir(exist_ok=False)

    def run(*args):
        result = subprocess.run([str(stock), '-c', 'tigard', '--freq', '1000k', *args],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, timeout=60, cwd=session)
        with (session / 'read.log').open('a') as log:
            print(result.args, result.returncode, result.stdout, file=log)
        return result

    scan = checked_output(run('--detect'))
    check_scan(scan)
    records = []
    for offset in range(0, FLASH_SIZE, FLASH_READ_CHUNK):
        name = f'{offset:06x}.bin'
        result = run('--dump-flash', '--file-size', str(FLASH_READ_CHUNK), '-o', str(offset), name)
        check_chunk(result, offset)
        require((session / name).read_bytes() == b'\xff' * FLASH_READ_CHUNK,
                f'Wrong size or nonblank JTAG chunk at {offset:#x}')
        records.append([offset, result.returncode, result.stdout])
    with (session / 'jtag.json').open('x') as out:
        json.dump([STOCK, scan, records], out)


def check_scan(scan):
    require([s for s in scan if s.startswith(('index ', 'idcode ', 'irlength '))] ==
            ['index 0:', 'idcode 0x20000001', 'irlength 6'], 'Wrong JTAG chain')


def controls(device, port):
    require((device.idVendor, device.idProduct, device.bcdDevice) == (VID, PID, PRIMARY_REVISION)
            and device_path(device) == port, 'Wrong device or port')
    check_interface(device, 2)
    require(bytes(device.ctrl_transfer(0xa1, 5, 0, 0, 1, timeout=1000)) == b'\x02',
            'Primary is not in dfuIDLE')
    require(writer_status(device) == (0,) * 5, 'Active or failed FWTF writer')
    require(bytes(device.ctrl_transfer(0xc0, 0x58, 0, 0, 32, timeout=1000)) == LAYOUT,
            'Unexpected native geometry or protected range')


def native_blank(device, port, observations=None):
    """Use the already claimed FWTF handle; every transfer is IN."""
    controls(device, port)
    data = bytearray()
    for offset in range(0, FLASH_SIZE + 1, FLASH_READ_CHUNK):
        status = bytes(device.ctrl_transfer(0xc0, 0x5a, 0, 0, 8, timeout=30000))
        require(len(status) == 8 and status[:7] == ID and not status[7] & 3,
                f'Bad native identity, BUSY or WEL at {offset:#x}')
        if observations is not None:
            observations.append([offset, status.hex()])
        if offset == FLASH_SIZE:
            break
        for addr in range(offset, offset + FLASH_READ_CHUNK, 32):
            # Qualified firmware also issues a fresh physical RDID for every 0x5b.
            block = bytes(device.ctrl_transfer(0xc0, 0x5b, addr & 65535, addr >> 16,
                                               32, timeout=30000))
            require(block == b'\xff' * 32, f'Short or nonblank native read at {addr:#x}')
            data.extend(block)
    controls(device, port)
    return bytes(data)


def check_cycle(samples):
    """Raw (RDID, SR1, SR2) before WREN, after WREN, busy and finished."""
    require(isinstance(samples, bytes) and len(samples) >= 20 and len(samples) % 5 == 0,
            'Missing erase cycle')
    # Require fresh, exact identity at the idle boundaries. During erase
    # only status is meaningful; the RDID field must be absent (zero pad).
    first, last = samples[:5], samples[-5:]
    require(first[:3] == ID[4:] and last == first, 'Wrong ID or changed status')
    sr1, sr2 = first[3:]
    require(sr1 in (0, 0x80) and sr2 & 0xfc == 0, 'Busy, suspended or unexpected status')
    require(samples[5:10] == bytes([0, 0, 0, sr1 | 2, sr2]), 'Missing WEL')
    for i in range(10, len(samples) - 5, 5):
        require(samples[i:i+3] == bytes(3) and (samples[i+3] & 0xfd) == (sr1 | 1)
                and samples[i+4] == sr2, 'Missing BUSY or changed status')


def verify_erasure(session, device, port, before_jtag, before_native, trusted_hash, samples):
    """Require independent nonblank preimages, erase telemetry and two live paths."""
    primary()
    require(not before_jtag.samefile(before_native), 'Need independent preimages')
    before = before_jtag.read_bytes()
    require(len(before) == FLASH_SIZE and before != BLANK and
            sha256(before).hexdigest() == trusted_hash and before == before_native.read_bytes(),
            'Missing trusted nonblank baseline')
    check_cycle(samples)
    stock, scan, records = json.loads((session / 'jtag.json').read_text())
    require(stock == STOCK, 'Unexpected reader')
    check_scan(scan)
    require([row[0] for row in records] == list(range(0, FLASH_SIZE, FLASH_READ_CHUNK)),
            'Missing or reordered chunks')
    for offset, rc, output in records:
        check_chunk(subprocess.CompletedProcess([], rc, output), offset)
        require((session / f'{offset:06x}.bin').read_bytes() == b'\xff' * FLASH_READ_CHUNK,
                'JTAG evidence incomplete or changed')
    require(not (session / 'native.bin').exists(), 'Already collected')
    observations = []
    data = native_blank(device, port, observations)
    require(data == BLANK, 'Incomplete native image')
    with (session / 'native.bin').open('xb') as output:
        require(output.write(data) == FLASH_SIZE, 'Short evidence write')
    require((session / 'native.bin').read_bytes() == data, 'Saved native evidence differs')
    digest = sha256(data).hexdigest()
    with (session / 'observations.json').open('x') as out:
        json.dump(dict(port=port, baseline=trusted_hash, cycle=samples.hex(),
                       native_status=observations, native_sha256=digest,
                       jtag_receipt_sha256=sha256((session / 'jtag.json').read_bytes()).hexdigest()), out)
    return digest
