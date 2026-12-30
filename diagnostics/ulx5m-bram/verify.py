"""Check post-route initialization, command CRCs and physical coverage."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from patterns import pattern

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'bootloader-serv/tests'))
from cfgcmd_codec import parse_commands, crc16


def require(ok, what):
    if not ok:
        raise ValueError(what)


def blocks(path):
    result = {}
    key = None
    for line in Path(path).read_text().splitlines():
        if line.startswith('.'):
            key = None
            require(line.strip() != '.tile 0 9 0', 'reserved POR_EN tile')
            if line.startswith('.bram_init '):
                key = tuple(map(int, line.split()[1:]))
                require(key not in result, 'duplicate block')
                result[key] = bytearray()
        elif key is not None and line.strip():
            result[key].extend(bytes.fromhex(line))
    require(set(result) == {(0, x, y) for x in range(4) for y in range(8)}, 'coverage')
    require(all(len(v) == 5120 for v in result.values()), 'block size')
    return result


def check():
    data = Path('screen.bit').read_bytes()
    records = parse_commands(data)
    require(records[-1][1] == 219, 'terminal command')
    for off, cmd, payload in records:
        require(cmd != 218 and not (cmd == 200 and payload[:2] == bytes([9, 0])), 'unsafe command')
        end = off + 2 + (cmd == 210)
        for pos in (end, end + 2 + len(payload)):
            require(crc16(data[off:pos]) ^ 65535 == int.from_bytes(data[pos:pos+2], 'little'), 'CRC')
    routed = blocks('screen.txt')
    require(routed == blocks('unpacked.txt'), 'packed data mismatch')
    timing = [s for s in Path('pnr.log').read_text().splitlines() if 'Max frequency' in s]
    require(timing and 'PASS at 25.00 MHz' in timing[-1], 'timing')
    cells = json.loads(Path('screen.json').read_text())['modules']['bram_screen']['cells']
    require(sum(c['type'] == 'CC_BRAM_20K' for c in cells.values()) == 64, 'RAM count')
    lanes = {b''.join(v[i:i+5] for i in range(h*5, len(v), 10)): (*k, h)
             for k, v in routed.items() for h in (0, 1)}
    require(len(lanes) == 64, 'ambiguous signatures')
    rows = []
    for bank in range(64):
        signature = b''.join(sum(pattern(bank, a+i) << (5*i) for i in range(8)).to_bytes(5, 'little')
                             for a in range(0, 4096, 8))
        require(signature in lanes, f'missing bank {bank}')
        rows.append((bank, *lanes.pop(signature)))
    with open('mapping.csv', 'w') as f:
        writer = csv.writer(f)
        writer.writerow(['bank', 'die', 'x', 'y', 'half'])
        writer.writerows(rows)
    print('Verified 64 packed halves, SHA256', hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    check()
