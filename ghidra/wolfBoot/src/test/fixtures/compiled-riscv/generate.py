#!/usr/bin/env python3
# Copyright (C) 2026 gojimmypi
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a freestanding RV32 image and independent OpenSSL test vectors.

Requires clang with RISC-V target, ld.lld and OpenSSL 3. Test-only keys;
never reuse these for deployed firmware. A fresh private key is discarded.
"""
import argparse
import hashlib
from pathlib import Path
import secrets
import struct
import subprocess
import tempfile


def run(*args):
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new directory (must not exist)')
    args = parser.parse_args()
    src = Path(__file__).resolve().parent
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        obj = work / 'telemetry.o'
        payload = out / 'telemetry-payload.bin'
        run('clang', '--target=riscv32-unknown-elf', '-march=rv32im', '-mabi=ilp32',
            '-O2', '-ffreestanding', '-fno-builtin', '-fno-stack-protector',
            '-msmall-data-limit=0', '-c', str(src / 'telemetry.c'), '-o', str(obj))
        run('ld.lld', '-m', 'elf32lriscv', '--no-relax', '-T', str(src / 'telemetry.ld'),
            '--oformat=binary', str(obj), '-o', str(payload))
        raw = payload.read_bytes()
        if len(raw) < 256:
            raise RuntimeError('Expected a substantial compiled payload')
        key = work / 'private.pem'
        pub = work / 'public.der'
        run('openssl', 'genpkey', '-algorithm', 'ED25519', '-out', str(key))
        run('openssl', 'pkey', '-in', str(key), '-pubout', '-outform', 'DER', '-out', str(pub))
        der = pub.read_bytes()
        if len(der) != 44 or der[:12].hex() != '302a300506032b6570032100':
            raise RuntimeError('Unexpected Ed25519 public key encoding')
        public = der[12:]
        (out / 'telemetry-public.bin').write_bytes(public)
        header = bytearray(b'\xff' * 256)
        header[:8] = b'WOLF' + struct.pack('<I', len(raw))
        def field(offset, tag, data):
            header[offset:offset + 4 + len(data)] = struct.pack('<HH', tag, len(data)) + data
        field(8, 1, struct.pack('<I', 1))
        field(0x14, 2, struct.pack('<Q', 0))
        field(0x20, 4, struct.pack('<H', 0x0101))
        field(0x2c, 0x10, hashlib.sha256(public).digest())
        digest = hashlib.sha256(header[:0x54] + raw).digest()
        field(0x54, 3, digest)
        (work / 'digest').write_bytes(digest)
        run('openssl', 'pkeyutl', '-sign', '-rawin', '-inkey', str(key),
            '-in', str(work / 'digest'), '-out', str(work / 'signature'))
        signature = (work / 'signature').read_bytes()
        if len(signature) != 64:
            raise RuntimeError('Unexpected signature length')
        field(0x7c, 0x20, signature)
        signed = bytes(header) + raw
        (out / 'telemetry-signed.bin').write_bytes(signed)
        material = secrets.token_bytes(48)
        (out / 'telemetry-aes256-test-key.bin').write_bytes(material)
        (work / 'padded').write_bytes(signed + b'\xff' * (-len(signed) % 16))
        cipher = out / 'telemetry-aes256-encrypted.bin'
        run('openssl', 'enc', '-aes-256-ctr', '-K', material[:32].hex(),
            '-iv', material[32:].hex(), '-in', str(work / 'padded'), '-out', str(cipher))
        (out / (cipher.name + '.ghidra-wolfboot.properties')).write_text(
            '# Copyright (C) 2026 gojimmypi\n# SPDX-License-Identifier: GPL-3.0-or-later\n'
            'format=encrypted\nlanguage=RISCV:LE:32:default\ncompiler=gcc\n'
            'headerSize=256\npayloadAddress=0x10000\nentryAddress=0x10000\nexecutable=true\n'
            'encryptionAlgorithm=aes256\ntrustedPublicKeyFile=telemetry-public.bin\n'
            'symmetricKeyFile=telemetry-aes256-test-key.bin\n'
            'applyProcessorLabels=true\nanchorProcessorLabels=false\n', encoding='ascii')
        print(f'Compiled payload: {len(raw)} bytes; ciphertext: {cipher.stat().st_size} bytes')
        print('Public key SHA-256:', hashlib.sha256(public).hexdigest())


if __name__ == '__main__':
    main()
