#!/usr/bin/env python3
"""Verify that a full Robot run executed and passed every expected test."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

EXPECTED = {
    'Reference RISC-V Platform Executes Raw Instructions',
    'CPU Executes Selected Standard Instructions',
    'GPIO Model Supports Masking And Reset',
    'Firmware Drives Eight Virtual LEDs',
}


def check(path):
    root = ET.parse(path).getroot()
    tests = list(root.iter('test'))
    names = {test.attrib['name'] for test in tests}
    if names != EXPECTED or len(tests) != len(EXPECTED):
        raise ValueError(f'Expected exactly {sorted(EXPECTED)}; found {sorted(names)} '
                         f'({len(tests)} test records)')
    for test in tests:
        status = test.find('status')
        if status is None or status.attrib.get('status') != 'PASS':
            raise ValueError(f"Test did not pass: {test.attrib['name']}")
    print(f'PASS: {len(tests)} Robot test cases verified in XML')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: check-robot-results.py robot_output.xml')
    try:
        check(Path(sys.argv[1]))
    except (OSError, ET.ParseError, KeyError, ValueError) as error:
        sys.exit(f'FAIL: Robot report validation: {error}')
