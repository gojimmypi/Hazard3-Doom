[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![FPGA Build](../../actions/workflows/fpga-builds.yml/badge.svg)](../../actions/workflows/fpga-builds.yml)
[![Verilog nettype](../../actions/workflows/check-nettype.yaml/badge.svg)](../../actions/workflows/check-nettype.yaml)
[![Tiny Tapeout](../../actions/workflows/tt-fpga-ulx.yaml/badge.svg)](../../actions/workflows/tt-fpga-ulx.yaml)
[![Documentation](../../actions/workflows/docs.yml/badge.svg)](../../actions/workflows/docs.yml)
[![Deploy Web UI](../../actions/workflows/pages.yml/badge.svg)](../../actions/workflows/pages.yml)
[![Ghidra wolfBoot regression tests](https://github.com/gojimmypi/Hazard3-Doom/actions/workflows/ghidra-wolfboot.yml/badge.svg)](https://github.com/gojimmypi/Hazard3-Doom/actions/workflows/ghidra-wolfboot.yml)
[![Renode regression tests](https://github.com/gojimmypi/Hazard3-Doom/actions/workflows/renode.yml/badge.svg)](https://github.com/gojimmypi/Hazard3-Doom/actions/workflows/renode.yml)

# Hazard3-Doom for ULX3S and ULX4M

**Release v0.2.0 warning (ULX3S 85F):** The default nextpnr FPGA target
is incorrectly set to `--um5g-85k` instead of `--85k --speed 6` for the
`LFE5U-85F-6`. Bitstreams and timing results built with this setting may be
unreliable for the intended device. The default will be corrected in v0.2.1
and later releases. See [ulx3s/Hazard3-Doom #21](https://github.com/ulx3s/Hazard3-Doom/issues/21)
and [ulx3s/Hazard3 #10](https://github.com/ulx3s/Hazard3/issues/10).

There's a new lower frequency, lower resolution ULX3S 85F prebuilt file: `bin/fpga_ulx3s_85f-25MHz-640x480.bit`

This repository contains the standalone monitor firmware, loadable Doom image,
UART upload tools, Hazard3-specific DoomGeneric port, and board build wrappers
used by the ULX3S and ULX4M Doom projects.

This `Hazard3-Doom` is intentionally separate from upstream [Wren6991/Hazard3](https://github.com/Wren6991/Hazard3). 
The compatible hardware is maintained on the [ulx-doom branch of the ulx3s/Hazard3 fork](https://github.com/ulx3s/Hazard3/tree/ulx-doom) 
and consumed as a pinned submodule under `third_party/Hazard3`. The Doom application and monitor remain owned by this repository.

Local `/web/` [Device Tool](https://hazard3-doom.readthedocs.io/en/latest/user-guide/web-tool.html) is automatically 
deployed to GitHub Pages at [ulx3s.github.io/Hazard3-Doom/](https://ulx3s.github.io/Hazard3-Doom/).

Quick Start walk-through: https://ulx3s.github.io/ulx-doom/

Full details: https://hazard3-doom.readthedocs.io/

## Objective

Hazard3-Doom is an educational and experimental FPGA/RISC-V project.

It is provided for learning, research, development, and experimentation.
Hardware designs and software are provided without warranty. Users are
responsible for evaluating the suitability and safety of the project for
their intended application.

See the applicable [licenses](./LICENSES/README.md) for the complete warranty and liability terms.

## Repository scope

Included here:

- the resident Hazard3 monitor and UART image/WAD loaders;
- the linked Doom image and its monitor ABI;
- the ULX3S/ULX4M memory profiles and indexed HDMI software interface;
- host-side Python upload tools: `doom/upload-doom-image.py` and `doom/upload-wad.py`;
- [VisualGDB settings](./VisualGDB/) for building monitor ELF and JTAG debugging in Windows;
- pinned Hazard3 and DoomGeneric submodules in [./third_party/](./third_party/);
- ULX3S and ULX4M-LD board build wrappers;
- prebuilt FPGA bitstreams in [./bin/](./bin/);

Not included here:

- the RISC-V or FPGA toolchains;
- a Doom IWAD.

The monitor and Doom image require a compatible ULX3S or ULX4M Hazard3 FPGA
build implementing monitor ABI version 3, the documented SDRAM map, the cached
SDRAM path, and the indexed HDMI presentation registers.

## Source layout

```text
Hazard3-Doom/
|-- benchmarks/coremark      Hazard3 ULX3S specific CoreMark port
|-- bin/                     Windows executables, prebuilt FPGA bitstreams, and prebuilt Doom image.
|-- src/                     resident monitor entry point, linker script, and main
|-- doom/                    Doom port, image/WAD protocols, and host uploaders
|-- scripts/                 monitor, board, load, and submodule scripts
|-- VisualGDB/               Visual Studio + VisualGDB project settings
|-- third_party/Hazard3/     pinned Hazard3 hardware submodule
|-- third_party/doomgeneric/ pinned DoomGeneric source submodule
|-- docs/                    ownership and upstream contribution notes
|-- wads/                    local IWAD location (WAD files are ignored by Git)
`-- build/                   all generated outputs (ignored by Git)
```

## Prerequisites

The documented and tested build-from-source environment is Ubuntu Linux, either
natively or through **WSL with Ubuntu** on Windows. The repository build and
development scripts use Bash. On Windows, run the repository `.sh` scripts from
WSL/Bash rather than PowerShell or `cmd.exe`. Native Windows is used only where
a step is explicitly labeled for PowerShell, `cmd.exe`, a COM port, or a bundled
Windows `.exe`.

For FPGA builds, the recommended toolchain is the prebuilt
[OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build). It provides
Yosys, nextpnr, Project Trellis/ecppack, and related tools for Linux, macOS, and
Windows. On Ubuntu/WSL, `./scripts/full-install.sh` installs the project's
expected OSS CAD Suite and other known-good dependencies. That convenience
installer is Ubuntu/WSL-specific; on macOS or another Linux distribution,
install the equivalent tools for that platform and make them available on
`PATH`.

Install a compatible RISC-V bare-metal GCC/GDB toolchain on `PATH`. Normal
discovery accepts `riscv-none-elf-*`, `riscv32-unknown-elf-*`, and
`riscv64-unknown-elf-*` tool names. xPack RISC-V GCC also works when its `bin`
directory is on `PATH`.

On Ubuntu/WSL, one distribution-provided option is:

```bash
sudo apt-get update
sudo apt-get install gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf
```

On macOS or another Linux distribution, install an equivalent bare-metal RISC-V
GCC package for that platform or use xPack. Package names vary, so searching for
`RISC-V bare-metal GCC install <distribution name or macOS>` is a practical way
to find current platform-specific instructions.

Use `TOOLCHAIN_PREFIX` only when you need to select a specific installation:

```bash
TOOLCHAIN_PREFIX=riscv-none-elf- ./scripts/build.sh
```

The historical `/opt/riscv/bin/riscv32-unknown-elf-` prefix remains supported
for compatibility, but installing the toolchain under `/opt` is not required.

Python 3 and `pyserial` are required for UART uploads:

```bash
python3 -m pip install pyserial
```

For an optional native-Windows UART upload environment, use the Windows Python
executable explicitly:

```powershell
python.exe -m pip install pyserial
```

ShellCheck is optional and is used only for repository shell-script validation;
it is not required for normal builds.

## Clone and initialize submodules

Use a recursive clone so Hazard3, DoomGeneric, and the nested Hazard3 support
submodules are initialized together:

```bash
git clone --recursive https://github.com/ulx3s/Hazard3-Doom.git
```

For an existing checkout:

```bash
./scripts/setup-submodules.sh
```

or manually re-initialize submodules:

```bash
git fetch
git pull
git submodule sync --recursive
git submodule update --init --recursive
```

The compatibility command below initializes only DoomGeneric:

```bash
./scripts/setup-doomgeneric.sh
```

Normal builds use the pinned DoomGeneric fork. Development builds may use local
DoomGeneric changes by setting `HAZARD3_DOOM_ALLOW_DIRTY_DOOMGENERIC=1`.

### FPGA configuration and timing sweeps

Board profiles, FPGA device selection and clock configurations
are independent settings. Always select the exact FPGA part
installed on the board.

For available options, defaults and examples, see:

- [Scripts README](./scripts/README.md)
- [Board profiles](./docs/reference/board-profiles.rst)
- [Timing and seed sweeps](./docs/reference/timing-sweeps.rst)
- [SERV bootloader sweeps](./docs/bootloader-sweep.md)

## Board profiles

| Board       | Memory profile                  | System clock | External-memory clock/profile |
|-------------|---------------------------------:|-------------:|-------------------------------|
| ULX3S 85F    |    `64m`                         |       50 MHz | native SDR SDRAM              |
| ULX3S 12F    |    `32m` default; `64m` optional |       40 MHz | native SDR SDRAM              |
| ULX4M-LD 85F |    `64m`                         |       40 MHz | LiteDRAM user 60 MHz, init/ref 25 MHz |
| ULX4M-LS 85F |    `32m`                         |       50 MHz | native SDR SDRAM              |

The `64m` profile is the default for the 85F targets. The ULX3S 12F wrapper
defaults to `32m`. The profile used for the monitor, Doom image, and WAD
uploader must match.


ULX4M-LD uses device-specific generated LiteDRAM profiles. The current Micron
`MT41K512M16HA` population is hardware-qualified; the project also supports the
Alliance `AS4C256M16D3` population without changing the `ahb_litedram.v` AHB
bridge interface. Hazard3-Doom intentionally exposes only the 64 MiB software
map even when the physical DDR device is larger.

Regenerate both SERV and VexRisc cores for the fitted device by passing its
physical part number to
`third_party/Hazard3/example_soc/third_party/LiteDRAM/regenerate-ulx4m.sh`.
The editable LiteDRAM inputs are the checked-in YAML files beneath that
directory's `configs/` tree.

The authoritative ECP5 routing defaults are defined once in
`scripts/build-ecp5-bitstream-common.sh`; the board-specific wrappers consume
those shared values rather than carrying their own seed literals. The release
validation records in `docs/reference/board-profiles.rst` preserve the exact
seed and measured timing for each selected route.

The checked-in sweep summaries record the current timing results. The frozen
ULX4M-LD seed-2 checkpoint is also hardware-qualified on the Micron-populated
board, including
the complete DDR qualification, heap stress, Doom smoke, and RV32-from-DDR
execution tests. See
`docs/reference/board-profiles.rst` and `docs/reference/timing-sweeps.rst` for
the exact hashes and qualification caveats.


## Source and build ownership

The repository boundary is intentional:

| Item | Owner | Location |
|---|---|---|
| Doom monitor and loaders | Hazard3-Doom | `src/` and `doom/` |
| Complete board build wrappers | Hazard3-Doom | `scripts/build-*-doom.sh` |
| Hazard3 CPU and reusable SoC hardware | Hazard3 | `third_party/Hazard3/` |
| Board synthesis Makefiles and constraints | Hazard3 | `third_party/Hazard3/example_soc/synth/` |
| DoomGeneric upstream source | DoomGeneric | `third_party/doomgeneric/` |

The two complete board build wrappers were adapted from the temporary scripts
previously stored under `Hazard3/example_soc/synth/`. They now belong here
because they build the FPGA, the application monitor, and the Doom image as one
application release. The board Makefiles remain in Hazard3 because they build
reusable hardware targets without owning the Doom application.

See `docs/architecture/repositories.rst` for repository ownership and upstream
boundaries.

## Build complete board targets

ULX3S 85F:

```bash
./scripts/build-ulx3s-85f-doom.sh
```

ULX3S 12F:

```bash
./scripts/build-ulx3s-12f-doom.sh
```

ULX4M-LD 85F:

```bash
./scripts/build-ulx4m-ld-doom.sh
```

The normal complete-build routes use the target-specific defaults from
`scripts/build-ecp5-bitstream-common.sh` and must close every required clock.
A complete rebuild can change the synthesized
netlist when the resident monitor or generated LiteDRAM profile changes, so
rerun timing and DDR qualification for a release artifact rather than assuming
that a seed remains valid. `ALLOW_TIMING_FAILURE=1` is reserved for explicit
ULX4M-LD sweep experiments and must not be used for a release build.

For the 0.2.0 release, the ``ULX4M Bootloader`` GitHub Actions workflow pins
OSS CAD Suite to ``2026-09-14`` rather than following the latest nightly. A
later nightly exposed an existing input-only ECP5 ``TRELLIS_IO`` issue, so the
RTL cleanup and deliberate toolchain update are deferred to 0.3.0. Keep the
0.2.0 pin when reproducing that release.

The wrappers build the FPGA in the pinned Hazard3 submodule, then copy the final
bitstream into this repository:

```text
build/fpga_ulx3s_12f.bit
build/fpga_ulx3s_85f.bit
build/fpga_ulx4m_ld.bit
build/ulx3s/monitor/hazard3-boot-monitor.elf
build/ulx3s/doom-image/hazard3-doom.h3img
build/ulx3s/hazard3-boot-monitor.hex
build/ulx3s-12f/monitor/hazard3-boot-monitor.elf
build/ulx3s-12f/doom-image/hazard3-doom.h3img
build/ulx3s-12f/hazard3-12f-bootstrap.hex
build/ulx4m-ld/monitor/hazard3-boot-monitor.elf
build/ulx4m-ld/doom-image/hazard3-doom.h3img
build/ulx4m-ld/hazard3-boot-monitor.hex
```

Synthesis and routing still use an ignored working preload below the Hazard3
checkout because the upstream RTL refers to that location. The complete 85F
wrappers copy the usable preload into their board directory under `build/`;
tracked files in the submodule are not edited.

Set `HAZARD3_ROOT` to test another Hazard3 checkout without changing the
submodule pointer:

```bash
HAZARD3_ROOT=/mnt/c/workspace/Hazard3 \
    ./scripts/build-ulx3s-85f-doom.sh
```

## Build the resident monitor

The scripts are independent of the current working directory.

ULX3S:

```bash
./scripts/build.sh
```

ULX4M-LD:

```bash
HAZARD3_MEMORY_PROFILE=64m \
HAZARD3_SYS_CLK_HZ=40000000 \
    ./scripts/build.sh
```

To keep a software-only 40 MHz monitor separate from the resident preload while
testing an already-qualified FPGA image:

```bash
HAZARD3_BUILD_DIR="$PWD/build/ulx4m-ld-40mhz/monitor" \
HAZARD3_MEMORY_PROFILE=64m \
HAZARD3_SYS_CLK_HZ=40000000 \
    ./scripts/build.sh
```

ULX4M-LS:

```bash
HAZARD3_MEMORY_PROFILE=32m \
HAZARD3_SYS_CLK_HZ=50000000 \
    ./scripts/build.sh
```

Output:

```text
build/hazard3-boot-monitor.elf
build/hazard3-boot-monitor.map
```

## Load the resident monitor

Keep OpenOCD running on `localhost:3333` and disconnect VisualGDB before using
the batch loader:

```bash
./scripts/load-firmware.sh
```

An explicit ELF path may be supplied as the first argument:

```bash
./scripts/load-firmware.sh /path/to/hazard3-boot-monitor.elf
```

The loader halts the target, loads and compares the ELF sections, sets `_start`,
resumes the CPU, and disconnects.

For ULX4M-LD, the working Tigard arrangement is permanent: FT2232H Interface 0
uses the FTDI VCP driver for the 115200 UART, while Interface 1 uses libusbK for
OpenOCD JTAG (`ftdi channel 1`). The correct LFE5UM-85F IDCODE is
`0x01113043`. The established setup does not connect a target reset wire.

ULX4M DFU programming uses VID:PID `1d50:614b`, alternate setting 0. After
writing a user image, explicitly leave DFU to execute it:

```bash
./bin/dfu-util.exe -a 0 -e
```

Once the monitor is running, `s` should report `external_memory_ready=YES` and
LiteDRAM `init_done=YES`, `init_error=NO`, `pll_locked=YES`,
`user_clock_ready=YES`, and `ready=YES`. Run `q` for the complete DDR
qualification; the qualified checkpoint also passes `k`, `d`, and `x`.

Monitor commands used by Doom are:

```text
l    receive a packaged Doom image over UART
w    receive an IWAD into the reserved SDRAM region
j    launch the validated Doom image and IWAD
```

## Build the linked Doom image

64m ULX3S 85F or ULX4M-LD:

```bash
HAZARD3_MEMORY_PROFILE=64m ./doom/build-doom-image.sh
```

32m ULX3S 12F default build or ULX4M-LS:

```bash
HAZARD3_MEMORY_PROFILE=32m ./doom/build-doom-image.sh
```

Output:

```text
build/doom-image/hazard3-doom.elf
build/doom-image/hazard3-doom.map
build/doom-image/hazard3-doom.bin
build/doom-image/hazard3-doom.h3img
```

A compile-only object-size report is available with:

```bash
./doom/build-size-probe.sh
```

Its generated objects are placed under `build/doom-size-probe/`.

## Upload the Doom image and IWAD

**NOTE:** If Doom is _already_ running, connect to the UART with a serial terminal 
such as putty and press `Ctrl-X` to exit to monitor program that will listen 
for a new upload. See also the [return-to-monitor.py](./scripts/return-to-monitor.py) 
and [restart-from-monitor.py](./scripts/restart-from-monitor.py) scripts.

Close PuTTY or any other program that owns the UART port.

Upload the executable image without launching it:

```bash
python3 doom/upload-doom-image.py \
    build/doom-image/hazard3-doom.h3img \
    --port COM7
```

PowerShell:

```powershell
python.exe .\doom\upload-doom-image.py `
    .\build\doom-image\hazard3-doom.h3img `
    --port COM7
```

Then upload a legally obtained IWAD and launch:

```powershell
python.exe .\doom\upload-wad.py `
    C:\path\to\doom1.wad `
    --port COM7 `
    --memory-profile 64m `
    --launch
```

Use `--memory-profile 64m` for ULX3S 85F and ULX4M-LD.

Use `--memory-profile 32m` for the default ULX3S 12F build and ULX4M-LS.
An explicitly built 64m ULX3S 12F image must instead use `64m`. The monitor,
Doom image, and WAD uploader must always use the same profile.

Expected transfer markers:

```text
H3L READY
H3L DATA
H3L OK
H3W READY
H3W DATA
H3W OK
```

Expected startup markers include:

```text
Doom SDRAM image startup
  monitor ABI: PASS
Doom platform: cached indexed renderer + block-RAM HDMI initialized
Doom renderer: first indexed block-RAM frame queued
Doom interactive HDMI loop: READY
```

## Memory map

The internal 128 KiB SRAM map is shared by all targets:

- `0x00000000-0x0000ffff`: monitor, traps, and monitor/Doom stack
- `0x00010000-0x0001f9ff`: Doom 320x200 indexed working screen
- `0x0001fa00-0x0001ffff`: unused internal SRAM

The `64m` profile used by ULX3S 85F, ULX4M-LD, and optional 64m ULX3S 12F builds is:

- `0x20000000-0x23ffffff`: physical 64 MiB external memory
- `0x24000000-0x27ffffff`: uncached diagnostic alias
- `0x20100000-0x203fffff`: cached linked Doom image
- `0x20400000-0x22bfffff`: cached Doom heap and zone memory
- `0x22c00000-0x23bfffff`: cached IWAD reservation, 16 MiB
- `0x23c00000-0x23ffffff`: uncached video reservation

The `32m` profile used by the default ULX3S 12F build and ULX4M-LS is:

- `0x20000000-0x21ffffff`: physical 32 MiB SDRAM
- `0x24000000-0x25ffffff`: uncached diagnostic alias
- `0x20100000-0x203fffff`: cached linked Doom image
- `0x20400000-0x20ffffff`: cached Doom heap, 12 MiB
- `0x21000000-0x21bfffff`: cached IWAD reservation, 12 MiB
- `0x21c00000-0x21ffffff`: uncached video reservation

The HDMI controller registers remain at `0x4000c000`.

## Rendering and controls

The standard Doom build renders a 320x200 8-bit indexed screen and presents
completed frames through the direct APB-to-EBR path, swapping the inactive
block-RAM framebuffer during vertical blank. A hardware palette converts
indices to RGB332 during scanout.

An experimental native 400x240 renderer/source mode is available by setting
`HAZARD3_DOOM_HDMI_RESOLUTION=400x240`; 320x200 remains the default.

UART controls:

```text
Escape      menu/back
W / S       forward/back or menu up/down
A / D       turn or adjust menu value
Z / C       strafe left/right
F or Space  fire
E           use/open
M or Tab    automap
P           pause
1-7         select weapon
Enter       select
Ctrl-X      exit Doom and return to the monitor
```

Sound remains stubbed in this milestone.

## VisualGDB

For Windows users, the VisualGDB project settings are included under `VisualGDB/`.

The target ELF is `build/hazard3-boot-monitor.elf`. The GDB startup helper is
`scripts/hazard3-debug.gdb`. Per-user `.user` files are intentionally excluded.

## Tiny Tapeout

These files are included only for testing the Tiny Tapeout workflows:

- `info.yaml`
- `src/config.json`
- `src/project.v`
 
## Licensing and WAD files

DoomGeneric is licensed under GPL-2.0 and is included as a pinned submodule.
Hazard3 is licensed under Apache-2.0 and is included as a pinned submodule.
Original Hazard3-Doom files use the license identified by their SPDX headers;
see `LICENSING.md` for project policy and `LICENSES/` for complete texts and
third-party notices.

Do not commit or redistribute commercial Doom IWAD files. Obtain an IWAD
legally and keep it outside Git or under the ignored `wads/` directory.

### Discord channel

- [https://discord.gg/qwMUk6W](https://discord.gg/qwMUk6W) (problems/question/general chat); [#hazard3-doom](https://discord.com/channels/690209441953480758/1546280673822642186)

### Gitter channel

- [https://gitter.im/ulx3s/Lobby](https://gitter.im/ulx3s/Lobby) (Focused on development)

### Email

- [ulx3s.fpga@gmail.com](mailto:ulx3s.fpga@gmail.com) (If you do not use chats)
