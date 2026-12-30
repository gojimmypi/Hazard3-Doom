#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$PWD"
mkdir readonly-build
cd readonly-build
python3 "$root/patterns.py"
yosys -p 'read_verilog -sv ../screen_readonly.v; synth_gatemate -top bram_screen -luttree -nomx8 -json screen.json' >synth.log 2>&1
nextpnr-himbaechel --device CCGM1A1 --json screen.json -o ccf=../pins.ccf -o out=screen.txt --sdc ../clk.sdc --router router2 --placer-heap-beta=0.6 --seed 161 --write routed.json >pnr.log 2>&1
python3 "$root/../../scripts/check-ulx5m-por-pin.py" --ccf ../pins.ccf --pnr-log pnr.log
gmpack screen.txt screen.bit >pack.log 2>&1
gmunpack screen.bit unpacked.txt >unpack.log 2>&1
python3 "$root/verify.py"
sha256sum screen.bit mapping.csv
