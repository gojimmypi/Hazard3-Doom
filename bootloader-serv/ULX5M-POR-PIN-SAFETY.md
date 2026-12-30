# ULX5M-GS V005 POR_EN pin safety

Reserve IO_WA_A3 (POR_EN, package ball U1) for power-on reset. When JP1
connects POR_EN to the 1.8 V rail, a user-logic output that drives this
pad low can contend with the rail. Do not use this pad in normal FPGA
images, even as a constant-high output or an input: this conservative
policy avoids direction changes and GPIO pull/keeper settings.

The ULX5M POR pin safety Actions workflow audits ULX5M CCF files in both
bootloader trees and the pinned Hazard3 checkout. It tests the checker
with a deliberately unsafe output in an offline GateMate pack-only run.
Normal SERV, PicoRV32 and Hazard3 integration build recipes also check
the actual nextpnr pad-assignment log before packing a new bitstream.
An assignment to IO_WA_A3, U1 or POR_EN fails, as does a missing log or
a log with no recognized pad assignments. This includes auto-placement
when nextpnr reports the resolved pad. No particular active signal name
or simulation state is needed.

Manual audit after place and route:

    python3 scripts/check-ulx5m-por-pin.py --ccf path/to/design.ccf --pnr-log path/to/pnr.log

The intentional SRAM-only POR input diagnostic is outside the production
reservation policy; it must be separately reviewed for input-buffer-only
operation (no output enable, pulldown or keeper). Do not bypass this
check for regular builds.

This is a source/packer-log safety gate, not a decoder for arbitrary
binary bitstreams or proof of board-level electrical safety. Existing
checked-in binaries, stale or externally produced bitstreams, and custom
builds that bypass the recipes must be independently audited before
being used with JP1 closed. The workflow does not authorize changing JP1,
loading a bitstream, or writing flash.
