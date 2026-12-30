"""Offline read-only decoder regression, independent of hardware."""
import csv
import tempfile
from pathlib import Path
from decode import COUNT, WORDS
from decode_readonly import compare
from patterns import pattern

locations = {b: (0, b // 16, (b // 2) % 8, b % 2) for b in range(64)}
scan = bytes(pattern(b, a) for a in range(4096) for b in range(64))
data = bytearray(bytes(range(32)) + scan * 3 + bytes(reversed(range(32))))
assert len(data) == COUNT
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    assert compare(data, locations, out) == 0
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    data[32 + WORDS + 7 * 64 + 42] ^= 4
    assert compare(data, locations, out) == 1
    with (out / 'readonly-errors.csv').open() as f:
        row, = csv.DictReader(f)
    assert [row[k] for k in ('phase', 'bank', 'address', 'xor')] == ['1', '42', '7', '4']
    with (out / 'readonly-summary.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert rows[42]['errors1'] == '1'
for bad, mapping in ((data[:-1], locations), (data, {})):
    with tempfile.TemporaryDirectory() as folder:
        try:
            compare(bad, mapping, Path(folder))
        except ValueError:
            continue
        raise AssertionError('malformed input accepted')
print('PASS read-only decoder, injected fault and invalid inputs')
