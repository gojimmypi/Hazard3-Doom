# ULX5M-GS USB DFU runtime

The optional USB runtime secondary combines the existing walking-LED example
with a SERV-based USB DFU runtime interface. The LED-only secondary and the
standard primary remain the default targets. The runtime does not implement
flash reads, erase, writes or arbitrary configuration addresses.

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
make -f Makefile.ulx5m-gs runtime-secondary-build SEED=160
make -f Makefile.ulx5m-gs runtime-secondary-qualify SEED=160
```

Seed 160 is a starting point, not a qualified runtime seed. The runtime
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
