# ULX5M V005 startup diagnostic (offline build only)

This opt-in variant is for investigating cold startup stalls before USB attach.
It does not change the production boot selection, PLL parameters, reset or flash logic.
The already-proven factory installation is not repeated. A new placement can
change the failure behavior, so a passing diagnostic image is not proof of a fix.
For any separately approved physical test, first complete the
[Hardware Test Preflight Checklist](../docs/hardware/ulx5m/hardware-test-preflight.rst).

| Header pin | GPIO | FPGA pin | Signal |
|---|---|---|---|
| 11 | 17 | IO_NA_A6 | 25 MHz reference / 2 |
| 13 | 27 | IO_NA_A8 | 48 MHz PLL / 2 |
| 15 | 22 | IO_NA_B8 | raw PLL lock |
| 16 | 23 | IO_NA_B7 | configuration reset (active high) |
| 18 | 24 | IO_NB_B0 | internal reset (active high) |
| 22 | 25 | IO_NB_A0 | boot mode valid |

Pin mapping: ULX5M V005 schematic, module connector and North GPIO sheets, standard Raspberry Pi
40-pin header mapping. Verify actual carrier routing, absence of competing
outputs/pullups and GPIO bank voltage before connecting any probes. The
ULX5M V005 uses nominal 1.8 V GPIO by default; do not drive these pins.
Connect only logic analyzer inputs and common ground, powered off.

Build, test and qualify offline with the pinned tools:

```sh
make -C bootloader-serv -f Makefile.ulx5m-gs build qualify STARTUP_DIAG=1 DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1 SEED=160 HEAP_BETA=0.5
```

Use the diagnostic-specific placer setting on every packing pass, including
the pass with the derived handoff command. The normal primary retains
its default setting. The workflow uses the same command shown above.

Output: `bootloader-serv/build-ulx5m-gs/startup-diagnostic/top_ulx5m_gs_bootloader-STARTUP-DIAGNOSTIC.bit`.
The distinct FWTF-RUNTIME-STARTUP-DIAG receipt and directory are not the
packaged factory primary. Do not copy this file into bin or use the factory
installer with it. No hardware use or flash operation is authorized by
this document.

A capture should start before power is applied and include all six signals.
The two clock witnesses are not reset-gated. If the reference witness runs
but the PLL witness stops, investigate the PLL/reference path. If both clocks
run but reset remains asserted or pulses, inspect the reset path and lock.
If mode_valid never asserts despite a continuous PLL clock and released
reset, investigate selection/timing. Before FPGA configuration, these outputs
may be high impedance; an absent witness does not alone identify the cause.
A temporary cold-boot diagnostic installation would require separate approval
and a verified recovery plan.
