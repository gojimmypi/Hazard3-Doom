# Hazard3 Doom OpenOCD

## ULX5M volatile SRAM loading

Follow the [hardware preflight](../docs/hardware/ulx5m/hardware-test-preflight.rst)
and [BRAM diagnostic procedure](../diagnostics/ulx5m-bram/README.md).
Use 1.8 V JTAG, Tigard VTGT disconnected, JP1 closed, SW1 ON/ON and
BTN2 released. Remove power before changing wiring.

From the repository root in WSL1, use the Windows executable:

```bash
OCD=./bin/openocd.exe
```

On native Linux with OSS CAD Suite on PATH, use `OCD=openocd` instead.
The native Linux variant has not been bench-tested in this qualification.

Detection only (default 1000 kHz):

```bash
"$OCD" -s openocd -f openocd/ulx5m-sram.cfg
```

Optional 100 kHz detection:

```bash
"$OCD" -s openocd -c "set JTAG_KHZ 100" -f openocd/ulx5m-sram.cfg
```

Require TAP ID 0x20000001, PASS: JTAG setup guard, and no JTAG or IR
capture errors. Detection only does not load a bitstream.

After building the diagnostic and arming Saleae, load volatile SRAM:

```bash
"$OCD" -s openocd \
    -c "set SRAM_BITSTREAM diagnostics/ulx5m-bram/readonly-build/screen.bit" \
    -f openocd/ulx5m-sram.cfg
```

Require the guard PASS and SRAM load command completed messages, with
no errors. This does not write SPI flash. Verify FPGA operation using
the diagnostic decoder, not merely OpenOCD completion.

## Qualification

Windows xPack OpenOCD 0.12.0+dev-02228-ge5888bda3-dirty (2025-10-04)
was tested from WSL1 on 2026-12-30. Detection passed at 1000 and 100 kHz;
read-only BRAM SRAM loading passed at 1000 kHz. All 64 BRAM halves
passed three scans with zero errors. See the diagnostic evidence.
The guard failure path and normal SPI boot restoration were not verified
in this run. PR 25 remains separate work on primary-specific safeguards.

The Tigard and GateMate configuration files were copied from OSS CAD
Suite 2026-12-05. Verify from the repository root:

```bash
sha256sum openocd/interface/ftdi/tigard.cfg openocd/fpga/gatemate.cfg
```

Expected hashes, respectively:

```text
d463833c32a5abb7545d7c645ad6110a63366809f0f7960a63f0be9dcc587b73
e5cc69d547722b17a831a4249af2eed529f5800e51cc626ca39eb1e7efb74cce
```
