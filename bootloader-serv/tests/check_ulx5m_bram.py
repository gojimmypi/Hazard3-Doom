"""Check the GateMate firmware and USB ROMs against synthesis and packed data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build-ulx5m-gs'


def check_rom(cells, name, words, width):
    """Check all initialized bits and both write ports in 20K primitives."""
    lanes = (32 + width - 1) // width if width == 5 else 1
    if len(words) != 20480 // width:
        raise ValueError('incorrect ROM depth')
    signatures = []
    for lane in range(lanes):
        cell = cells[f'{name}.0.{lane}']
        params = cell['parameters']
        if cell['type'] != 'CC_BRAM_20K' or any(
                int(params[port + '_WR_WIDTH'], 2) for port in 'AB'):
            raise ValueError('expected read-only 20K ROM')
        actual = ''.join(params[f'INIT_{i:02X}'][::-1] for i in range(64))
        expect = ''.join(format((w >> (lane * width)) & ((1 << width) - 1),
                                f'0{width}b')[::-1] for w in words)
        if actual != expect:
            raise ValueError(f'ROM contents mismatch at {name} lane {lane}')
        signatures.append(int(actual[::-1], 2).to_bytes(2560, 'little'))
    return signatures


def packed_halves(text):
    # A packed 40K block interleaves five bytes from each 20K half.
    blocks = {}
    key = None
    for line in text.splitlines():
        if line.startswith('.'):
            key = line if line.startswith('.bram_init ') else None
            if key:
                if key in blocks:
                    raise ValueError('duplicate packed block')
                blocks[key] = bytearray()
        elif key and line.strip():
            blocks[key].extend(bytes.fromhex(line))
    for block in blocks.values():
        if len(block) != 5120:
            raise ValueError('incomplete packed block')
        for start in (0, 5):
            yield b''.join(block[i:i+5] for i in range(start, 5120, 10))


def check_packed(halves, signatures):
    for sig in signatures:
        if halves.count(sig) != 1:
            raise ValueError('missing or ambiguous packed ROM signature')
        halves.remove(sig)


def verify(bit, netlist, image):
    binary = image.with_suffix('.bin').read_bytes()
    if not 0 < len(binary) <= 16384 or len(binary) % 4:
        raise ValueError('invalid boot ROM binary size')
    words = [int(w, 16) for w in image.read_text().splitlines()]
    if b''.join(w.to_bytes(4, 'little') for w in words) != binary.ljust(16384, b'\0'):
        raise ValueError('firmware bytes or zero padding differ')
    cells = json.loads(netlist.read_text())['modules'][netlist.stem]['cells']
    prefix = 'runtime_i.' if image.stem == 'ulx5m_runtime' else ''
    signatures = check_rom(cells, prefix + 'bram_i.rom', words, 5)
    mc = [int(w, 16) for w in (BUILD/'usb_trans_mc.hex').read_text().splitlines()]
    if not 0 < len(mc) <= 256 or any(not 0 <= w <= 0xffff for w in mc):
        raise ValueError('invalid USB microcode')
    signatures += check_rom(cells, prefix + 'usb_i.trans_I.rom', mc + [0]*(1024-len(mc)), 20)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)/'unpacked.txt'
        subprocess.run(['gmunpack', bit, out], check=True, capture_output=True)
        halves = list(packed_halves(out.read_text()))
    check_packed(halves, signatures)
    print('[PASS] Binary, padded firmware, seven read-only ROM lanes and USB microcode verified')


class GateMateBoot(unittest.TestCase):
    def test_capacity(self):
        with tempfile.TemporaryDirectory() as td:
            src, dst = Path(td)/'fw.bin', Path(td)/'fw.hex'
            for size in (0, 3, 4, 16384, 16388):
                src.write_bytes(bytes([0x12]) * size)
                result = subprocess.run([sys.executable, 'fw/bin2hex.py', src, dst,
                                         '--boot-rom'], cwd=ROOT, capture_output=True)
                if size in (4, 16384):
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(dst.read_text().splitlines(),
                                     ['12121212'] * (size//4) + ['00000000'] * (4096-size//4))
                    dst.unlink()
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(dst.exists())

    def test_rom_corruption(self):
        params = {f'INIT_{i:02X}': '0'*320 for i in range(64)}
        params.update(A_WR_WIDTH='0', B_WR_WIDTH='0')
        cells = {'rom.0.0': dict(type='CC_BRAM_20K', parameters=params)}
        with self.assertRaisesRegex(ValueError, 'contents mismatch'):
            check_rom(cells, 'rom', [1]*1024, 20)
        params['A_WR_WIDTH'] = '1'
        with self.assertRaisesRegex(ValueError, 'read-only'):
            check_rom(cells, 'rom', [0]*1024, 20)
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            list(packed_halves('.bram_init 0 0 0\nff'))
        block = '.bram_init 0 0 0\n' + ('11'*5 + '22'*5)*512
        self.assertEqual(list(packed_halves(block)), [bytes([v])*2560 for v in (17, 34)])

        for halves in ([b'wrong'], [b'rom', b'rom']):
            with self.assertRaisesRegex(ValueError, 'missing or ambiguous'):
                check_packed(halves, [b'rom'])

    def test_rtl(self):
        with tempfile.TemporaryDirectory() as td:
            sim = Path(td)/'bram.vvp'
            subprocess.run(['iverilog', '-g2012', '-s', 'tb_ulx5m_bram', '-o', sim,
                            'rtl/soc_bram.v', 'rtl/ulx5m_normal_boot_reset.v',
                            'tests/tb_ulx5m_bram.sv'], cwd=ROOT, check=True)
            subprocess.run(['vvp', sim], cwd=ROOT, check=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['verify']:
        verify(*map(Path, sys.argv[2:]))
    else:
        unittest.main()
