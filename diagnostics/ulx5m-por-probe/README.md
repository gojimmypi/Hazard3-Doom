# ULX5M-GS V005 SRAM-only POR probe

This is an isolated, input-only diagnostic for reading POR_EN (IO_WA_A3,
ball U1). It is not a bootloader, production design or SPI image.
**Never install it in flash.** Do not bridge JP1 or drive POR_EN as part of
this procedure. It intentionally uses the otherwise reserved POR pin; it
must not be added to any production build or weaken the POR safety gate.

Maintained source based on the Dec 18, 2026 experiment is included for review.
It uses an input buffer with pulls and keeper disabled, and two active-high
LED outputs:

| D0 | D1 | Sampled state |
|---|---|---|
| off | on | Low |
| on | off | High |

The original SRAM test on V005 showed D0 off and D1 on. The routed
diagnostic reported GPIO.BANK_CFG 1. This is consistent with POR_EN low
and an open JP1; it does not independently establish the physical jumper
state, the high-state behavior, or the cause of cold-start failures.
Reconfiguring the GPIO bank may affect JTAG access; power cycling returns
to normal configuration.

## December 22, 2026 follow-up

With JP1 reported closed on V005, the original diagnostic test showed
OD1/OD2 on, D0 and D3 on, and all remaining D0-D7 LEDs off.
D0/D1 indicate POR_EN high. D3 is not a defined output of the probe;
its illumination is unexplained. This is a pin-level check only,
not cold-start qualification.

See the [JP1 and POR_EN probe walkthrough](../../docs/hardware/ulx5m/por-probe.rst)
for the SRAM-only procedure and separate cold-start screening plan.

## Preserved original artifacts

The original Dec 18, 2026 source and bitstream were recovered and
verified byte-for-byte. The hashes below identify the historical files,
not the maintained Verilog and CCF in this directory. The exact original
source bytes are retained in commit `f9d3ac45c039dd5b7e8450b610b4b73e7c96952d`.
The maintained source restores the original PR safety comments and both
`default_nettype` directives; the pin assignments and logic are unchanged.
No replacement bitstream was generated.

| Historical file | Bytes | SHA-256 |
|---|---:|---|
| por_probe.v | 323 | `9e275ddadc0fc80db3b8cc7e2ab2a44a4cc883c2273c3a199cdb30dd9643d123` |
| por_probe.ccf | 105 | `04d50a77b48e6a7a1e1a8fe4bc72555795debb767b02591cec4b78c1a32feb0d` |
| fpga_ulx5m_gs_por_probe-SRAM-ONLY.bit | 1319 | `6f4b0299eb43e7947e16d1d4948c5e9384b1c4f44088e58f7651ac5213bac857` |

The [original binary](../../bin/fpga_ulx5m_gs_por_probe-SRAM-ONLY.bit) is preserved unchanged under `bin/`.

## Original synthesis and routing evidence

- OSS CAD Suite 2026-12-05.
- Yosys 0.71+207, commit 1813f7b2b.
- Target device CCGM1A1.
- One CC_IBUF, two CC_OBUF and one CC_LUT1.
- POR_EN input buffer pulls and keeper disabled.
- por_i assigned to IO_WA_A3.
- LED outputs assigned to IO_SB_A0 and IO_SB_B0.
- GPIO.BANK_CFG = 1; GPIO.BANK_W2 = 1.
- Routed input GPIO has INPUT_ENABLE = 1.
- Routing completed normally; checksum 0x6d28e52d.

The original netlist and routing evidence were reviewed.
This was not an independent binary-level bitstream decode.

## Production isolation

All seven POR checker regression tests passed.
The original diagnostic constraints and routing log were both
correctly rejected by the unchanged production POR checker.

The factory installer selects explicit primary and secondary
filenames, not this diagnostic.

No new hardware test, FPGA build or flash operation was performed
during artifact preservation.

## Historical offline build

The original seed-160 build was reported using the following commands in
the standalone diagnostic directory with the historical source bytes
(no hardware operation). This is not a claim that rebuilding maintained
source reproduces the tested bitstream:

```sh
yosys -p 'read_verilog por_probe.v; synth_gatemate -top top -luttree -nomx8 -json por_probe.json'
nextpnr-himbaechel --device CCGM1A1 --json por_probe.json -o ccf=por_probe.ccf -o out=por_probe.txt --seed 160
gmpack por_probe.txt por_probe.bit
```

This record is not authorization to load a new image or alter the board.
