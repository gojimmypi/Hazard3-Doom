# SPDX-License-Identifier: Apache-2.0
"""Prepare a dedicated wolfBoot checkout at an explicitly selected commit."""
import argparse
from pathlib import Path
import re
import subprocess


def git(*args):
    subprocess.run(['git', *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--source', default='https://github.com/wolfSSL/wolfBoot.git')
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9a-f]{40}', args.revision):
        parser.error('Supply an exact lowercase 40-character commit SHA')
    destination = Path(__file__).resolve().parent.parent / 'third_party' / 'wolfBoot'
    if destination.exists():
        parser.error(f'{destination} already exists; refusing to modify it')
    destination.parent.mkdir(parents=True, exist_ok=True)
    git('clone', '--no-checkout', '--no-recurse-submodules', '--', args.source, destination)
    git('-C', destination, 'checkout', '--detach', args.revision)
    git('-C', destination, 'submodule', 'update', '--init', '--', 'lib/wolfssl')
    git('-C', destination, 'rev-parse', 'HEAD')
    git('-C', destination, 'submodule', 'status', '--', 'lib/wolfssl')


if __name__ == '__main__':
    main()
