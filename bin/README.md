# Hazard3-Doom bin

This directory contains precompiled Windows binaries, FPGA images, firmware images, a Ghidra extension, package inventory and checksum metadata, and supporting utilities for loading, debugging, and inspecting Hazard3-Doom.

The files are intended to support the Windows quick-start workflow without requiring WSL. Not every file is needed for every operation.

A prebuilt ULX3S-12F monitor ELF is included in `bin/`. For firmware loading, prefer the board-specific monitor produced by the matching complete build under `build/<board>/monitor/`. This keeps the monitor clock, memory map, linker placement, and loader protocol aligned with the FPGA image. Use the bundled ELF only after confirming that it matches the intended FPGA build.

## Directory contents

| File or directory | Purpose |
|---|---|
| `dfu-prefix.exe` | DFU image utility for adding, checking, or removing a device-specific prefix from a DFU file. Distributed with dfu-util. |
| `dfu-suffix.exe` | DFU image utility for adding, checking, or removing the standard USB DFU suffix from a DFU file. Distributed with dfu-util. |
| `dfu-util-static.exe` | Statically linked Windows build of `dfu-util`. It provides the same USB Device Firmware Upgrade command-line functions with fewer external runtime dependencies. |
| `dfu-util.exe` | USB Device Firmware Upgrade command-line utility for downloading firmware to, and where supported uploading firmware from, devices that implement USB DFU. Source: https://dfu-util.sourceforge.net |
| `fpga_ulx3s_12f.bit` | Prebuilt ULX3S-12F Hazard3 SoC and HDMI Doom bitstream. Target device: `LFE5U-12F-6CABGA381`. |
| `fpga_ulx3s_85f-25MHz-640x480.bit` | Prebuilt ULX3S-85F Hazard3 SoC and HDMI Doom bitstream, named for the 25 MHz / 640x480 configuration. Target device: `LFE5U-85F-6CABGA381` (speed grade 6). |
| `fpga_ulx3s_85f.bit` | Prebuilt ULX3S-85F Hazard3 SoC and HDMI Doom bitstream. Target device: `LFE5UM5G-85F-8CABGA381` (ECP5-5G, speed grade 8). Do not substitute this for the speed grade 6 build. |
| `fpga_ulx4m_ld.bit` | Prebuilt ULX4M-LD FPGA bitstream. Target device: `LFE5UM-85F-8CABGA381`. |
| `fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit` | FWPM maintenance writer, USB revision `0003`. **SRAM only. Never install in flash.** |
| `fpga_ulx5m_gs_blinky.bit` | ULX5M-GS minimal walking-LED secondary image for independent secondary boot and DFU/readback diagnostics. No USB runtime DETACH interface. |
| `fpga_ulx5m_gs_bootloader.bit` | ULX5M-GS SERV USB DFU primary, FWTF-RUNTIME profile, USB revision `0002`. Intended for flash address `0x000000` using the guarded runtime installation workflow. |
| `fpga_ulx5m_gs_bringup.bit` | ULX5M-GS V005 GateMate SRAM-only hardware test for JTAG configuration, PLL lock, and LED heartbeat. No CPU, USB DFU, or flash programming. |
| `fpga_ulx5m_gs_flash_data.bit` | ULX5M-GS flash-content read diagnostic used for flash read verification and backup/recovery work. This is a bitstream, not a flash backup. |
| `fpga_ulx5m_gs_flash_jedec.bit` | ULX5M-GS V005 SRAM-only, 25 MHz read-only SPI JEDEC-ID diagnostic. Displays the three flash ID bytes on D0-D7; no USB, DFU, flash erase, or programming. |
| `fpga_ulx5m_gs_por_probe-SRAM-ONLY.bit` | Original ULX5M-GS V005 input-only POR_EN diagnostic. **SRAM only. Never install in flash.** See [POR probe evidence](../diagnostics/ulx5m-por-probe/README.md). |
| `fpga_ulx5m_gs_runtime.bit` | ULX5M-GS walking-LED runtime secondary, USB revision `0100`. Supports USB DFU_DETACH to return to the primary. Intended for flash address `0x201000`. |
| `fujprog-v48-win64.exe` | Windows FPGA programming utility commonly used with ULX3S boards. Source: https://github.com/kost/fujprog |
| `gdb/` | Bundled RISC-V GDB executable and its runtime files. GDB connects to OpenOCD and loads a board-specific monitor ELF from the corresponding `build/<board>/monitor/` directory. |
| `ghidra-v12.1.3-wolfboot.zip` | Installable ghidra-wolfBoot extension for Ghidra 12.1.3 (JDK 21). Imports and inspects wolfBoot firmware manifests and payloads; supports SHA-256 digest verification, optional Ed25519 signature verification with a supplied public key, and explicitly configured encrypted-image decryption. See [Ghidra extension](#ghidra-extension). |
| `ghidra-v12.2-wolfboot.zip` | Installable ghidra-wolfBoot extension for Ghidra 12.2 (JDK 25). Imports and inspects wolfBoot firmware manifests and payloads; supports SHA-256 digest verification, optional Ed25519 signature verification with a supplied public key, and explicitly configured encrypted-image decryption. See [Ghidra extension](#ghidra-extension). |
| `hazard3-boot-monitor-ulx3s-12f.elf` | Prebuilt 32-bit RISC-V ELF for the ULX3S-12F boot monitor. Provides firmware and symbols for inspection and debugging; use for loading only with a matching FPGA build. |
| `hazard3-doom-ulx3s-12F.h3img` | Prebuilt Hazard3-Doom application image in the project-specific H3IMG format for ULX3S-12F. |
| `hazard3-doom-ulx3s-85F.h3img` | Prebuilt Hazard3-Doom application image in the project-specific H3IMG format for ULX3S-85F. |
| `hazard3-doom-ulx4m-ld.h3img` | Prebuilt Hazard3-Doom application image in the project-specific H3IMG format for ULX4M-LD-85F. |
| `INVENTORY.md` | Human-readable package inventory describing the files included in this `bin` directory. |
| `INVENTORY.sha256` | SHA-256 checksum manifest used to verify the integrity of packaged files. |
| `INVENTORY.tsv` | Tab-separated package inventory intended for scripts, tooling, and other machine-readable processing. |
| `libftdi1.dll` | Runtime library used by tools that communicate with FTDI USB devices. Keep it beside the executable that requires it. |
| `libusb-1.0.dll` | Runtime library used for USB communication. Keep it beside the executable that requires it. |
| `openFPGALoader-v1.2.0.exe` | v1.2.0 compiled from [tag/v1.2.0](https://github.com/trabucayre/openFPGALoader/releases/tag/v1.2.0). Source: https://github.com/trabucayre/openFPGALoader |
| `openFPGALoader.exe` | Default Windows FPGA programming utility: `v1.2.0-gojimmypi.1+6396a74`, built from [test fork commit 6396a74](https://github.com/gojimmypi-test/openFPGALoader/commit/6396a74). Standalone static Windows build. ULX5M/Tigard full-chip erase, restore, independent verification and boot qualified on predecessor `43b12de`; the versioned build passed SRAM programming at 1 MHz. See `scripts/openfpgaloader_defaults.py` for the pinned identity. The stock `openFPGALoader-v1.2.0.exe` remains the historical reference. |
| `openocd.exe` | OpenOCD JTAG debug server. It provides the connection between the FPGA JTAG interface and RISC-V GDB. |
| `putty.exe` | Windows serial-terminal utility for viewing the Hazard3 console and interacting with the running firmware. |
| `README.md` | This file. |
| `usbview.exe` | USB device viewer utility. See https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/usbview |
| `zadig-2.5.exe` | USB driver installation utility. It can install a libusb-compatible Windows driver when required by an FPGA programming or JTAG tool. Changing a device driver can affect other software that uses the same device. |

The table lists the inventoried files (with `gdb/` grouped as a directory) and the generated inventory manifests themselves. See [INVENTORY.md](INVENTORY.md) for individual GDB runtime files, exact sizes, and checksums.

### Optional local files

The following are not part of the current tracked-file inventory:

- `riscv-gcc/`: optional local xPack RISC-V GCC toolchain installed by `scripts/setup-xpack-riscv-gcc.cmd`. This directory is ignored by Git and is not redistributed as part of Hazard3-Doom.
- `fpga_ulx3s_85f-oct12.bit.bak`: local backup of an earlier ULX3S-85F bitstream, targeting `LFE5UM5G-85F-8CABGA381`. If present, it is not a current supported image and is not covered by the package inventory.

The native Linux `openFPGALoader` executable is not included in the current inventory. Under WSL, the Windows `openFPGALoader.exe` remains available for the established Tigard workflow.

## Typical roles

- FPGA configuration: use the prebuilt `.bit` file appropriate for the target board.
- USB DFU operations and DFU image preparation: `dfu-util.exe`, `dfu-util-static.exe`, `dfu-prefix.exe`, and `dfu-suffix.exe`.
- Firmware loading and debugging: `openocd.exe`, `gdb/`, and the board-specific monitor ELF produced under `build/<board>/monitor/`.
- Firmware inspection: inspect the board-specific monitor `.elf` and `.map` files in the corresponding build directory, or the bundled ULX3S-12F ELF. Use `ghidra-v12.1.3-wolfboot.zip` for wolfBoot firmware container inspection.
- Doom application image: use the board-specific `.h3img` file.
- ULX5M-GS bootloader and runtime application: `fpga_ulx5m_gs_bootloader.bit` and `fpga_ulx5m_gs_runtime.bit`, using the guarded runtime installation and DFU procedures. `fpga_ulx5m_gs_blinky.bit` is a separate minimal secondary diagnostic.
- Serial console: `putty.exe`.
- USB device inspection: `usbview.exe`.
- Package inventory and integrity verification: `INVENTORY.md`, `INVENTORY.tsv`, and `INVENTORY.sha256`.
- USB driver setup, only when needed: `zadig-2.5.exe`.

## ULX5M-GS bootloader and runtime images

The [production pair tested on December 24, 2026](https://github.com/gojimmypi-test/Hazard3-Doom/blob/3c306c49f7a10452d6f329e184dbd6d33aa0008f/bin/ulx5m-gs/91444761/README.md)
is now packaged under the canonical filenames listed below. The original
checksums, build receipts, input manifests and cold-start evidence remain
accessible in immutable Git history. The qualified source revision is
`914447610b705d12c2132ba6f2cfd25785708761`.

Physical qualification was performed on one ULX5M-GS V005 board with JP1
closed. The primary flash extent is `0x000000-0x07FFFF` and the secondary
flash extent is `0x201000-0x254FFF`, including erased padding.

The packaged primary and runtime secondary target ULX5M-GS V005. Both were built with seed 160 and OSS CAD Suite `2026-12-05`. Use SPI-active mode (SW1 OFF/OFF) for normal cold boot.

| Packaged image | Build output under `bootloader-serv/build-ulx5m-gs/` | Flash start | Bytes | SHA-256 |
|---|---|---|---:|---|
| `fpga_ulx5m_gs_bootloader.bit` | `bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit` | `0x000000` | 421539 | `a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5` |
| `fpga_ulx5m_gs_runtime.bit` | `runtime-secondary/top_ulx5m_gs_runtime_secondary-SOURCE-CANDIDATE.bit` | `0x201000` | 340730 | `940224921daf7de0eabb9bf421d85641fce1659481208a60694de8d069bf92dc` |
| `fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit` | `maintenance/top_ulx5m_gs_bootloader-SRAM-MAINTENANCE.bit` | **SRAM only** | 361610 | `67276add53f7f57c8976efa83724aece4a5ad7c28b54b810f4e773ede9ccd627` |

See the [release record](../bootloader-serv/ulx5m-gs-dfu-runtime.md#qualified-v005-release) for source commits, reproduction and physical results. FWPM runs from volatile SRAM but can program the primary partition when explicitly armed. Never pass it to a flash programmer or secondary updater.

The primary supports persistent DFU recovery and a host claim during its approximately 11-second startup window. Normal startup loads the runtime secondary, which displays walking LEDs. The runtime accepts USB DFU_DETACH; the host then rediscovers and claims the primary on the same physical USB port. The standalone blinky image does not support USB-only return.

Use [`scripts/factory-install-ulx5m-bootloader.py`](../scripts/README.md#programming-and-debugging) for guarded installation. The default command validates both packaged images offline; `install` requires separate flash-write authorizations and hardware checks. No FPGA toolchain is required for the packaged pair. Developers can select both locally qualified build outputs with `--from-build`. The new guided installation path is intended for new or erased boards and boards with an existing GateMate primary, including an absent secondary; end-to-end hardware qualification of this path remains pending. Use `test-factory-flash` for non-writing factory inspection with independent native SPI and JTAG reads. Do not pass the primary as a secondary DFU payload. The PicoRV32 USB probe is no longer packaged.

For an existing USB-readable primary and runtime, the separate [guarded native USB primary installation](../scripts/README.md#guarded-native-usb-primary-installation) requires source-qualified artifacts and preserves the secondary.

## Manual Build

The following historical build commands were used for the qualified source revision above, with OSS CAD Suite `2026-12-05`. Run them from the repository root with the matching source, dependencies and toolchain. Building the latest `develop` is not guaranteed to reproduce the packaged hashes. No rebuild is required to use the packaged pair.

```bash
make -C bootloader-serv -f Makefile.ulx5m-gs \
    build qualify DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1 SEED=160

make -C bootloader-serv -f Makefile.ulx5m-gs \
    runtime-secondary-build runtime-secondary-qualify \
    SEED=160 NEXTPNR_EXTRA_ARGS=--tmg-ripup
```

## Examples

Program the speed grade 6 ULX3S-85F FPGA bitstream (Windows PowerShell or CMD, from the repository root). Confirm the fitted FPGA device before selecting a bitstream:

```DOS
.\bin\fujprog-v48-win64.exe .\bin\fpga_ulx3s_85f-25MHz-640x480.bit
```

The Windows executable can also be called from a WSL Bash prompt:

```bash
./bin/fujprog-v48-win64.exe ./bin/fpga_ulx3s_85f-25MHz-640x480.bit
```

Program the ULX5M-GS V005 diagnostics into volatile FPGA SRAM using Tigard JTAG (Windows, from repo root):

```DOS
.\bin\openFPGALoader.exe -c tigard --freq 100k -m .\bin\fpga_ulx5m_gs_bringup.bit
.\bin\openFPGALoader.exe -c tigard --freq 100k -m .\bin\fpga_ulx5m_gs_flash_jedec.bit
```

Use the Tigard JTAG 1.8 V setting with the ULX5M powered externally. If JTAG programming completes but the design does not start, power off both devices; power on Tigard first, then ULX5M, and retry. These `.bit` files configure volatile SRAM only; power cycling removes them.

The JEDEC diagnostic was verified on ULX5M-GS V005 hardware: the LED readout is `1F 42 16`, identifying the fitted AT25QL321 (32 Mbit / 4 MiB). D0-D7 initially display `0x1f`; BTN1 cycles through `0x42`, `0x16`, then `0x1f`; holding BTN2 displays byte indexes `0x81`, `0x82`, or `0x84`. The downloaded bitstream has SHA-256 `27fe241b5bbe0879e59168297d3d97a6e1850355f8dd1cf116c737181c928556`. Its SPI command is read-only (`0x9f`); it does not implement flash-content reads or DFU.

Start OpenOCD using the VisualGDB script (Windows PowerShell or CMD, from the repository root):

```DOS
.\VisualGDB\start-openocd.cmd
```

With OpenOCD already running, load the monitor from the matching complete board build. For example, ULX3S 85F (Windows PowerShell or CMD, from the repository root):

```DOS
.\bin\gdb\riscv-none-elf-gdb.exe -batch -x .\scripts\gdb\load-ulx3s-85f-monitor.gdb
```

The corresponding helpers are:

```text
scripts/gdb/load-ulx3s-85f-monitor.gdb
scripts/gdb/load-ulx3s-12f-monitor.gdb
scripts/gdb/load-ulx4m-ld-85f-monitor.gdb
```

## Ghidra extension

`ghidra-v12.1.3-wolfboot.zip` is the prebuilt installation archive, not the Ghidra application itself and not a firmware image. It targets Ghidra 12.1.3 and requires a compatible Ghidra installation with JDK 21. No FPGA board, RISC-V toolchain, or Gradle build is needed to install the prebuilt extension.

1. Open the Ghidra project window.
2. Select **File > Install Extensions** and use the add control to select `bin/ghidra-v12.1.3-wolfboot.zip`.
3. Enable `ghidra-wolfboot` and restart Ghidra.
4. Import a standalone wolfBoot image using the **wolfBoot Firmware Image** loader. Select the target processor and specify the actual header size and payload address when mapping executable firmware.

The extension supports manifest and payload inspection, SHA-256 digest verification, optional Ed25519 signature verification, and decryption of supported encrypted update packages with explicitly supplied key/IV files. Direct encrypted import is implemented, but its Ghidra acceptance, Linux CI, and genuine upstream encryption-tool interoperability are still pending according to the bundled extension README. Digest or signature verification is not proof of boot authorization. Compatibility with Ghidra 12.2 is not established by this package.

For build, update, and usage instructions, see [ghidra/wolfBoot/README.md](../ghidra/wolfBoot/README.md) and the [Ghidra user guide](../docs/user-guide/ghidra-wolfboot.rst).

## Runtime notes

- Keep `libftdi1.dll` and `libusb-1.0.dll` in this directory unless a tool-specific subdirectory already contains the required copy.
- Use the Windows `openFPGALoader.exe` from WSL for the established Tigard workflow. A separately installed native Linux build is not covered by the current package inventory.
- `dfu-util-static.exe` is provided as an alternative to `dfu-util.exe` when a self-contained build is preferable.
- Do not install or replace a USB driver with Zadig unless the current driver is incompatible with the selected programming or debugging tool.
- Close other FPGA programming, serial-terminal, or JTAG applications before starting OpenOCD if they might already have the target USB interface open.
- Prefer monitor `.elf` and `.map` files from the matching board-specific build directory. The bundled ULX3S-12F ELF is an exception to the usual build-output location; no corresponding `.map` file is included.
- Select FPGA images by target device and board, not just FPGA capacity. The part identifiers in the directory table were read from the bitstream headers; they do not establish timing closure or compatibility with a particular monitor image.

## Third-party software

The utilities in this directory remain subject to their respective upstream licenses. Consult each upstream project for source code, license terms, and updated releases.

See [LICENSES](../LICENSES)
