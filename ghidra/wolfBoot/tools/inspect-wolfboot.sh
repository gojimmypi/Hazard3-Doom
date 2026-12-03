#!/usr/bin/env bash
# Copyright (C) 2026 gojimmypi
# SPDX-License-Identifier: GPL-3.0-or-later

set -euo pipefail

usage() {
    cat <<'USAGE'
Usage: inspect-wolfboot.sh IMAGE [CLI OPTIONS]

Inspect a wolfBoot firmware image using WolfBootInspect.

Examples:
  inspect-wolfboot.sh sample_v1_signed.bin
  inspect-wolfboot.sh sample_v1_signed.bin --header-size 256
  inspect-wolfboot.sh sample_v1_signed.bin --header-size 256 --extract sample.bin
  inspect-wolfboot.sh sample_v1_signed.bin --header-size 256 --verify-signature public.bin

Encrypted input (explicit mode, key/IV file, header size, new signed plaintext output):
  IMAGE --header-size 256 --decrypt aes256 --decrypt-key KEY_FILE --decrypted-image NEW_FILE
  Add --verify-signature PUBLIC_KEY to require signature verification before export.
  --decrypt auto selects only a unique supported raw key/IV size.
  --ghidra-config FILE reads the same properties as the 12.2 loader.
  --use-profile-paths explicitly approves file paths in the selected profile.
  With a profile, mode and header may be omitted; explicit path arguments override.

Additional arguments are passed directly to WolfBootInspect.
Explicit relative paths are resolved from the caller's directory. Profile paths
are resolved from the companion file's directory.
If the parser has not been built, tools/test-parser.sh is run first.
USAGE
}

if [[ $# -eq 0 ]]; then
    usage >&2
    exit 2
fi

if [[ "$1" == '-h' || "$1" == '--help' ]]; then
    usage
    exit 0
fi

if [[ ! -f "$1" || ! -r "$1" ]]; then
    printf 'Error: cannot read image: %s\n' "$1" >&2
    exit 1
fi

if ! command -v java >/dev/null 2>&1; then
    printf 'Error: Java is not available on PATH. Install JDK 21.\n' >&2
    exit 1
fi

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
project_dir=$(cd -- "$script_dir/.." && pwd)
parser_classes="$project_dir/build/parser-classes"
main_class="$parser_classes/wolfboot/cli/WolfBootInspect.class"

if [[ ! -f "$main_class" ]]; then
    if ! command -v javac >/dev/null 2>&1; then
        printf 'Error: javac is not available on PATH. Install JDK 21.\n' >&2
        exit 1
    fi

    printf 'Building and testing the wolfBoot parser...\n' >&2
    (cd -- "$project_dir" && bash tools/test-parser.sh) >&2

    if [[ ! -f "$main_class" ]]; then
        printf 'Error: parser class was not generated: %s\n' "$main_class" >&2
        exit 1
    fi
fi

exec java -cp "$parser_classes" wolfboot.cli.WolfBootInspect "$@"
