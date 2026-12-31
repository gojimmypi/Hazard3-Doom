# Hazard3-Doom Scripts

Build, setup, programming, debugging, validation, benchmarking, source-audit,
and cleanup utilities for the Hazard3-Doom ULX3S and ULX4M-LD targets.

The scripts are intended to be run from the repository root unless a script's
usage text says otherwise. Most Bash scripts resolve the repository root from
their own location, so they also work when launched from another directory.

See the full Quick Start overview at https://ulx3s.github.io/ulx-doom/

Sweep summaries (latest: OSS CAD Suite `2026-12-05`; older reports are retained):

- [ULX3S-12F](./build-ulx3s-12f-sweep_summary.md)
- [ULX3S-45F](./build-ulx3s-45f-sweep_summary.md)
- [ULX3S-85F](./build-ulx3s-85f-sweep_summary.md)
- [ULX4M-LD](./build-ulx4m-ld-sweep_summary.md)
- [ULX5M-GS](./build-ulx5m-gs-sweep_summary.md)

## Quick Start

Complete board builds:

```bash
./scripts/build-ulx3s-12f-doom.sh
./scripts/build-ulx3s-85f-doom.sh
./scripts/build-ulx4m-ld-doom.sh
```

The board wrappers build the monitor, FPGA bitstream, and Doom image with a
matched memory/clock profile. Existing nonempty FPGA bitstreams may be reused
where supported; set `FORCE_BITSTREAM_REBUILD=1` when a fresh route/bitstream is
required. Normal bitstream builds synthesize before routing.

For ULX4M-LD only, `SKIP_SYNTH=1` preserves and routes the existing synthesized
`fpga_ulx4m_ld.json` instead of invoking Make/Yosys. Combine it with
`FORCE_BITSTREAM_REBUILD=1` to reroute and repack a deliberately frozen netlist:

```bash
SKIP_SYNTH=1 \
FORCE_BITSTREAM_REBUILD=1 \
    ./scripts/build-ulx4m-ld-bitstream.sh
```

The frozen-netlist path requires the recorded system-clock and LiteDRAM-CPU
profiles to match the requested build. It prints the JSON SHA256 before
nextpnr and never deletes or replaces the JSON when a profile check fails.
Synthesized JSON, synthesis logs, profile stamps, routed outputs, and sweep
results are written below the main repository's ignored `build/` directory;
the Hazard3 submodule supplies source files and constraints only.

Current primary profiles are:

| Target | Memory profile | Hazard3 clock | Doom/video profile |
| --- | --- | --- | --- |
| ULX3S 85F | `64m` | 25 MHz default; 40/50 selectable | 320x200 default; extended modes optional |
| ULX3S 12F | `32m` default, `64m` optional | 40 MHz | 320x200 compact SDRAM scanout |
| ULX4M-LD 85F | `64m` | 40 MHz | 320x200 default |
| ULX5M-GS | `32m` | 25 MHz | Phase-1 headless target |

The monitor, FPGA configuration, Doom image, and SDRAM map must use compatible
settings. Do not mix 32 MiB and 64 MiB software images.

The authoritative board-specific nextpnr defaults are kept together in
`ecp5-board-defaults.sh`. The board wrappers consume those shared
settings, so this README does not maintain a second copy of the seed values.
They are convenience baselines, not permanent optima: rerun a seed sweep after
placement-sensitive RTL, memory, video, clock, or toolchain changes.

## Build Scripts

- `build.sh` - Builds the shared Hazard3 monitor firmware. Defaults to the 64 MiB map at 50 MHz. Unless `TOOLCHAIN_PREFIX` is set, it searches `PATH` for supported RISC-V bare-metal prefixes (`riscv-none-elf-*`, `riscv32-unknown-elf-*`, or `riscv64-unknown-elf-*`) and uses the historical `/opt/riscv/bin/riscv32-unknown-elf-*` location only as a compatibility fallback; accepts `HAZARD3_MEMORY_PROFILE`, `HAZARD3_SYS_CLK_HZ`, `HAZARD3_BUILD_DIR`, `TOOLCHAIN_PREFIX`, and `HAZARD3_MONITOR_LINKER_SCRIPT` overrides.
- `build-ecp5-bitstream-common.sh` - Internal shared ECP5 synthesis/place-and-route implementation used by the board-specific bitstream wrappers. Normally do not invoke it directly.
- `build-ulx3s-85f-bitstream.sh` - ULX3S 85F entry point for the shared ECP5 flow.
- `build-ulx3s-85f-doom.sh` - Complete ULX3S 85F build: monitor, boot image, FPGA bitstream, Doom image, and SD-card staging files under `build/ulx3s-85f/`. Select the system clock with `HAZARD3_ULX3S_85F_SYS_CLK_MHZ=25|40|50` (default 25); the monitor and RTL use the same value. `40` and `50` are experimental until they pass timing at `--85k --speed 6`. At 40/50 MHz, `HAZARD3_ULX3S_85F_REGISTERED_READ_HITS=1` is the default; override with `0` only for comparisons. `HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1` retains the original EBR write buffer; set it to `0` for the experimental one-wait-state write-to-read collision implementation (not yet hardware qualified).
- `build-ulx3s-12f-bitstream.sh` - ULX3S 12F entry point for the shared ECP5 flow. Defaults to `HAZARD3_MEMORY_PROFILE=32m`.
- `build-ulx3s-12f-doom.sh` - Complete ULX3S 12F build. Uses a 40 MHz Hazard3 clock, defaults to the 32 MiB map, and intentionally accepts only `HAZARD3_DOOM_HDMI_RESOLUTION=320x200`.
- `build-ulx4m-ld-bitstream.sh` - ULX4M-LD 85F entry point for the shared ECP5 flow. Supports `SKIP_SYNTH=1` for routing an existing frozen JSON without invoking Make/Yosys.
- `build-ulx4m-ld-doom.sh` - Complete ULX4M-LD 85F build using the 64 MiB map at 40 MHz, including LiteDRAM inputs and the embedded resident monitor under `build/ulx4m-ld/`. The default route settings come from `build-ecp5-bitstream-common.sh`.
- `build-ulx5m-gs-bitstream.sh` - ULX5M-GS GateMate A1 phase-1 bitstream build using `nextpnr-himbaechel`, Router2, and `gmpack`.
- `build-ulx5m-gs-doom.sh` - Complete ULX5M-GS phase-1 build using the 32 MiB SDRAM map at 25 MHz.
- `build-xpack.cmd` - Native Windows monitor build using the repository xPack RISC-V GCC installation. Supports `build`, `clean`, and `rebuild` plus memory-profile and clock arguments, and refuses to build if `src/generated/version.h` is stale relative to the root `VERSION` file.
- `make-boot-hex.py` - Converts the monitor binary into the hexadecimal initialization format consumed by FPGA boot memory.

### ULX3S 85F system-clock experiments

The 50 MHz seed-11 baseline on November 12, 2026 reached only 30.37 MHz
with unregistered cache-hit responses. Its critical path ran from the SDRAM
cache tag RAM through cache/CPU control to the APB bridge. The existing 12F
registered-read-hit option is now selectable on the 85F. The default remains
unregistered at 25 MHz and becomes registered at 40/50 MHz. This is an
**experimental RTL change**, not a certified 50 MHz timing fix. The toggle
introduces an extra cycle for cache-hit responses. The 85F wrappers, routed
sweeps and placement sweeps keep separate netlist stamps and output directories
for registered/unregistered builds. Do not reuse an old netlist across modes.


The follow-up 50 MHz registered-hit seed-11 route reached 35.74 MHz with
`HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1`. Its new limiting path ended at
an on-chip SRAM EBR write-enable pin, with 5.81 ns logic plus 22.17 ns
routing. The SRAM adapter already supports a no-write-buffer mode. Set
`HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=0` to test that existing option.
It may shorten this critical path, but also adds a wait state on some
write-to-read sequences; full functional and timing qualification is required.
The default remains 1 for all clock profiles. Bitstream builds and both
sweep types stamp this parameter and reject/rebuild mismatched netlists.

The older `synth/build-ulx3s-doom.sh` entry point also accepts this clock
selection, but use the canonical full board wrapper below for experimental
clock builds and verified monitor preload generation.


The ULX3S 85F is an LFE5U-85F-6BG381C (`--85k --speed 6`), regardless of
clock selection. The default 25 MHz system clock uses the oscillator; 40/50 MHz
use the existing 25-to-40/25-to-50 PLLs. All 85F profiles retain independent
25 MHz pixel and 125 MHz TMDS clocks for 640x480 HDMI. The 12F remains at 40
MHz and is not affected.

For a fresh 50 MHz build (timing failures cause a nonzero exit):

```bash
HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50 NEXTPNR_SEED=11 \
    ./scripts/build-ulx3s-85f-doom.sh
```

The local sweep now rebuilds the 85F resident monitor preload automatically
when its clock stamp differs from the selected 25/40/50 MHz system clock. It
uses `scripts/build.sh` with the 64 MiB memory map and regenerates
`hazard3-boot-monitor.hex`; it does not run the Doom image build or the complete
FPGA bitstream build. You no longer need a full build just to change the clock
for a seed sweep. A full build is still needed to produce final deployable
firmware, FPGA, and Doom outputs together.

Set `SWEEP_AUTO_BUILD_MONITOR=0` to require a previously prepared, clock-matched
monitor. `SWEEP_SKIP_SYNTH=1` always refuses mismatched monitor stamps and
synthesized-netlist configurations; it never rebuilds either of them. The
shared `build/fpga_ulx3s_85f.json` is also regenerated whenever the selected
clock or cache/SRAM profile changes, so sweep profiles remain distinct from
reused frozen netlists. For example:

```bash
ECP5_PNR_DEVICE=LFE5U-85F-6 \
HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 \
HAZARD3_ULX3S_85F_REGISTERED_READ_HITS=0 \
HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1 \
HAZARD3_ULX3S_85F_SRAM_DUAL_PORT_RW=0 \
HAZARD3_ULX3S_85F_CACHE_TAG_PIPELINE=0 \
HAZARD3_ULX3S_85F_TAG_RAM_MODE=0 \
HAZARD3_ULX3S_85F_CACHE_ADDR_PIPELINE=0 \
    ./scripts/sweep-ecp5.sh ulx3s-85f 11
```

Try a small 50 MHz sweep, optionally selecting the registered-hit cache mode:

```bash
HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50 SWEEP_JOBS=4 \
    ./scripts/sweep-ulx3s-85f.sh 1-32
```

For an already-synthesized netlist, add `SWEEP_SKIP_SYNTH=1`. This mode rejects
clock/video profile mismatches rather than silently routing the wrong netlist.
Sweep outputs go to separate `build/ulx3s-seed-sweep-50mhz-vga640-standard*/`
directories. Timing status checks the actual 50 MHz system PLL and the separate
25/125 MHz video clocks, not `--freq` alone. Neither a historical pass under
`--um5g-85k` nor a pass at the 25 MHz clock certifies the correct speed-grade-6
50 MHz configuration. Do not load an experimental failing bitstream into flash.
After a timing-passing seed is found, rerun the complete 50 MHz build with
`NEXTPNR_SEED` set to that seed to produce a matched monitor, bitstream, and
Doom image. The default 25 MHz build remains unchanged in its invocation.

The normal build writes canonical outputs in `build/`; back up any existing
qualified bitstream before building an experimental clock profile.

### ULX3S 12F compact target

The 12F and 85F use the same ULX3S board wiring, pin constraints, CPU ISA, SD
interface, and SAO/ESP32 peripherals. The 12F profile changes the EBR-heavy
storage architecture: the monitor executes from external SDRAM and HDMI uses a
compact line-buffered scanout path.

The normal 12F build defaults to the 32 MiB profile:

```bash
./scripts/build-ulx3s-12f-doom.sh
```

Use a 64 MiB SDRAM map only when the hardware and all software images are
intended to use that map:

```bash
HAZARD3_MEMORY_PROFILE=64m ./scripts/build-ulx3s-12f-doom.sh
```

The 12F bitstream contains a small resident EBR bootstrap rather than the full
monitor. At cold boot it initializes the 115200-baud UART and prints instructions
for loading the SDRAM-resident monitor. After programming the FPGA, run:

```bash
./scripts/load-firmware-12f.sh
```

The helper reuses OpenOCD when port 3333 is already listening; otherwise it
starts the project OpenOCD launcher, waits for the GDB server, loads and verifies
the board-specific monitor, and stops only the OpenOCD instance it started.
The 12F build intentionally supports the standard 320x200 Doom/video path only.

### HDMI output resolution during seed sweeps

The physical HDMI raster is fixed by each board's current RTL and PLL:
ULX3S 85F uses `640x480`; ULX3S 12F and ULX4M-LD use `1024x600`.
ULX5M-GS is headless. GitHub Actions offers `board-default`, `640x480`, and
`1024x600` as its HDMI output resolution choices. The scripts reject a
resolution not implemented by the selected target instead of reporting a
misleading value. For local ECP5 sweeps, the optional
`SWEEP_HDMI_OUTPUT_RESOLUTION` variable accepts only the existing mode for
that board. This setting does not reconfigure the pixel/TMDS clocks or RTL.

This is separate from the internal Doom framebuffer resolution. The 85F
`HAZARD3_HDMI_EXTENDED_MODES` flag enables additional framebuffer modes,
not a different physical HDMI output raster.

### ULX3S 85F HDMI framebuffer profiles

The ULX3S 85F build supports a lean standard framebuffer and an extended profile.
The complete 85F wrapper defaults to extended modes enabled.

```bash
HAZARD3_HDMI_EXTENDED_MODES=0 ./scripts/build-ulx3s-85f-doom.sh
HAZARD3_HDMI_EXTENDED_MODES=1 ./scripts/build-ulx3s-85f-doom.sh
```

Use the standard profile for unrelated FPGA development or when only 320x200 is
needed. Use the extended profile when testing the optional larger video modes.
Changing the requested profile invalidates incompatible synthesized output.

## Seed Sweep and Timing Scripts

Placement-only sweeps are ranking aids. Routed sweeps are authoritative for
final timing. The common routed-sweep entry point is `sweep-ecp5.sh`; it
dispatches to the board-specific implementation so local runs and GitHub
Actions use the same routing code.

Supported routed targets:

```text
ulx3s-12f
ulx3s-45f
ulx3s-85f
ulx4m-ld-85f
ulx5m-gs
```

Examples:

```bash
./scripts/sweep-ecp5.sh ulx3s-85f 178
SWEEP_JOBS=8 ./scripts/sweep-ecp5.sh ulx3s-85f --all

HAZARD3_MEMORY_PROFILE=32m \
SWEEP_JOBS=8 \
    ./scripts/sweep-ecp5.sh ulx3s-12f 1-64

HAZARD3_ULX4M_SYS_CLK_MHZ=40 \
ULX4M_LITEDRAM_CPU=serv \
SWEEP_JOBS=8 \
    ./scripts/sweep-ecp5.sh ulx4m-ld-85f 48,130,176,223

SWEEP_ULX5M_HEAP_BETA=0.6 \
SWEEP_JOBS=8 \
    ./scripts/sweep-ecp5.sh ulx5m-gs 1-20
```

The target-specific scripts remain directly usable:

- `sweep-ulx3s-85f.sh` - ULX3S 85F sweep wrapper (selects 85F defaults).
- `sweep-ulx3s-12f.sh` - ULX3S 12F sweep wrapper (selects 12F defaults).
- `sweep-ulx3s-45f.sh` - dedicated compact ULX3S 45F sweep wrapper.
- `sweep-ulx3s-common.sh` - shared ULX3S synthesis, routing, and reporting driver.
- `sweep.sh` - backward-compatible alias for `sweep-ulx3s-85f.sh`.
- `sweep-ulx4m-ld.sh` - ULX4M-LD 85F full routed sweep.
- `sweep-ulx5m-gs.sh` - ULX5M-GS GateMate A1 full routed sweep.
- `sweep-peek.sh` - ULX3S 85F placement-only prescreen; uses the same 25/40/50 MHz and video profile selections and preserves separate result directories.
- `sweep-peek-ulx3s-12f.sh` - ULX3S 12F placement-only prescreen.
- `sweep-peek-ulx3s-12f-best-peek.sh` - routes selected strong 12F placement candidates.

All routed targets accept explicit seeds, comma-separated seeds, ranges such as
`1-32` or `750-1300`, or `--all`. There is no 512-seed limit on local ranges.
`--all` selects 1-512 by default; set `SWEEP_ALL_SEED_LAST=1024` to run
1-1024 instead. The seed values themselves must fit the positive signed
32-bit range (1-2147483647). Large sweeps consume substantial time and disk
space. `SWEEP_JOBS` controls local concurrency. Each target writes
`metadata.txt`, per-seed result CSV files, and an aggregate results CSV. A
sweep with zero timing-passing seeds exits nonzero, but retains all results.
All ECP5 targets pack timing-passing routes locally by default;
`SWEEP_PACK_BITSTREAMS=0` disables packing. ULX5M-GS retains its existing
packing behavior. ULX4M-LD
results are under `build/ulx4m-ld-seed-sweep/<clock>-<cpu><tuning>/`; ULX5M-GS
results are under `build/ulx5m-gs-seed-sweep-beta<value>/`.

Each nextpnr route is limited by `SWEEP_ROUTE_TIMEOUT_SECONDS`, which defaults
to 7200 seconds. `SWEEP_ROUTE_KILL_AFTER_SECONDS` defaults to 30 seconds and
allows a route that ignores `SIGTERM` to be killed. A timed-out route is
recorded with `timing_status=TIMEOUT` and the sweep continues with the remaining
seeds; it is not treated as a tool failure. For example:

```bash
SWEEP_ROUTE_TIMEOUT_SECONDS=900 \
    ./scripts/sweep-ecp5.sh ulx3s-85f 1-32
```

The GitHub seed-sweep workflow also applies a 7600-second whole-seed watchdog
for ECP5 and a 600-second watchdog for GateMate (540-second route timeout)
around each `sweep-ecp5.sh` invocation. This is a second safety net for hangs
outside nextpnr itself; the normal nextpnr timeout should fire first.

The ECP5 routed targets accept the common nextpnr tuning controls below:

```bash
SWEEP_NEXTPNR_PLACER=heap
SWEEP_NEXTPNR_ROUTER=router2
SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30
SWEEP_NEXTPNR_HEAP_CRITEXP=3
SWEEP_NEXTPNR_TMG_RIPUP=1
SWEEP_NEXTPNR_ROUTER2_ALT_WEIGHTS=1
SWEEP_NEXTPNR_EXTRA_ARGS='...'
```

ULX5M-GS uses GateMate Router2 with the HeAP placer. Its primary placement knob is
`SWEEP_ULX5M_HEAP_BETA`, which defaults to `0.6`; `SWEEP_NEXTPNR_EXTRA_ARGS` is
also passed through to `nextpnr-himbaechel`.

The GitHub workflow `.github/workflows/ulx4m-ld-seed-sweep.yml` is now a
parameterized FPGA seed-sweep workflow despite the retained historical filename.
Select the target and seed range with `workflow_dispatch`. GitHub Actions
limits each matrix to 256 jobs. ECP5 routes the first seed separately, then
allows up to 256 remaining route jobs; ULX5M uses a single 256-job matrix.
Increasing `seeds_per_job` permits larger ranges, subject to the job timeout. Individual timing
failures are recorded, while groups with no passing seeds fail CI. The prepare job
synthesizes one frozen netlist; route jobs use `SWEEP_SKIP_SYNTH=1` against that
exact netlist, and the final summary is generated by
`summarize-ecp5-sweep.py`. The workflow uses the same selected OSS CAD Suite
snapshot for synthesis and routing. For ULX5M-GS the route jobs
use `nextpnr-himbaechel` plus `gmpack` and freeze both the CCF and SDC inputs.

`SWEEP_PREPARE_ONLY=1` and `SWEEP_SKIP_SYNTH=1` are primarily CI plumbing, but
they are also useful for controlled local experiments where multiple routes
must use exactly the same synthesized JSON.

Run a new routed sweep whenever the FPGA netlist changes materially. A seed that
was optimal for an earlier design is not expected to remain optimal after EBR,
clock, cache, framebuffer, or other placement-sensitive changes.

For the complete workflow input reference, see [ECP5 experimental sweep options](#ecp5-experimental-sweep-options) below and the [timing sweep documentation](../docs/reference/timing-sweeps.rst).
The separate ULX5M-GS SERV bootloader workflow and its nine inputs are documented
in [Bootloader timing sweep](../docs/bootloader-sweep.md).

## Submodule, Fork, and Source Status

These scripts have different purposes and should not be treated as substitutes
for one another.

- `setup-submodules.sh` - Initializes the submodules needed for normal builds: top-level DoomGeneric and Hazard3 plus Hazard3's nested `scripts` and `example_soc/libfpga`. Set `HAZARD3_INIT_ALL_SUBMODULES=1` to initialize the entire recursive tree.
- `doomgeneric-version.sh` - Defines the pinned DoomGeneric repository and commit used by the build helpers.
- `setup-doomgeneric.sh` - Validates the pinned DoomGeneric checkout and required source files; intentional dirty development trees require `HAZARD3_DOOM_ALLOW_DIRTY_DOOMGENERIC=1`.
- `hazard3-submodule.sh` - Bash inspection/restoration helper. `status` reports Hazard3 and DoomGeneric; `diff` and `restore` operate on Hazard3 and its pinned nested tree.
- `update-hazard3-submodule.sh` - Explicitly advances, reports, or restores the Hazard3 gitlink. It does not modify `.gitmodules`; use `update`, `status`, or `restore`.
- `check_submodules.bat` - Windows local-state safety check. It compares each checkout with the parent HEAD/index and with the configured branch from the matching `.gitmodules` URL. It checks top-level submodules and the nested `third_party/Hazard3/example_soc/libfpga` gitlink.
- `hazard3-doom-source-status.sh` - Network-wide fork/branch audit. It fetches every branch into temporary bare repositories, discovers actual default branches, compares branch tips within and across forks, and writes the report to both the terminal and `build/source_status.log`. Current families are Hazard3-Doom, DoomGeneric, Hazard3, and Hazard3-libfpga/libfpga.

The local checker answers "is this working tree and recorded gitlink safe and
current for its configured branch?" The source-status report answers "what
branches exist across the related forks and how do their histories compare?"

Typical use:

```bash
./scripts/hazard3-doom-source-status.sh
./scripts/hazard3-submodule.sh status
./scripts/update-hazard3-submodule.sh status
```

From Windows Command Prompt:

```bat
scripts\check_submodules.bat
```

## Programming and Debugging

- `start-openocd.sh` - Starts OpenOCD on Linux/WSL using the repository ULX3S configuration; converts paths when a Windows `.exe` is used from WSL.
- `start-openocd.bat` - Starts the Windows OpenOCD server using the repository configuration.
- `load-firmware.sh` - Loads, verifies, starts, and disconnects a monitor ELF through a running GDB/OpenOCD server. With no argument it uses the standalone `build/hazard3-boot-monitor.elf`; complete board builds should pass the board-specific `build/<board>/monitor/hazard3-boot-monitor.elf` explicitly or use the matching `gdb/load-*-monitor.gdb` helper.
- `load-firmware-12f.sh` - Loads the ULX3S 12F SDRAM-resident monitor after FPGA configuration.
- `load-firmware.bat` - Windows monitor loader through GDB/OpenOCD.
- `load-fpga-bitstream.bat` - Windows FPGA bitstream loader.
- `flash-ulx3s-persistent.sh` - Programs the built ULX3S 85F bitstream into persistent SPI flash for cold boot; requires `build/fpga_ulx3s_85f.bit`.
- `hazard3-debug.gdb` - GDB command definitions used for source-level Hazard3 debugging through OpenOCD.
- `return-to-monitor.py` - Sends Ctrl-X over UART to stop a running Doom instance and return to the resident monitor; defaults to `/dev/ttyS7` at 115200 baud.
- `restart-from-monitor.py` - Sends monitor command `j` over UART to start the already loaded Doom image; defaults to `/dev/ttyS7` at 115200 baud.
- `factory-install-ulx5m-bootloader.py` - Canonical guided ULX5M-GS bootloader and runtime installation. Uses pinned packaged images by default or locally qualified images with `--from-build`; default preflight is offline.
- `install-ulx5m-runtime.py` - Compatibility entry point retaining the local-build default for existing image commands.

The packaged seed-160 images are `bin/fpga_ulx5m_gs_bootloader.bit`
(FWTF-RUNTIME primary, USB revision `0002`, flash start `0x000000`) and
`bin/fpga_ulx5m_gs_runtime.bit` (runtime secondary, USB revision `0100`,
flash start `0x201000`). See [bin/README.md](../bin/README.md#ulx5m-gs-bootloader-and-runtime-images)
for their build-output names and SHA-256 hashes. `bin/fpga_ulx5m_gs_blinky.bit`
is the separate minimal secondary diagnostic, without USB-only return.
The separate `bin/fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit` is a volatile
maintenance writer. Never install it in flash. See the
[qualified V005 release](../bootloader-serv/ulx5m-gs-dfu-runtime.md#qualified-v005-release).

For an existing USB-readable primary and runtime, the separate
[guarded native USB primary procedure](#guarded-native-usb-primary-installation)
uses source-qualified images and preserves the existing secondary.

The factory installer validates both packaged image identities against pinned
SHA-256 values and their inventory entries. No FPGA toolchain is required
for packaged installation. Use `--from-build` to select both local build
outputs and verify their receipts and source fingerprints instead. New or
erased ULX5M-GS boards and boards with an existing GateMate primary are
intended targets, including an absent secondary. End-to-end hardware
qualification of this guided installation path remains pending. Unrecognized nonblank primary
contents require separate recovery analysis. No preliminary bootloader or
blinky installation is required.

For ULX5M runtime installation, run from the repository root in WSL:

```bash
python3 scripts/factory-install-ulx5m-bootloader.py preflight
# Read-only factory hardware inspection (SRAM load and flash reads):
python3 scripts/factory-install-ulx5m-bootloader.py test-factory-flash
# Pending hardware qualification; only with explicit write authorization:
python3 scripts/factory-install-ulx5m-bootloader.py install
```

The installer checks the selected images offline, tests the primary in SRAM,
and requests separate authorization for each flash write. While the SRAM
primary is claimed in DFU, it reads the entire 4 MiB through native USB SPI.
Then power off both boards, confirm SW1 ON/ON without reseating it, and
power ULX5M before Tigard with no BTN2 press. User LEDs may remain dark
in this JTAG flash-read stage. Six matching 4 KiB JTAG reads with the
correct JEDEC ID must agree with the native SPI sample. Each 128 KiB
backup chunk must match the independent native SPI read immediately;
any mismatch stops the operation. Two complete JTAG backups must match
before programming; all-FF flash is accepted only after this cross-check. Follow the physical
SW1, BTN2 and power prompts. Before the SRAM load, no matching ULX5M USB
device may be present. Confirm `PRIMARY-RUNNING` only when D4 lights and
D7 blinks after loading SRAM; otherwise press Enter to cancel. Hardware
configuration LEDs and programmer completion alone do not prove execution.
Initial JTAG detection runs before the BTN2
prompt and retries up to three times per attempt group; after three failures,
check the hardware and explicitly retry or cancel. READY prompts are
case-insensitive; flash write authorization tokens are case-sensitive.
All other failures stop the workflow, without automatically retrying writes
or rolling back. Routine flash-read output is summarized; the complete
SRAM and flash programmer output and exit codes are retained in `jtag.log`
files, including errors reported with exit code zero. Retain the guarded
installer recovery and diagnostic sessions (`flash-install-*`,
`factory-native-*`, `factory-secondary-*`, `factory-sram-*`,
`factory-jtag-probe-*`) and copy them outside the build
tree before cleaning. Do not blindly repeat `install` after a
flash write; use the appropriate separate stage after checking the failure.
Use `build --seed 160` to build both images offline and `install --from-build`
to install those qualified outputs. Use `test-primary` for a
non-persistent JTAG/USB test, or `claim` to test an already loaded primary.
Use `test-jtag-flash` for the read-only cold JTAG/SPI test of an existing
GateMate primary, or `test-factory-flash` to inspect a new or existing board
with independent native SPI and JTAG backups without writing flash.
`resume-primary --tested-primary-sha256 <digest>` repeats the SRAM test
and cross-checks before requesting authorization. Use `install-secondary`
only with the opt-in primary installed. It compares full-chip native SPI
reads before and after the update, including the erased final sector padding
and all untouched sectors. Use `test-return` to verify USB-only return
after a normal power cycle.
WSL invokes native Windows Python (`py.exe -3`, PyUSB and the repository
libusb DLL); Linux USB passthrough is not required. On native Windows,
`py -3 scripts/factory-install-ulx5m-bootloader.py preflight` checks the
package without WSL. The Windows `install` command uses native Python and
the bundled JTAG tool; physical qualification is separate. Source-build
commands require WSL or native Linux. `--help` lists all stages. Run the offline orchestration tests with
`python3 scripts/test-install-ulx5m-runtime.py`.

For a **designated blank board only**, the experimental `bootstrap-blank`
stage bypasses the intermittent SRAM startup path. It requires two complete
matching all-FF JTAG backups, the exact packaged primary, the pinned
programmer identity, and separate primary-write authorization. It does not
bulk erase a provisioned board. Use
`finish-bootstrap --bootstrap-session <session> --verify-only` to validate
the flash-booted primary over native USB against the entire expected flash
before authorizing any secondary write. The same command without
`--verify-only` repeats that check and requests separate runtime-write
authorization. This alternative installation path is not yet physically
qualified; retain all evidence and stop on any discrepancy. See the
[ULX5M bootloader guide](../docs/hardware/ulx5m/serv-bootloader.rst).

For USB-only return, use `python3 scripts/factory-install-ulx5m-bootloader.py enter-dfu --verbose`
from WSL or `py -3 scripts/factory-install-ulx5m-bootloader.py enter-dfu --verbose` from Windows.
Windows uses a fresh native Python/libusb process for each rediscovery attempt
because an existing process can retain the runtime descriptor after FPGA
reconfiguration. Linux retains in-process polling. The helper checks the same
physical USB port, rejects multiple devices and verifies the primary revision,
DFU interface and dfuIDLE before reporting success. DETACH is sent once;
rediscovery does not write flash or require BTN2. After normal boot, repeat
USB-only return and verify `claim` after 20 seconds to check DFU retention.
The offline USB handoff tests are in `bootloader-serv/tests/test_ulx5m_runtime.py`.

### ULX5M native USB maintenance (read only)

Use the existing primary's native SPI controller to diagnose flash reads
without the JTAG-to-SPI bypass. From WSL, `sram-probe` runs the existing
volatile primary test, then verifies three matching 4 KiB native USB reads
against an independent SHA-256 supplied with `--expected-sha256`.

```bash
python3 scripts/ulx5m-usb-maintenance.py sram-probe --expected-sha256 <digest>
```

The digest must come from a known-good read of this same board's current
flash. With an already running DFU primary, `probe` checks the JEDEC ID,
GateMate sync and repeated reads; `backup` additionally saves two matching
4 MiB dumps and a checksum manifest under `bootloader-serv/build-ulx5m-gs/`.
The full backup uses 32-byte control reads and can be slow. From Windows,
use `py -3 scripts/ulx5m-usb-maintenance.py probe` or `backup`; WSL delegates
USB to native Windows Python. Neither mode writes flash. Do not use these
backups with the JTAG installer as a substitute for its preflight checks.
Run `python3 scripts/test-ulx5m-usb-maintenance.py` for offline tests.

For the dedicated SRAM primary writer, first complete the full-chip backup and
build `maintenance-build` in `bootloader-serv`. Run `sram-writer-probe` with
`--backup-session` and `--expected-sha256` to qualify the read-only access path.
The helper refuses incomplete backups, unexpected firmware identities and
incorrect protected ranges. It never arms the writer or programs flash.
See [SRAM-only primary maintenance](../bootloader-serv/ulx5m-gs-dfu-runtime.md#sram-only-primary-maintenance).

### Guarded native USB primary installation

`ulx5m-usb-primary-install.py` separates offline planning from physical
programming. Before planning, qualify the maintenance image with
`sram-writer-probe` and physically test the exact normal runtime primary
with `factory-install-ulx5m-bootloader.py test-primary --from-build`. Rebuild the normal primary
if its source receipt is stale. The FWPM SRAM image must never be installed
in flash. The following command is offline and creates a new plan directory:

```bash
python3 scripts/ulx5m-usb-primary-install.py plan \
    --backup-session <verified-backup-directory> \
    --expected-sha256 <first-4-KiB-SHA256> \
    --tested-primary-sha256 <physically-tested-normal-primary-SHA256> \
    --tested-maintenance-sha256 <physically-probed-FWPM-SHA256>
```

The plan records the padded 512 KiB payload and the expected whole-chip
checksum. `install --plan-session <plan-directory>` requalifies the
images, loads only FWPM into SRAM, compares the live 4 MiB flash against
the verified backup, and asks for an exact interactive authorization.
No automatic reconfiguration or retry follows a write. A complete
independent flash read verifies the primary and all protected bytes.

If a write is interrupted, retain both recovery directories and inspect
the attempt marker before any power cycle. `restore --plan-session
<plan-directory>` is a separate, explicitly authorized operation: it
loads FWPM into SRAM again and checks the protected tail against the
backup before restoring the original 512 KiB. It refuses a changed
protected tail or a repeated attempt. Never use restore blindly.
Both physical modes remain subject to board qualification.

Run `python3 scripts/test-ulx5m-usb-primary-install.py` for offline
protocol, full-chip comparison, and recovery tests.

### GDB command files

The `gdb/` directory contains focused command scripts for monitor and SAO tests.
Use the board-specific monitor helper that matches the complete board build; do
not substitute a generic or stale monitor ELF because the system clock, memory
map, linker placement, and loader protocol must match the FPGA configuration.

- `gdb/load-ulx3s-85f-monitor.gdb` - Load and verify `build/ulx3s-85f/monitor/hazard3-boot-monitor.elf`.
- `gdb/load-ulx3s-12f-monitor.gdb` - Load and verify the SDRAM-resident `build/ulx3s-12f/monitor/hazard3-boot-monitor.elf`.
- `gdb/load-ulx4m-ld-85f-monitor.gdb` - Load and verify `build/ulx4m-ld/monitor/hazard3-boot-monitor.elf`.
- `gdb/sao-probe.gdb` - Probe SAO bridge state from GDB.
- `gdb/sao-scan.gdb` - Exercise the SAO I2C scan path from GDB.
- `gdb/sao-touchwheel-test.gdb` - Interactive/debug test sequence for the SAO touchwheel.
- `gdb/sao-touchwheel-led-off.gdb` - Turns off the touchwheel LED from GDB.

## CoreMark and ELF Inspection

- `build-coremark.sh` - Builds the Hazard3 CoreMark port. Supports `baseline` and `tuned` build profiles, configurable iteration count, and supported 25/50 MHz timing profiles.
- `run-coremark.sh` - Runs or qualifies CoreMark images over the target UART. Supports `performance`, `validation`, and `qualify` modes and stores run logs/results under the CoreMark build directory.
- `peek-elf.sh` - Inspects a linked RISC-V ELF/map, selected multilib, ISA attributes, and libgcc/archive selection. With no arguments it examines the baseline CoreMark output.

## Validation, Repository Hygiene, and VisualGDB

- `refresh-version.sh` - Reads the repository-root `VERSION` file and regenerates the C and web version files. Use `--check` to verify that generated version files are current without changing them. Firmware builds refresh them automatically, and publish checks require them to match `VERSION`.
- `check-executable.sh` - Checks recently changed tracked shell scripts for the Git executable bit; defaults to the most recent five commits.
- `git-exe.sh` - Sets the Git executable bit for one tracked file and prints the resulting index entry.
- `check-nettype.sh` - Checks Git-tracked project RTL in `src/` and `tests/` for consistent `default_nettype` handling; vendored bootloader and submodule sources are excluded.
- `generate-ecp5-seed-matrix.py` - Generates grouped seed jobs for the ECP5 sweep workflow without embedding Python in workflow YAML.
- `test-fpga-regression.sh` - Unified FPGA regression entry point. Reuses the existing script tests, records Git revisions and toolchain versions in `build-environment.log`, optionally prepares actual netlists and routes representative seeds, and builds documentation on request. The runner's own mock-based tests are in `test-fpga-regression.py`; simulated commands live in `test-fixtures/fpga-regression/` as standalone test fixtures. These fixtures are not production build scripts. Their Bash syntax is checked by the runner self-tests, and ShellCheck findings are advisory (`fixture-shellcheck.log`).

From the repository root in Ubuntu/WSL Bash:

```bash
./scripts/test-fpga-regression.sh
./scripts/test-fpga-regression.sh --synthesis
./scripts/test-fpga-regression.sh --route
./scripts/test-fpga-regression.sh --full
./scripts/test-fpga-regression.sh --docs
./scripts/test-fpga-regression.sh --route --require-timing-pass
```

The default mode includes the existing `test-scripts.sh` checks, runner self-tests, Git whitespace checks, and `actionlint` when installed (otherwise a warning). Workflow structure is checked with `actionlint -shellcheck=` as a required check; a second pass with `actionlint -shellcheck=shellcheck` checks embedded shell code and reports nonzero results as warnings only. If ShellCheck is unavailable, the embedded shell check is skipped. The two logs are `actionlint.log` and `actionlint-shellcheck.log`. `--synthesis` prepares the five board targets using the canonical sweep dispatcher, including ECP5 clock discovery. `--route` adds one representative seed per target; `--full` adds alternate ECP5 parts, physical clock profiles, VexRiscv LiteDRAM, and all three documentation languages. A valid timing FAIL is a warning unless `--require-timing-pass` is specified; missing clocks, malformed results, timeouts, packing errors, and other failed required checks are failures. The ECP5 routing mode packs even timing-failing routes for diagnostic purposes; these images are not qualified for programming. GateMate retains its existing PASS-only packing behavior. No hardware is programmed.

The manual GitHub Actions workflow **FPGA regression checks** (`.github/workflows/fpga-regression.yml`) calls the same runner. Select `fast`, `synthesis`, `route`, or `full`, the OSS CAD Suite release (default `2026-12-05`), optional documentation, and optional strict timing (`route`/`full` only). Fast mode does not install FPGA tools. Extended modes use one OSS CAD Suite release and the pinned xPack RISC-V GCC. ULX4M and ULX5M monitor preloads are rebuilt to match each tested clock and memory profile before synthesis. The workflow publishes the summary and retains logs for 14 days, including on ordinary failures. The 300-minute regression watchdog bounds serial runs; a timeout is a failure and partial results may be available. A new manual workflow must exist on the repository's default branch to be dispatchable.

Each execution retains individual logs, copied route CSVs and available metadata, and a `summary.tsv` in `build/fpga-regression/run.*`. A required failure returns exit code 1; invalid options return 2. Normal sweep artifacts are reused or overwritten in the existing build directories, so do not run other builds concurrently. Prepare honors normal Makefile dependency tracking and may reuse existing netlists. For toolchain comparisons, select one OSS CAD Suite on PATH and use separate clean checkouts/build directories for each version. The runner does not change Git staging, install toolchains, or dispatch GitHub Actions. Documentation builds may create or update the existing local Sphinx environment.

- `test-scripts.sh` - Runs syntax, lint, and safe smoke checks across the top-level Bash, Python, PowerShell, Windows command, and GDB script files. Add `--integration` to execute complete board builds and routed two-seed samples for every ECP5 target. Integration logs and isolated software products are written below `build/script-tests/`; normal FPGA and sweep products remain below `build/`. Hardware programming, UART/GDB sessions, intentionally mutating checkout operations, and destructive cleanup are excluded. The runner verifies that tracked repository and submodule state is unchanged.

Fast validation and the longer integration sample are separate:

```bash
./scripts/test-scripts.sh
./scripts/test-scripts.sh --integration
./scripts/test-scripts.sh --integration --dry-run
```

The integration sample has its own two-seed timing-passing lists, defined in
`test-scripts.sh`: `11` and `178` for ULX3S 85F, `82` and `37` for ULX3S 12F,
and `83` and `45` for ULX4M-LD. These are integration-test inputs, not a second
definition of the board build defaults. Override
one list with `SCRIPT_TEST_ULX3S_85F_SEEDS`,
`SCRIPT_TEST_ULX3S_12F_SEEDS`, or `SCRIPT_TEST_ULX4M_LD_SEEDS`.
`SCRIPT_TEST_SWEEP_SEEDS` overrides all three lists, and
`SCRIPT_TEST_SWEEP_JOBS` sets route concurrency. For example:

```bash
SCRIPT_TEST_SWEEP_SEEDS="11 178" \
SCRIPT_TEST_SWEEP_JOBS=2 \
    ./scripts/test-scripts.sh --integration
```

Routed sweep commands now exit nonzero when none of their seeds meet timing,
so the integration test reports a failed routed-sweep command in that case.
`SCRIPT_TEST_REQUIRE_TIMING_PASS=1` also makes the integration CSV timing
check fail when no passing seed is found; it cannot override the routed
sweep's own exit status.
- `check-windows-visualgdb.ps1` - Validates the native-Windows VisualGDB/NMake configuration and expected xPack monitor build commands.
- `check-wsl-visualgdb.ps1` - Validates the WSL VisualGDB bridge, expected build/debug paths, and LF-only tracked shell scripts.
- `inventory.sh` - Inventories Git-tracked files in the selected path and writes deterministic Markdown, TSV, and SHA-256 reports. It intentionally uses Git's index instead of walking ignored/untracked toolchains. The human-readable inventory records the project release from the root `VERSION` file.
- `INVENTORY.md` - Human-readable generated inventory for the scripts directory.
- `INVENTORY.tsv` - Machine-readable generated inventory.
- `INVENTORY.sha256` - SHA-256 list for the generated inventory set.
- `full-clean.sh` - Cleans supported FPGA synthesis targets and removes the repository `build/` tree. Use `--dry-run` to preview; submodules, WADs, and checked-in LiteDRAM sources are preserved.

## Setup and Toolchain Helpers

- `full-install.sh` - Ensures the development environment is usable without replacing compatible tools unnecessarily. It reuses a supported RISC-V toolchain, CMake 3.28 or newer, qualified Yosys/nextpnr/Project Trellis tools, and an available OpenOCD installation. OSS CAD Suite is installed only when qualified FPGA tools are missing or incompatible. Use `--install-oss-cad-suite` to force the managed OSS CAD Suite release, or `--fpga-tools-from-source` to force the pinned source builds.
- `install-optional-tools.sh` - Install missing optional development, simulation, hardware and documentation tools on Ubuntu/WSL. Run `./scripts/install-optional-tools.sh --all --dry-run` to inspect the plan, or `./scripts/full-install.sh --with-optional` for required and optional tools together. Existing tools on PATH are reused. Hardware permissions and Renode/Ghidra remain separate setup procedures.
- `install-riscv-toolchain.sh` - Reuses a compatible RISC-V bare-metal toolchain when one is already available and otherwise installs xPack `riscv-none-elf-gcc` under `~/.local/xPacks`. Build scripts prefer supported prefixes on `PATH`, retain the historical `/opt/riscv/bin/riscv32-unknown-elf-*` location as a compatibility fallback, and let an explicit `TOOLCHAIN_PREFIX` take precedence. Ubuntu/Debian `riscv64-unknown-elf-*` toolchains use Picolibc when the matching package/specs are installed.
- `setup-xpack-riscv-gcc.cmd` - Installs/configures the xPack GNU RISC-V Embedded GCC toolchain under `bin/riscv-gcc` for native Windows builds.

### Safe validation after toolchain changes

Do not use `full-install.sh` as the first regression test on an established machine. Start with the non-mutating requirements check and the real Doom build.

For native Ubuntu/Debian Linux using the distro RISC-V toolchain:

```bash
command -v riscv64-unknown-elf-gcc
dpkg -s picolibc-riscv64-unknown-elf | grep '^Status:'
./scripts/requirements-check.sh
./scripts/install-riscv-toolchain.sh
./scripts/build-doom-noncombat.sh
./scripts/test-scripts.sh
```

The installer check should report that the existing `riscv64-unknown-elf-` toolchain is reused and xPack is skipped. The Doom build should report `Target C runtime: picolibc` and produce `build/doom-image-noncombat/hazard3-doom.h3img`.

For WSL systems that already use the historical `/opt/riscv` Newlib toolchain, test the toolchain actually present instead of assuming a distro prefix:

```bash
command -v /opt/riscv/bin/riscv32-unknown-elf-gcc
/opt/riscv/bin/riscv32-unknown-elf-gcc --version
./scripts/requirements-check.sh
./scripts/install-riscv-toolchain.sh
./scripts/build-doom-noncombat.sh
./scripts/test-scripts.sh
```

Run `./scripts/full-install.sh` afterward only when testing installer idempotence or setting up a machine. On an already-qualified environment it should report that compatible CMake, FPGA tools, OpenOCD, and the RISC-V toolchain are being reused.

## Supercon Helpers

The normal Hazard3-Doom build remains unchanged by the Supercon helper flow.
The demo uses a dedicated noncombat image and a separately generated WAD.

- `build-doom-noncombat.sh` - Builds `build/doom-image-noncombat/hazard3-doom.h3img` with the dedicated noncombat source transform and verifies marker symbols in the compiled objects.
- `apply-doom-noncombat.py` - Internal transform applied only to the prepared DoomGeneric build copy; it does not edit the submodule.
- `build-supercon10-wad.py` - Verifies the Supercon PWAD, merges it with a local `wads/DOOM1.WAD`, verifies expected banner textures, and writes `wads/SUPERCON10.WAD` by default.
- `cleanup-supercon-dev.py.bak` - Retained backup of an older development cleanup helper; it is not part of the normal supported workflow.

Example:

```bash
./scripts/build-doom-noncombat.sh
./scripts/build-supercon10-wad.py
./scripts/return-to-monitor.py --port /dev/ttyS7
./doom/upload-doom-image.py ./build/doom-image-noncombat/hazard3-doom.h3img --port /dev/ttyS7
./doom/upload-wad.py ./wads/SUPERCON10.WAD --port /dev/ttyS7 --launch
```

## Directory Inventory Summary

The directory intentionally contains several types of files:

- `*.sh` - Linux/WSL build, validation, sweep, setup, programming, and audit helpers.
- `*.bat` / `*.cmd` - Native Windows programming, build, and submodule helpers.
- `*.ps1` - VisualGDB configuration validation.
- `*.py` - Host-side transforms, UART control, packaging, and generation helpers.
- `*.gdb` and `gdb/*.gdb` - GDB command files for Hazard3 and SAO debugging.
- `INVENTORY.*` - Generated file inventory/hash reports; regenerate them with `./scripts/inventory.sh ./scripts` when tracked contents change.
- `README.md` - This directory-level reference.

The Read the Docs version of the script reference is in
`docs/reference/scripts.rst`.

### ULX3S 85F experimental dual-port EBR SRAM timing mode

The verified 50 MHz seed-11 timing experiments produced 30.37 MHz with the
original cache response, 35.74 MHz with registered cache hits and SRAM write
buffering, and 35.15 MHz with registered hits and write buffering disabled.
These are FAIL results for a 50 MHz speed-grade-6 target. Do not run a large
seed sweep before checking the critical path of a new architectural variant.

`HAZARD3_ULX3S_85F_SRAM_DUAL_PORT_RW=1` selects a new, opt-in adapter with
independent synchronous EBR read and write ports. A bypass merges bytes from
a simultaneous read of the word being written. It removes the live AHB read
address/HTRANS condition from the RAM write-enable path; the separate read
address and collision check may still be critical. This is NOT timing or
hardware qualified. Default 0 preserves the original adapter, and ULX3S 12F
and ULX4M are unchanged. The option requires `SRAM_WRITE_BUFFER=1` (the
original default), so the no-buffer experiment is kept separate.

Before an FPGA build, check functional behavior with Icarus Verilog in WSL:

```bash
cd /mnt/c/workspace/Hazard3-Doom
iverilog -g2012 -DSIM -s tb_ulx3s_sram_dualport \
  -o /tmp/tb_ulx3s_sram_dualport.vvp \
  tests/tb_ulx3s_sram_dualport.v \
  third_party/Hazard3/example_soc/libfpga/mem/ahb_sync_sram.v \
  third_party/Hazard3/example_soc/libfpga/mem/sram_sync.v
vvp /tmp/tb_ulx3s_sram_dualport.vvp
```

Expected result: `PASS: ... AHB cycles; original and dual-port SRAM match
reference`. A failing or unavailable simulation must not be treated as a pass.
The regression covers partial writes and read/write collisions but is not a
complete proof of all AHB stall/error or cold-boot cases.

After a simulation PASS, run one correct-device routed build:

```bash
HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50 \
HAZARD3_ULX3S_85F_REGISTERED_READ_HITS=1 \
HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1 \
HAZARD3_ULX3S_85F_SRAM_DUAL_PORT_RW=1 \
NEXTPNR_SEED=11 ./scripts/build-ulx3s-85f-doom.sh
```

Compare the last `clk_sys` reported in `build/fpga_ulx3s_85f.pnr.log`
against the original registered-hit 35.74 MHz result. Only if the new Fmax
approaches 50 MHz should you attempt a small, fully routed seed sweep using
exactly the same environment settings. Build and sweep scripts stamp the
experimental option and refuse to reuse a mismatched frozen netlist.
Do not program flash or treat any timing-failing bitstream as qualified.


### ULX3S 85F experimental registered SDRAM cache tag lookup (November 2026)

The November 14 seed-11 50 MHz build with registered cache hits and the
independent EBR SRAM read/write ports passed its 4010-cycle SRAM adapter
simulation and routed at 39.32 MHz, still **FAIL** against 50 MHz on the
LFE5U-85F speed grade 6. The next opt-in experiment adds a register after the
SDRAM cache's synchronous tag RAM lookup. It registers hit/miss status, dirty
status, selected way, and dirty victim address before downstream bus control.
The writeback cache's original behaviour is retained when the parameter is 0.

The extra lookup stage introduces one additional AHB stall cycle on cached
lookups, even hits. This changes memory latency and needs functional and
performance validation; no 50 MHz timing closure is implied. No ULX3S 12F,
ULX4M, or ULX5M top-level configuration enables this experiment by default.

Select it only alongside registered cache-hit responses. Retain the previously
successful independent SRAM R/W port configuration for comparison:

```bash
cd /mnt/c/workspace/Hazard3-Doom

HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50 \
HAZARD3_ULX3S_85F_REGISTERED_READ_HITS=1 \
HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1 \
HAZARD3_ULX3S_85F_SRAM_DUAL_PORT_RW=1 \
HAZARD3_ULX3S_85F_CACHE_TAG_PIPELINE=1 \
NEXTPNR_SEED=11 \
./scripts/build-ulx3s-85f-doom.sh
```

The build and both sweep scripts stamp `fpga_ulx3s_85f.cache-tag-pipeline`,
reject mismatched frozen netlists, and separate timing results by `tagp0` or
`tagp1`. This is *not* a timing-allow-fail production build. The timing model
remains `--85k --speed 6` and all clocks must pass.

First run the cache regression with Icarus Verilog:

```bash
cd /mnt/c/workspace/Hazard3-Doom
iverilog -g2012 -DSIM -DHAS_REGISTERED_READ_HITS \
  -s tb_ulx3s_cache_tag_pipeline \
  -o /tmp/tb_ulx3s_cache_tag_pipeline.vvp \
  tests/tb_ulx3s_cache_tag_pipeline.v \
  third_party/Hazard3/example_soc/libfpga/mem/ahb_cache_writeback.v \
  third_party/Hazard3/example_soc/libfpga/mem/cache_mem_set_associative.v \
  third_party/Hazard3/example_soc/libfpga/mem/ahb_sync_sram.v \
  third_party/Hazard3/example_soc/libfpga/mem/sram_sync.v
vvp /tmp/tb_ulx3s_cache_tag_pipeline.vvp
```

A `PASS` for both pipeline modes is necessary before proceeding to a single
seed-11 synthesis/route. The test covers read/write hits and misses, partial
writes and dirty evictions, but is not a replacement for SoC-level simulation,
physical RAM collision testing, Doom operation, or hardware qualification.
Do not flash an unqualified 50 MHz image.


### ULX3S 85F fast tag-RAM write-data experiment (November 2026)

The 50 MHz seed-11 design with cache tag pipeline enabled reported 36.84 MHz.
The final path started at Hazard3 `m_result`, crossed CPU/debug and the AHB
address multiplexers, and ended on the SDRAM cache tag RAM `DIA5` write-data
input (27.14 ns total, including 21.89 ns routing). The registered tag-hit
experiment did not cut this write-data path.

`HAZARD3_ULX3S_85F_TAG_RAM_MODE` selects the new opt-in implementation:

- `0`: original shared cache tag RAM and combinational write tag (default).
- `1`: shared tag RAM using the tag captured at the previous cache lookup.
- `2`: same registered tag, but one RAM per cache way, each with an independent
  write enable; avoids the read-modify-write mux for unselected ways. Only use
  with the zero-filled ULX3S tag preload file. Nonzero preload files would
  need to be split into one file per way first.

For the speed-grade-6 experiment, retain the best tested SRAM/cache settings
(`REGISTERED_READ_HITS=1`, `SRAM_WRITE_BUFFER=1`, `SRAM_DUAL_PORT_RW=1`) and
turn the unsuccessful `CACHE_TAG_PIPELINE` option back off (`0`). Test
`TAG_RAM_MODE=2` first, using the `tests/tb_ulx3s_fast_tag_ram.v` regression
and a single nextpnr seed. A change to tag RAM mode invalidates the saved
netlist and makes its own sweep directory (`trm0`, `trm1`, or `trm2`). The
qualified 25 MHz profile and the ULX3S 12F retain mode `0`.

The change targets a measured path, but no 50 MHz route is yet verified.

### ULX3S 85F AHB cache address pipeline experiment (November 2026)

The speed-grade-6 seed-11 route with `TAG_RAM_MODE=2` failed at 35.82 MHz.
Its critical path ends at cache **data** RAM pin `ADA1` (27.92 ns total,
6.47 ns logic + 21.45 ns routing). The cache previously drove that RAM
address directly from the live AHB address bus.

`HAZARD3_ULX3S_85F_CACHE_ADDR_PIPELINE=1` adds an AHB wait cycle for
cacheable accesses: the cache captures the address in its existing
`src_addr_dphase` register, then reads synchronous tag/data RAM in a new
`S_READ_LOOKUP` / `S_WRITE_LOOKUP` state. The RAM address mux no longer
depends on `src_haddr`. It requires registered cache hits, is disabled by
default, and does not change 12F. This mode is unqualified until simulation,
routing and board-level testing pass.

For the next comparison, use the best previously measured settings:

```bash
HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50 \
HAZARD3_ULX3S_85F_REGISTERED_READ_HITS=1 \
HAZARD3_ULX3S_85F_SRAM_WRITE_BUFFER=1 \
HAZARD3_ULX3S_85F_SRAM_DUAL_PORT_RW=1 \
HAZARD3_ULX3S_85F_CACHE_TAG_PIPELINE=0 \
HAZARD3_ULX3S_85F_TAG_RAM_MODE=0 \
HAZARD3_ULX3S_85F_CACHE_ADDR_PIPELINE=1 \
NEXTPNR_SEED=11 ./scripts/build-ulx3s-85f-doom.sh
```

For the AHB cache address-stage regression, run `tests/tb_ulx3s_cache_addr_pipeline.v`
with `iverilog -g2012 -DSIM -DHAS_REGISTERED_READ_HITS`, the cache RTL,
`cache_mem_set_associative.v`, `ahb_sync_sram.v`, and `sram_sync.v`.

## ECP5 experimental sweep options

Local ECP5 sweeps and the `FPGA seed sweep` workflow share the same
board profiles; CI exposes a deliberately smaller set of routing controls. Unset settings retain the established board defaults:

| Board | Device | Speed | Package | System / video / TMDS (MHz) |
| --- | --- | --- | --- | --- |
| ULX3S 85F | `--85k` | 6 | CABGA381 | 25 / 25 / 125 |
| ULX3S 12F | `--12k` | 6 | CABGA381 | 40 / 50 / 250 |
| ULX3S 45F (compact) | `--45k` | 6 | CABGA381 | 40 / 50 / 250 |
| ULX4M-LD 85F | `--um-85k` | 8 | CABGA381 | 40 / 50 / 250 |

By default, the ULX3S 12F uses `LFE5U-12F-6`, the ULX3S 45F uses `LFE5U-45F-6`, the ULX3S 85F uses
`LFE5U-85F-6`, and ULX4M-LD uses `LFE5UM-85F-8`. These are **board
baselines**; the chip fitted to an individual unit may differ.

ULX3S boards also exist with an **LFE5U-45F** in `CABGA381`. The workflow's
`ecp5_fpga_part` dropdown accepts `LFE5U-45F-6`, `LFE5U-45F-7`, and
`LFE5U-45F-8`; local builds accept the same `ECP5_PNR_DEVICE` values.
These select nextpnr `--45k --speed N` and ecppack IDCODE `0x41112043`.
A dedicated `ulx3s-45f` **seed-sweep target** uses the existing compact
12F-style Hazard3 SoC RTL, with its own 45F netlist and result directory.
Select `target=ulx3s-45f` and `board-default` (LFE5U-45F-6), or the exact
45F speed grade fitted to the board. It has a fixed **40 MHz** system clock,
**50 MHz** video clock requirement, **250 MHz** TMDS clock requirement,
and the selectable 32m/64m SDRAM memory profile. It does **not** yet provide
a separate production/firmware 45F Doom build or physical qualification. The existing `ulx3s-85f`
profile is also selectable for experiments, but its full netlist has been
observed using 164 DP16KD blocks, exceeding the **45F capacity of 108**.
The ULX3S sweep checks 45F EBR usage before routing, and will reject
an oversized synthesized design. Timing and physical-board behavior are
not yet qualified on the 45F; do not program a mismatched device.

Set `ECP5_PNR_DEVICE` to the exact device family/capacity/speed, such as
`LFE5UM5G-85F-8`, for local builds and sweeps. GitHub Actions offers the
same choice as the single `ecp5_fpga_part` dropdown. The selection changes
nextpnr's device/timing model **and** ecppack's JTAG IDCODE. It does not
change the RTL, physical clock, or the installed chip. Both 85F board profiles
accept LFE5U-85F and LFE5UM-85F at grades 6/7/8, and LFE5UM5G-85F at grade 8.
For example, use `ECP5_PNR_DEVICE=LFE5U-85F-6` on ULX4M-LD or
`ECP5_PNR_DEVICE=LFE5UM-85F-8` on ULX3S-85F if that exact part is installed.
These selections do not establish physical compatibility or hardware
qualification. Do not use a faster chip model to qualify a slower chip's bitstream.

`ECP5_PNR_SPEED_GRADE=6|7|8` remains available for local, same-family
speed-only experiments. Omit `ECP5_PNR_DEVICE` when using this override;
if both are supplied, they must agree. The optional `ECP5_PNR_PACKAGE`
continues to default to `CABGA381`. A different family/package must be
verified for physical pin and electrical compatibility with the board.

The ECP5-5G (`LFE5UM5G`) family supports speed grade 8 only. In particular,
`LFE5U-85F-8` and `LFE5UM5G-85F-8` have **different timing models**.
The 12F and 85F sweep entry points retain their original filenames but now
call `sweep-ulx3s-common.sh`. This shared driver handles seed parsing, routing,
bitstream packaging and CSV reporting. Board-specific synthesis and validation
remain explicit: the 12F keeps its fixed 40 MHz PLL, memory profile and 32-EBR
limit; the 85F keeps its selectable clock, cache/SRAM synthesis stamps, and
physical clock PASS checks. Changing `ECP5_PNR_DEVICE` selects the actual chip,
not a different board configuration. The ULX4M-LD sweep shares the same clock discovery helper.

For the **physical** ULX3S 85F or ULX4M system clock, use
`HAZARD3_ULX3S_85F_SYS_CLK_MHZ` (25, 40, 50) or
`HAZARD3_ULX4M_SYS_CLK_MHZ` (25, 40, 50). These options control the
existing supported RTL clock profiles. ULX3S 12F and 45F remain fixed at 40 MHz.

`SWEEP_SYS_TARGET_MHZ`, `SWEEP_VIDEO_TARGET_MHZ`, and
`SWEEP_TMDS_TARGET_MHZ` accept decimal MHz for Fmax qualification and reporting.
ULX4M also accepts `SWEEP_LITEDRAM_TARGET_MHZ` and
`SWEEP_INIT_TARGET_MHZ` (defaults 60.01 and 25.00). The similarly named CI `sweep_*_target_mhz` inputs are independent diagnostic thresholds, not local qualification overrides. None of these overrides changes the physical
PLL frequencies or nextpnr constraints.

**ECP5 routed sweeps:** all ECP5 profiles use the same clock discovery helper.
It identifies the oscillator and PLL outputs by their hardware divider/feedback
parameters and connected signal bits in the frozen Yosys netlist, not by
flattened instance names or the FPGA part. Designs with LiteDRAM additionally
check its PLL and edge-clock divider path. The helper prints all aliases and
matches exact nextpnr clock names in the final routed timing report. Each reported
constraint must match the physical board clock (within 0.01 MHz to account for
nextpnr rounding). The ULX4M physical LiteDRAM clock is nominally 60 MHz; the
existing 60.01 MHz Fmax qualification threshold remains in force. A missing,
ambiguous, or incorrectly constrained clock is a routing/report ERROR, not a
timing FAIL. All required clocks must meet physical and configured Fmax targets;
lower diagnostic targets do not qualify hardware. Local `SWEEP_*_TARGET_MHZ`
values affect PASS qualification; CI workflow experimental inputs are instead
reported separately and never change baseline PASS. Metadata records both the
requested local threshold and the effective requirement (the greater of the
board qualification floor and the requested threshold).

The sweep clock profile is defined in `scripts/sweep-ecp5-clocks.py`.
To inspect its physical constraints and minimum Fmax requirements without
synthesis or routing, run from Ubuntu/WSL Bash:

```bash
python3 scripts/sweep-ecp5-clocks.py profile ulx4m-ld-85f 40
```

The columns are clock role, nominal physical MHz, and minimum Fmax MHz.
The shared Bash helper resolves the effective thresholds once and uses them
for routing qualification and metadata. The CI live watcher uses the same
helper to display physical clock frequencies and effective Fmax requirements
for every ECP5 board. For ULX5M-GS it displays the GateMate system clock
(`ULX5M_SYS_CLK_MHZ`, default 12 MHz) and the matching Fmax requirement.
The experimental comparison reads the frozen metadata. The RTL/PLL
configuration remains the physical implementation, and must agree with the
profile (checked against nextpnr's final report).
The CI `Show parameters` step records the original dispatch inputs before
checkout. After checkout, `Show board clock requirements` displays the
physical MHz, baseline Fmax, original experimental input, and resolved
experimental Fmax for each applicable ECP5 clock. `board-default` resolves to
the baseline Fmax; the experimental comparison does not alter hardware PASS.

`SWEEP_PACK_BITSTREAMS=1` (default) packs timing-passing ECP5 seeds.

`SWEEP_PACK_BITSTREAMS=0` skips packing for timing-only local sweeps.

`SWEEP_PACK_BITSTREAMS=2` packs both PASS and FAIL seeds for local diagnostics;
the CI preflight uses the same mode to test `ecppack` even if its first seed
misses timing. Such a failing bitstream is not retained by CI. When retaining
bitstreams is disabled, subsequent ECP5 jobs skip packing. ULX5M packing is unchanged.

The GitHub Actions workflow routes the first requested ECP5 seed as a global
preflight before starting remaining seed groups. A valid timing FAIL may pass
preflight; a timeout, invalid clock report, or pack/tool error blocks the matrix.
The preflight result is included exactly once in the final sweep. ULX5M retains
its existing route matrix. The summary exports `toolchain-performance.csv`
(min/median/max Fmax, pass/fail/error counts, route durations and provenance,
including Yosys/nextpnr version output and the packer launcher/binary SHA-256).
`toolchain-history-<board>` is a compact rolling CSV artifact (90-day requested
retention, subject to repository policy). It merges up to five recent available
histories from the same repository, branch and board, plus the previous history
from the current run when available. If none is available, history starts
over. Same-board/ref workflow concurrency serializes normal runs.
Compare identical design revisions, physical profiles, device and seed ranges
when attributing changes to the toolchain. Download the history CSV periodically
for permanent archival. The monthly workflow targets `develop` on the first of each month at 08:23 UTC,
resolves the latest OSS CAD Suite, and dispatches all five targets for seeds
1–260, four parallel jobs per board, `retain_bitstreams=false`, and
`breadcrumb=monthly`. Dispatcher success means launches succeeded, not that
child sweeps passed. The separate SERV bootloader workflow is not scheduled.
The monthly dispatch uses the configured `SEEDS_PER_JOB`
value for every board (default 2), including ULX3S-45F. The first ECP5 seed
is routed separately as preflight; subsequent groups use the configured size.
The dispatcher prints the group size for each target.

### GitHub Actions input reference

The current `.github/workflows/ulx4m-ld-seed-sweep.yml` defines these 25 inputs.
`—` denotes an empty default or free input. See [Timing and Seed Sweeps](../docs/reference/timing-sweeps.rst) for semantics and compatibility rules.

| Input | Default | Choices |
| --- | --- | --- |
| `breadcrumb` | — | — |
| `target` | `ulx3s-85f` | `ulx3s-12f`, `ulx3s-45f`, `ulx3s-85f`, `ulx4m-ld-85f`, `ulx5m-gs` |
| `ecp5_fpga_part` | `board-default` | `board-default`, `LFE5U-12F-6`, `LFE5U-12F-7`, `LFE5U-12F-8`, `LFE5U-45F-6`, `LFE5U-45F-7`, `LFE5U-45F-8`, `LFE5U-85F-6`, `LFE5U-85F-7`, `LFE5U-85F-8`, `LFE5UM-85F-6`, `LFE5UM-85F-7`, `LFE5UM-85F-8`, `LFE5UM5G-85F-8` |
| `seed_first` | `1` | — |
| `seed_last` | `50` | — |
| `max_parallel` | `20` | `4`, `8`, `12`, `20` |
| `seeds_per_job` | `2` | `1`, `2`, `3`, `4`, `5`, `9` |
| `retain_bitstreams` | `false` | `false`, `true` |
| `ulx3s_85f_sys_clk_mhz` | `25` | `25`, `40`, `50` |
| `ulx3s_85f_50mhz_best_config` | `false` | `false`, `true` |
| `hdmi_output_resolution` | `board-default` | `board-default`, `640x480`, `1024x600` |
| `ulx3s_85f_extended_modes` | `0` | `1`, `0` |
| `ulx3s_12f_memory_profile` | `32m` | `32m`, `64m` |
| `ulx4m_sys_clk_mhz` | `40` | `25`, `40`, `50` |
| `ulx4m_litedram_cpu` | `serv` | `serv`, `vexrisc` |
| `ulx4m_heap_timingweight` | `30` | `10`, `20`, `30`, `40` |
| `ulx5m_sys_clk_mhz` | `12` | `12`, `20`, `25` |
| `ulx5m_heap_beta` | `0.6` | `0.4`, `0.5`, `0.6`, `0.7`, `0.8` |
| `sweep_sys_target_mhz` | `board-default` | `board-default`, `12.00`, `20.00`, `25.00`, `40.00`, `50.00`, `55.00`, `60.00` |
| `sweep_video_target_mhz` | `board-default` | `board-default`, `25.00`, `30.00`, `50.00`, `60.00` |
| `sweep_tmds_target_mhz` | `board-default` | `board-default`, `125.00`, `150.00`, `200.00`, `250.00`, `300.00` |
| `sweep_litedram_target_mhz` | `60.01` | `60.01` |
| `sweep_init_target_mhz` | `25.00` | `25.00` |
| `placer` | `heap` | `heap`, `sa` |
| `oss_cad_suite_version` | `2026-12-05` | — |

ECP5 reserves the first seed for preflight; at most 256 remaining groups
are permitted. GateMate uses at most 256 groups without preflight.
The same selected OSS CAD Suite release is used for synthesis and routing.

Examples (experimental device selection; physical clocks unchanged):

```bash
ECP5_PNR_DEVICE=LFE5U-45F-6 SWEEP_JOBS=4 ./scripts/sweep-ecp5.sh ulx3s-45f 151
ECP5_PNR_DEVICE=LFE5UM5G-85F-8 SWEEP_JOBS=4 ./scripts/sweep-ulx3s-85f.sh 11
ECP5_PNR_SPEED_GRADE=6 SWEEP_JOBS=4 ./scripts/sweep-ulx4m-ld.sh 1-32
```

Default-device sweep directories remain unchanged. Different chip families,
speed grades, or packages create separate sweep output directories so a 5G
PASS cannot be confused with an ordinary ECP5 route. The selected part and
IDCODE are recorded in per-sweep metadata.
