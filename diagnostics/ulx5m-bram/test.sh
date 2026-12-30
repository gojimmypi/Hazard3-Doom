#!/usr/bin/env bash
set -euo pipefail
python3 patterns.py
iverilog -g2012 -s tb -o sim.vvp screen.v tb.sv
vvp sim.vvp
python3 test.py
