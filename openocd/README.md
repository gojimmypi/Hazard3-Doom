# Hazard3 Doom openocd

## WSL1

### ULX5M

Call the windows executable from the WSL1 shell from the repository root:

```
./bin/openocd.exe -s openocd -f openocd/ulx5m-sram.cfg
```

or lower speed:

```bash
./bin/openocd.exe -s openocd \
    -c "set JTAG_KHZ 100" \
    -f openocd/ulx5m-sram.cfg
```

Expect output like:

```text
gojimmypi:/mnt/c/workspace/Hazard3-Doom-gojimmypi-test
$ ./bin/openocd.exe -s openocd -f openocd/ulx5m-sram.cfg
xPack Open On-Chip Debugger 0.12.0+dev-02228-ge5888bda3-dirty (2025-10-04-22:44)
Licensed under GNU GPL v2
For bug reports, read
        http://openocd.org/doc/doxygen/bugs.html
Info : clock speed 1000 kHz
Info : JTAG tap: gatemate.tap tap/device found: 0x20000001 (mfg: 0x000 (<invalid>), part: 0x0000, ver: 0x2)
Warn : gdb services need one or more targets defined
PASS: JTAG setup guard
Detection only; no bitstream loaded
shutdown command invoked
gojimmypi:/mnt/c/workspace/Hazard3-Doom-gojimmypi-test
$
```

Load a ULX5M bitstream into volatile FPGA SRAM using JTAG OpenOCD. This operation does not program SPI flash.

```
./bin/openocd.exe -s openocd \
    -c "set SRAM_BITSTREAM diagnostics/ulx5m-bram/readonly-build/screen.bit" \
    -f openocd/ulx5m-sram.cfg
```

Expect output like:

```text
gojimmypi:/mnt/c/workspace/Hazard3-Doom-gojimmypi-test
$ ./bin/openocd.exe -s openocd \
    -c "set SRAM_BITSTREAM diagnostics/ulx5m-bram/readonly-build/screen.bit" \
    -f openocd/ulx5m-sram.cfg
xPack Open On-Chip Debugger 0.12.0+dev-02228-ge5888bda3-dirty (2025-10-04-22:44)
Licensed under GNU GPL v2
For bug reports, read
        http://openocd.org/doc/doxygen/bugs.html
diagnostics/ulx5m-bram/readonly-build/screen.bit
Info : clock speed 1000 kHz
Info : JTAG tap: gatemate.tap tap/device found: 0x20000001 (mfg: 0x000 (<invalid>), part: 0x0000, ver: 0x2)
Warn : gdb services need one or more targets defined
PASS: JTAG setup guard
Loading volatile SRAM: diagnostics/ulx5m-bram/readonly-build/screen.bit
SRAM load command completed
shutdown command invoked
```
