# SPDX-License-Identifier: Apache-2.0
"""Prepare fixed-size JTAG staging buffers; this tool does not verify signatures."""
import argparse
from pathlib import Path
import struct

HEADER = 256
STAGE = 65536
APP_CAPACITY = 0xf000


def envelope(image):
    if len(image) > STAGE - 4:
        raise ValueError('Image exceeds staging reservation')
    return struct.pack('<I', len(image)) + image + bytes(STAGE - 4 - len(image))


def validate(image, payload):
    if not 0 < len(payload) <= APP_CAPACITY:
        raise ValueError('Invalid blinky payload size')
    if image[:4] != b'WOLF' or len(image) != HEADER + len(payload):
        raise ValueError('Expected a 256-byte wolfBoot manifest and exact payload')
    if struct.unpack_from('<I', image, 4)[0] != len(payload) or image[HEADER:] != payload:
        raise ValueError('Signed image does not contain the supplied blinky payload')


def signature_offset(image):
    pos = 8
    while pos < HEADER:
        if image[pos] == 0xff:
            pos += 1
            continue
        if pos + 4 > HEADER:
            break
        tag, length = struct.unpack_from('<HH', image, pos)
        pos += 4
        if tag == 0 or pos + length > HEADER:
            break
        if tag == 0x20 and length == 64:
            return pos
        pos += length
    raise ValueError('Expected an Ed25519 signature TLV')


def cases(image, wrong, payload):
    validate(image, payload)
    validate(wrong, payload)
    offset = signature_offset(image)
    wrong_offset = signature_offset(wrong)
    if image[offset:offset + 64] == wrong[wrong_offset:wrong_offset + 64]:
        raise ValueError('Wrong-key fixture has the same signature')
    tampered = bytearray(image)
    tampered[HEADER] ^= 1
    signature = bytearray(image)
    signature[offset] ^= 1
    oversized = bytearray(image)
    struct.pack_into('<I', oversized, 4, 0xffffffff)
    return {name: envelope(data) for name, data in {
        'valid': image, 'payload-corrupt': tampered, 'signature-corrupt': signature,
        'wrong-key': wrong, 'truncated': image[:-1], 'oversized': oversized,
        'unsigned': payload, 'empty': b''}.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('signed', 'wrong-key', 'payload', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        buffers = cases(args.signed.read_bytes(), args.wrong_key.read_bytes(), args.payload.read_bytes())
        args.output.mkdir(parents=True, exist_ok=True)
        for name, data in buffers.items():
            path = args.output / (name + '.bin')
            with path.open('xb') as output:
                output.write(data)
            print(path)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'FAIL: {exc}\n')


if __name__ == '__main__':
    main()
