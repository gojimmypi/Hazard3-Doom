"""Read D0-D5 Saleae digital binary v0 exports. No hardware access."""
import array
import csv
import math
import struct
import sys
from pathlib import Path
from patterns import pattern

WORDS = 4096 * 64
COUNT = 64 + 3 * WORDS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def edges(path):
    with path.open('rb') as f:
        sig, version, kind, state, begin, end, n = struct.unpack('<8siiiddq', f.read(44))
        require((sig, version, kind, state) == (b'<SALEAE>', 0, 0, 0), 'header or initial state')
        require(0 <= n <= 2 * COUNT and path.stat().st_size == 44 + 8*n, 'bad size')
        values = array.array('d')
        values.fromfile(f, n)
        if sys.byteorder != 'little':
            values.byteswap()
        require(all(math.isfinite(t) and begin <= t <= end and (not i or values[i-1] < t)
                    for i, t in enumerate(values)), 'invalid edge timestamps')
        return values


def sample(ch):
    clock = ch[5]
    require(len(clock) == 2*COUNT, 'strobe count')
    cursor = [0]*5
    data = bytearray()
    for i in range(COUNT):
        t = clock[2*i]
        require(145e-9 < clock[2*i+1]-t < 175e-9, 'pulse width')
        if i:
            cycles = 4097 if i in (32+WORDS, 32+2*WORDS) else 1
            require(abs(t-clock[2*i-2]-cycles*640e-9) < 15e-9 + cycles*1e-10, 'strobe spacing')
        word = 0
        for bit in range(5):
            a = ch[bit]
            j = cursor[bit]
            while j < len(a) and a[j] < t-40e-9:
                j += 1
            require(j == len(a) or a[j] > t+40e-9, 'unstable data')
            word |= (j & 1) << bit
            cursor[bit] = j
        data.append(word)
    return data


def compare(data, locations, out):
    require(len(data) == COUNT and data[:32] == bytes(range(32)) and
            data[-32:] == bytes(reversed(range(32))), 'incomplete scan or bad controls')
    require(set(locations) == set(range(64)) and set(locations.values()) ==
            {(0, x, y, h) for x in range(4) for y in range(8) for h in range(2)}, 'invalid mapping')
    counts = [[0]*3 for _ in range(64)]
    with (out/'errors.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow('phase bank die x y half address expected observed xor'.split())
        for i, observed in enumerate(data[32:-32]):
            phase, index = divmod(i, WORDS)
            addr, bank = divmod(index, 64)
            expected = pattern(bank, addr) ^ (31 if phase == 2 else 0)
            if observed != expected:
                counts[bank][phase] += 1
                writer.writerow([phase, bank, *locations[bank], addr, expected, observed, expected ^ observed])
    with (out/'summary.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow('bank die x y half initial rewrite complement result'.split())
        for bank, row in enumerate(counts):
            writer.writerow([bank, *locations[bank], *row, 'suspect' if any(row) else 'pass'])
    return sum(any(row) for row in counts)


def mapping(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 64, 'mapping length')
    return {int(r['bank']): tuple(int(r[k]) for k in ('die', 'x', 'y', 'half')) for r in rows}


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    data = sample([edges(folder/f'digital_{i}.bin') for i in range(6)])
    bad = compare(data, mapping(Path(sys.argv[2])), folder)
    print(f'{64-bad} passing halves, {bad} suspect')
    sys.exit(int(bool(bad)))
