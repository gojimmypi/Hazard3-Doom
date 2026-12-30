"""Offline checks of the simulated stream, fault reporting and framing."""
import csv
import tempfile
from pathlib import Path
from decode import compare, sample, COUNT, WORDS

locations = {b: (0, b // 16, (b // 2) % 8, b % 2) for b in range(64)}
data = bytearray(Path('sim.bin').read_bytes())
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    if compare(data, locations, out):
        raise ValueError('RTL mismatch')
    data[32 + WORDS + 7*64 + 42] ^= 4
    if compare(data, locations, out) != 1:
        raise ValueError('missing fault')
    with (out/'errors.csv').open() as f:
        row, = csv.DictReader(f)
    if [row[k] for k in ('phase', 'bank', 'address', 'xor')] != ['1', '42', '7', '4']:
        raise ValueError(row)
    for fail in (lambda: compare(data[:-1], locations, out),
                 lambda: compare(data, {}, out),
                 lambda: sample([[]]*6)):
        try:
            fail()
        except ValueError:
            continue
        raise ValueError('malformed input accepted')
print('PASS', COUNT, 'samples, injected fault and invalid inputs')

# Exercise strobe sampling, including the two silent write intervals.
import array
channels = [array.array('d') for _ in range(6)]
prev = 0
for i, word in enumerate(data):
    slots = i + 4096 * ((i >= 32 + WORDS) + (i >= 32 + 2*WORDS))
    t = 1e-3 + slots * 640e-9
    for bit in range(5):
        if (word ^ prev) & (1 << bit):
            channels[bit].append(t - 120e-9)
    channels[5].extend((t, t + 160e-9))
    prev = word
if sample(channels) != data:
    raise ValueError('strobe sampling')
print('PASS strobe timing and sampled data')
