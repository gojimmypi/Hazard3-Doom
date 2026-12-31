"""Reuse PR41 framing checks; all three scans expect initial contents."""
import csv
import sys
from pathlib import Path
from decode import sample, edges, mapping, require, COUNT, WORDS
from patterns import pattern


def compare(data, locations, out):
    require(len(data) == COUNT and data[:32] == bytes(range(32)) and
            data[-32:] == bytes(reversed(range(32))), 'bad controls')
    require(set(locations) == set(range(64)) and set(locations.values()) ==
            {(0,x,y,h) for x in range(4) for y in range(8) for h in range(2)}, 'invalid mapping')
    counts = [[0]*3 for _ in range(64)]
    with (out/'readonly-errors.csv').open('x') as f:
        w = csv.writer(f)
        w.writerow('phase bank die x y half address expected observed xor'.split())
        for i, observed in enumerate(data[32:-32]):
            phase, index = divmod(i, WORDS)
            addr, bank = divmod(index, 64)
            expected = pattern(bank, addr)
            if observed != expected:
                counts[bank][phase] += 1
                w.writerow([phase, bank, *locations[bank], addr, expected, observed, expected ^ observed])
    with (out/'readonly-summary.csv').open('x') as f:
        w = csv.writer(f)
        w.writerow('bank die x y half errors0 errors1 errors2 result'.split())
        for bank, row in enumerate(counts):
            w.writerow([bank, *locations[bank], *row, 'suspect' if any(row) else 'pass'])
    return sum(any(row) for row in counts)

if __name__ == '__main__':
    folder = Path(sys.argv[1])
    data = sample([edges(folder/f'digital_{i}.bin') for i in range(6)])
    bad = compare(data, mapping(Path(sys.argv[2])), folder)
    print(f'{64-bad} passing halves, {bad} suspect')
    sys.exit(int(bool(bad)))
