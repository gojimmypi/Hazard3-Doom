# ULX5M-GS USB DFU runtime

The optional USB runtime secondary combines the existing walking-LED example
with a SERV-based USB DFU runtime interface. The LED-only secondary and the
standard primary remain the default targets. The runtime does not implement
flash reads, erase, writes or arbitrary configuration addresses.

## BRAM recovery and production acceptance (2026-12-24)

The canonical packaged primary and secondary now contain the production
pair tested on 2026-12-24. On one V005 with JP1 closed,
each recovery image passed one guarded SRAM load, USB enumeration,
descriptor and DFU checks, 20 USB bus resets and 10,000 read-only
control transfers with zero mismatches. These tests used local changes
over `2ee6a269ac45a5916150c06545e9b034bf3ef86b`. The final offline
build reproduced both tested binaries byte for byte.

| SRAM image | Observed state | SHA256 |
| --- | --- | --- |
| Maintenance | FWPM disarmed | `d44b2d2f0f7761d2ca7cd27725b9cb4ee96ce2acff1626f612e8a7fa2b0a936d` |
| Secondary runtime | DFU appIDLE | `940224921daf7de0eabb9bf421d85641fce1659481208a60694de8d069bf92dc` |

The [installed production pair](https://github.com/gojimmypi-test/Hazard3-Doom/blob/3c306c49f7a10452d6f329e184dbd6d33aa0008f/bin/ulx5m-gs/91444761/README.md) passed
full-chip readback, BTN2 recovery and 13 unassisted SPI starts. A powered
reset returned to runtime with contact chatter during release. See the
[qualification evidence and limitations](ULX5M-PLL-QUALIFICATION.md#production-acceptance-2026-12-24).
USB bus resets leave the FPGA configured and do not exercise the startup copy.

The workaround addresses observed corruption in initialized writable
BRAM. Readback compares RAM with the same ROM used for copying, so it
cannot detect matching corruption in both. The physical cause is unresolved.

To reproduce the candidate, use the [hosted workflow](../.github/workflows/ulx5m-serv-tests.yml)
with OSS CAD Suite 2026-12-05, xPack 12.2.0-1 and seed 160. Use
`NEXTPNR_EXTRA_ARGS=--tmg-ripup` for runtime and maintenance only,
default placement for the runtime-capable primary and `HEAP_BETA=0.5`
for the [startup diagnostic](ULX5M-STARTUP-DIAGNOSTIC.md).
After maintenance qualification run `python3 tests/check_ulx5m_bram.py`
from `bootloader-serv` to test capacity, ROM verification, reset gating,
byte writes and recovery after injected faults.

## Qualified V005 release

The current packaged primary and secondary are the seed-160 pair from
source `914447610b705d12c2132ba6f2cfd25785708761`. See the
[immutable archive](https://github.com/gojimmypi-test/Hazard3-Doom/tree/3c306c49f7a10452d6f329e184dbd6d33aa0008f/bin/ulx5m-gs/91444761)
for receipts, source manifests and cold-start evidence. The raw primary
is 421539 bytes and the raw secondary is 340730 bytes. Qualification
is limited to one V005 with JP1 closed; the packaged maintenance image
is unchanged and remains SRAM-only.

Verify the current package offline from the repository root:

```sh
(cd bin && sha256sum -c INVENTORY.sha256)
python3 scripts/factory-install-ulx5m-bootloader.py preflight
```

### Historical 2026-12-15 release

The following reproduction and acceptance records apply to the older
release, not the current primary and secondary.

On 2026-12-15 the primary and SRAM maintenance images were reproduced
byte for byte from commit `75862389e540b2b599c07b65c544348301997b22`,
tree `877e87ac38366f9fb9f477e2289af69b1e32b84b`. The earlier primary
tree `b9aaee00e7dfccf86e90d0873484b7d252211636` differs only in the
configuration parser and two tests. The unchanged runtime comes from
`112dd586cc8f9168c3488b9159c80ca98137ea45`. See the
[artifact table](../bin/README.md#ulx5m-gs-bootloader-and-runtime-images)
for lengths, hashes and build paths. Verify the release checkout from its root.

```sh
(cd bin && sha256sum -c INVENTORY.sha256)
python3 bootloader-serv/tests/ulx5m_dfu_update.py --runtime-image --image bin/fpga_ulx5m_gs_runtime.bit
```

### Reproduce the primary and maintenance images

Use a separate clean checkout of the qualified commit. Keep the release
checkout intact for comparison. Use OSS CAD Suite 2026-12-05 (Yosys
0.71+207 1813f7b2b, nextpnr-himbaechel 0.11.1-146-gff473630, gmpack
SHA256 `244094253e1a740f3e13f90d21f280dc4c1952277284a9fb027ede84198db1a6`),
xPack RISC-V GCC 12.2.0 and SERV 1.4.0 at
`7d9cde4e6ca4f4c84d7512a752a4c187537dd373`. Put the tools on PATH.
Run from the qualified source root. Set RELEASE to the absolute path of
the historical release checkout at `306cfc873adb5e933f49163d4e067b4d1a12568b`,
not the current checkout. Both builds use seed 160 and USB FAST slew at 3 mA.

```sh
set -e
: "${RELEASE:?Set RELEASE to the release checkout}"
test "$(git rev-parse HEAD)" = 75862389e540b2b599c07b65c544348301997b22
CROSS="$(dirname "$(command -v riscv-none-elf-gcc)")/riscv-none-elf-"
make -C bootloader-serv -f Makefile.ulx5m-gs SEED=160 CROSS="$CROSS" DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1 build qualify
make -C bootloader-serv -f Makefile.ulx5m-gs SEED=160 CROSS="$CROSS" maintenance-build
out=bootloader-serv/build-ulx5m-gs
cmp "$out/bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit" "$RELEASE/bin/fpga_ulx5m_gs_bootloader.bit"
cmp "$out/maintenance/top_ulx5m_gs_bootloader-SRAM-MAINTENANCE.bit" "$RELEASE/bin/fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit"
git show 112dd586cc8f9168c3488b9159c80ca98137ea45:bin/fpga_ulx5m_gs_runtime.bit | cmp - "$RELEASE/bin/fpga_ulx5m_gs_runtime.bit"
```

### Installation and physical acceptance

The initial installation was a primary-only upgrade on one USB-readable board
with a working runtime. A subsequent same-payload runtime rewrite passed the
secondary USB acceptance below. Blank-board installation remains unqualified.
Use the [guarded native USB installer](../scripts/README.md#guarded-native-usb-primary-installation).
Keep the original receipts, stable power and an independent recovery path.
Never install FWPM in flash or substitute packaged files for build receipts.

1. The primary passed 2048 consecutive read comparisons and a 4 MiB comparison
   without retries. Preserve two matching full backups and their manifest.
2. With power off select SW1 ON/ON for the guided SRAM procedure. Power
   ULX5M before Tigard. Hold BTN2 for the FWPM load and release on D4.
   Require disarmed FWPM, the expected protected range, JEDEC and sample.
   Review the offline plan and live full-chip comparison before human approval.
3. The installer reported all 524288 bytes programmed. During readback
   USB disconnected at `0x2158c0` (EIO then ENODEV). Cause unresolved.
   The attempt marker was retained. After a separately authorized volatile
   FWPM reload, an independent read matched all 4194304 expected bytes,
   including the unchanged 3.5 MiB above the primary. Never repeat a write
   based on a verification failure.
4. The initial BTN2 cold boot had dark D0-D7 and no enumeration with
   unpowered Tigard attached and Saleae connected. Cause unresolved.
   **Physically disconnect all test equipment**, including JTAG wiring
   and probes, while unpowered. Set SW1 OFF/OFF. Wait ten seconds with
   all LEDs dark and power only through the module native USB port.
5. Without BTN2, SPI boot enumerated primary 0002 then walking-LED runtime
   0100 in appIDLE. USB DETACH returned 0002 on the same port in about
   604 ms. Claimed dfuIDLE persisted for 16 seconds. On an isolated boot
   holding BTN2 until D4, dfuIDLE persisted at least 38 seconds before
   claim. Both paths passed three matching 4 KiB reads. Neither isolated
   boot used JTAG or a host SRAM load.


### Secondary USB update acceptance (2026-12-15)

**PASS: one same-payload secondary update on one ULX5M-GS V005.** The test
used the packaged release commit `306cfc873adb5e933f49163d4e067b4d1a12568b`
(tree `5158d05a217555c0fa83c19843ebb72551ceed98`), merged in PR #20 as
`9f044dd6d70e7e5218c4ba0357d3813be2ed23a1`. No new firmware, RTL, build,
primary installation or JTAG operation was required for the secondary test.

Native Linux, SW1 OFF/OFF, module USB power/data only, Tigard and Saleae
probes physically disconnected. The operator confirmed walking LEDs on the
pre-write normal cold boot. The runtime enumerated at revision 0100 and
recovered from a deliberately malformed GETSTATE (wValue 1, STALL followed
by valid GETSTATE returning appIDLE). DETACH returned revision 0002 on
the same physical USB port in 604 ms; claimed dfuIDLE persisted past
16 seconds. The FWTF writer was idle and JEDEC was 1F 42 16.

| Check | Result |
| --- | --- |
| Runtime candidate length / CRC32 | 297018 bytes / `5d9408f0` |
| Runtime SHA256 | `285ebc693b9625e605240e5e917b0b5aeeb144859db3d361fc9fe3c62b7c7e0d` |
| Primary first 4 KiB SHA256 | `23f712859ddb4ac6abb9f415939674a636b5e5ab51310495dbdf322e49808186` |
| Two complete pre-write flash dumps | Matching 4194304 bytes each, matching the verified post-primary baseline |
| Full-chip before/after SHA256 | `08f66e048d577263bc5610518a4a42e757c529327c6d5e5374c37bfa2879b84d` |
| Intended image / erase footprint | `0x201000..0x249839` / `0x201000..0x249fff` (73 sectors) |
| Guarded USB write | One explicitly authorized attempt; all bytes transferred; firmware FINISH and independent host readback passed |
| Full-chip post-write comparison | All 4194304 bytes identical; primary and all out-of-range bytes unchanged; final 1990 padding bytes FF |
| Post-write cold boot / USB return | Runtime 0100; same-port DETACH to 0002 in 604 ms; claimed dfuIDLE after 16 seconds |
| Post-reboot read-only verification | Three matching primary 4 KiB samples and complete runtime readback passed |

No USB errors or read retries were reported in the supplied acceptance
transcripts. The first offline sector-padding assertion failed with an escape
sequence warning despite matching full-chip digests. A corrected offline
comparison of the saved files confirmed byte-for-byte equality and all 1990
padding bytes FF, without another hardware read or write. Preserve both
records. The final acceptance script reported `SECONDARY_FINAL_ACCEPTANCE=PASS`;
the final runtime USB identity and successful DETACH establish runtime
execution after the cold-boot step, not a separately logged final LED
observation.

This is functional qualification of the existing guarded USB updater
(`tests/ulx5m_dfu_update.py --runtime-image`) and the exact packaged
runtime, not proof that a different payload persisted or that a new version
was installed. The update is in-place and non-atomic. Blank-board bootstrap,
changed-version updates, interrupted-write recovery, other boards and
long-term endurance remain unqualified. The earlier primary-maintenance
disconnect and instrument-connected boot failure remain unexplained.
FWPM remains SRAM-only. The walking-LED runtime is not Doom.

Keep raw flash dumps, the milestone archive, write-attempt marker and
complete logs private; share only the sanitized qualification record.
Stop hardware testing after the scoped acceptance passes.

## Architecture

- `rtl/ulx5m_usb_dfu_runtime.v`: reusable SERV/USB/return module. Connect the
  board oscillator, USB D+/D- and pull-up, and use `clk_app` as the buffered
  25 MHz application clock. Firmware and return ROM paths are parameters.
- `rtl/top_ulx5m_gs_runtime_secondary.v`: combines the runtime and existing
  walking-LED RTL without altering the LED pattern.
- `fw/usb_dfu_runtime.c`: reusable DFU runtime control-request handler.
  Register after `usb_init()`; the application owns the disconnect and reboot.
  Only the successful DETACH status-stage completion requests a return.
- `fw/ulx5m_runtime_main.c`: disconnect USB and issue the fixed MMIO return
  request. The independent 25 MHz configuration sequencer delays about 21 ms
  before requesting reconfiguration; USB and SERV use the 48 MHz clock.
- `rtl/ulx5m_dfu_entry_window.v`: optional primary startup policy. BTN2 or an
  explicit USB claim holds the primary in DFU; otherwise normal autoboot
  begins after about 11.2 seconds, followed by the existing handoff delay.

Both images retain the existing bench VID:PID 1d50:614b. The runtime advertises
DFU protocol 1 and bcdDevice 0x0100; the opt-in primary advertises DFU protocol
2 and bcdDevice 0x0002. The primary remains at flash address 0x000000 and the
secondary at 0x201000. No persistent flag is assumed to survive warmboot.

## Offline build and qualification

From `bootloader-serv/` in WSL with the configured OSS CAD Suite 2026-12-05
and RISC-V GCC toolchain:

```sh
make -f Makefile.ulx5m-gs runtime-host-test
make -f Makefile.ulx5m-gs runtime-secondary-test
make -f Makefile.ulx5m-gs runtime-secondary-build SEED=160 NEXTPNR_EXTRA_ARGS=--tmg-ripup
make -f Makefile.ulx5m-gs runtime-secondary-qualify SEED=160
```

The GateMate primary and runtime share a 16 KiB read-only firmware ROM
and 32 KiB writable RAM. The build rejects empty, partial-word and oversized
firmware binaries. The controller copies the padded ROM, clears the upper
half of RAM and checks all 8192 words before releasing SERV. A mismatch
keeps firmware and USB in reset until the next system reset. The walking
LED circuit has its own clock and does not prove that SERV started.

Qualification uses gmunpack to compare the firmware and USB microcode
in the packed configuration with the synthesized read-only memories.
This does not test physical RAM or USB enumeration.

The current packaged runtime and primary were qualified together. Treat
any new runtime build as a separate candidate until verified. The runtime
candidate is in `build-ulx5m-gs/runtime-secondary/`. Packing uses a fixed
return target of zero and checks that the generated configuration command ROM
matches the final packed image. Qualification checks the source manifest,
image receipt, pin mapping, independent configuration clock and routed timing.

Build the matching opt-in full-image primary separately:

```sh
make -f Makefile.ulx5m-gs build SEED=160 DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1
make -f Makefile.ulx5m-gs qualify SEED=160 DFU_FULL_IMAGE=1 RUNTIME_WINDOW=1
python3 tests/ulx5m_flash_install.py preflight --runtime-primary
```

The opt-in build uses the existing primary output directory, but the receipt
has a separate FWTF-RUNTIME profile. Preserve the previously qualified primary
image and its receipts outside that directory. Preflight does not authorize a
flash write. The installer requires the explicit runtime-primary option and
its separate rollback/authorization confirmation. Keep the physical BTN2
recovery procedure and a verified external programming/rollback path available.

Secondary preflight (no programming):

```sh
python3 tests/ulx5m_dfu_update.py --runtime-image \
    --image build-ulx5m-gs/runtime-secondary/top_ulx5m_gs_runtime_secondary-SOURCE-CANDIDATE.bit
```

Do not substitute this image for the plain native secondary in the existing
installer. The runtime-specific preflight validates the zero return target;
execution still requires the existing explicit confirmation and image hash.

## USB-only return to DFU

Once both compatible images have been independently qualified and installed
on a recoverable bench board, use a host with PyUSB and a compatible libusb
backend. On Windows, the commands can be run with `py -3` in place of
`python3`; use a compatible USB driver. On WSL, the USB device must be made
available to Linux, including after re-enumeration.

```sh
python3 tests/ulx5m_runtime.py enter-dfu
```

The helper verifies a single runtime device in appIDLE, sends DFU_DETACH,
waits for the opt-in primary on the same physical USB port, explicitly claims
it and verifies dfuIDLE. It does not send flash commands. A backend that cannot
identify the physical USB port is rejected. `claim-dfu` can claim an already
enumerated opt-in primary. A plain `dfu-util -e` sends DETACH but does not issue
the claim, so the primary can autoboot again. The original primary has no
claim window; USB-only return requires the opt-in primary.

## Bench validation

With a verified rollback path and SW1 in the existing normal SPI boot setting:

1. Run offline host, RTL, synthesis, routing and packing qualification for
   both images before attempting to install either candidate.
2. Verify the physical BTN2 recovery path and that an unclaimed primary
   autoboots normally. Verify the existing LED sequence and runtime USB
   enumeration without pressing BTN2.
3. Send DETACH using `enter-dfu`. Verify USB disconnect, re-enumeration as
   protocol 2, and dfuIDLE. Wait more than 15 seconds to verify the hold.
4. Repeat the return after power cycling; verify that malformed runtime DFU
   requests do not reconfigure or alter flash.
5. Only after these checks, perform an explicitly authorized secondary update
   using the existing guarded updater and validate normal boot again.

Offline qualification alone does not establish that reverse GateMate
reconfiguration works on the physical board or that either candidate meets
hardware timing and USB interoperability requirements.

## SRAM-only primary maintenance

The dedicated `maintenance-build` target produces an SRAM-only firmware image
with USB revision `0x0003` and writer identity `FWPM`. It requires BTN2 at
startup, has no fabric configuration controller or automatic boot handoff,
and never uses the JTAG-to-SPI bypass. The firmware accepts only an explicitly
armed, ordered, complete 512 KiB primary partition stream. The SPI driver and
programming state machine independently bound writes to `0x000000..0x07ffff`.
Normal primary firmware continues to protect this range.

With OSS CAD Suite and RISC-V GCC on the WSL or Linux PATH:

```sh
make -f Makefile.ulx5m-gs maintenance-host-test
make -f Makefile.ulx5m-gs maintenance-build SEED=160 NEXTPNR_EXTRA_ARGS=--tmg-ripup
make -f Makefile.ulx5m-gs maintenance-qualify SEED=160
```

The candidate is stored separately in `build-ulx5m-gs/maintenance/`. Never
install this maintenance image to persistent flash. Shared source changes
invalidate previous normal-primary and secondary source manifests; preserve
previously tested binaries and receipts, and rebuild/requalify normal images
before using the normal installer again.

Before probing the maintenance candidate, complete a verified native USB
full-chip backup using `scripts/ulx5m-usb-maintenance.py backup`. From the
repository root, supply that session directory and the independently measured
first-4-KiB flash SHA-256 to `sram-writer-probe`:

```sh
python3 scripts/ulx5m-usb-maintenance.py sram-writer-probe \
    --backup-session /path/to/usb-maintenance-session \
    --expected-sha256 <first-4-KiB-SHA256>
```

The helper verifies the backup pair before touching hardware, qualifies the
maintenance image, guides the BTN2 SRAM load, and checks the disarmed writer
identity, protected range, JEDEC ID and three identical reference reads. It
uses native Windows USB from WSL and does not send any write commands.

The maintenance image is an experimental firmware-side writer. Offline tests
and read-only hardware probing do not qualify physical primary programming.
The read-only maintenance utility exposes no persistent write or rollback
action. The separate guarded host installer is documented in
[Guarded native USB primary installation](../scripts/README.md#guarded-native-usb-primary-installation).
