#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$PWD"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
python3 "$root/patterns.py"
iverilog -g2012 -s tb -o sim.vvp "$root/screen_readonly.v" "$root/tb_readonly.sv"
vvp sim.vvp
python3 "$root/test_readonly.py"
