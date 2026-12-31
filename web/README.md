# Hazard3-Doom Web Device Tool

Try it live at [ulx3s.github.io/Hazard3-Doom](https://ulx3s.github.io/Hazard3-Doom/)

A dependency-free browser device tool for the Hazard3-Doom UART console, H3IMG and IWAD loading, ULX3S FPGA SRAM programming, HDMI screen snip, and optional local GDB/OpenOCD console-firmware loading. Web Serial and WebUSB device operations run directly in a Chromium-based browser; the console-firmware uploader uses the local `web-server.py` helper.

Windows users need to change drivers from default **FTDI** to **WinUSB** to use the WebUSB programmer.

![Zadig FTDI to WinUSB](../docs/images/Zadig-FTDI-to-WinUSB.png)

To change it back to default, find the **`ULX3S`** device in the `Universal Serial Bus devices` in Windows Device Manager.
Click "Update" and allow Windows to search for default drivers. Be sure to disconnect from the Web console when changing drivers.

![Windows set default USB from WinUSB](../docs/images/Windows-set-default-USB-from-WinUSB.png)

## Features

- Program ULX3S ECP5 FPGA SRAM from a `.bit` or `.svf` file through the board's US1 FT231X JTAG interface using WebUSB.
- Detect Windows, Linux, or macOS in the browser and link the FPGA **Docs** control directly to the matching host USB setup section.
- Probe and verify ECP5 12F/25F/45F/85F JTAG IDCODEs before programming.
- Validate and load a 32-bit RISC-V console firmware ELF through the existing OpenOCD/GDB loader.
- Connect/disconnect using the browser's serial-port picker.
- Enumerate all serial ports already authorized for this site and select which one Reconnect opens.
- Reconnect to the selected previously authorized port.
- Validate and upload packaged `.h3img` Doom images over UART using the monitor H3L handshake, with optional launch after upload.
- Validate and upload legal `.wad` IWAD files over UART using the monitor H3W handshake, with 64 MiB/32 MiB memory-profile selection and optional launch after upload.
- Configurable baud rate, data bits, parity, stop bits, and line ending, with all six serial controls kept on one desktop row.
- Separate collapsible **Device uploading** and **Serial connection** panels; the four upload/programming workflows are individually collapsible inside **Device uploading**.
- Live UART receive terminal with a bounded 1,000,000-character scrollback buffer.
- Command entry with Up/Down command history.
- RX/TX byte counters and session timer.
- Download the visible terminal contents as a timestamped `.log` file.
- Copy the full UART terminal contents to the clipboard with one click.
- Capture the current indexed HDMI source over UART and download the reconstructed full 1024x600 active display as a timestamped PNG.
- Optional local echo and auto-scroll.
- Viewport-filling desktop layout that keeps the UART command bar visible while the terminal expands to use available space.
- Collapsible Monitor, SAO / I2C, and I2CDriver GUI control sections.
- Prominent links to the Hazard3-Doom GitHub source and Read the Docs site.
- Hazard3-Doom command buttons for:
  - `help`
  - `sao info`
  - `sao scan`
  - `sao recover`
  - `sao gui`
  - `i2c gui`
- Send Enter, Ctrl-C, and a 150 ms serial break.
- One-byte I2CDriver GUI controls for `S`, `P`, `R`, `W`, `X`, `1`, `4`, `H`, `C`, and `Q` without appending a line ending.
- One saved custom command macro.
- No JavaScript packages, framework, build system, or cloud service required; the console firmware control uses the local `web-server.py` helper.

## Run locally

Web Serial and WebUSB require a secure context. `localhost` is suitable for local development.

From this directory, use the project server to enable the console firmware loader.
The default OpenOCD target is ULX3S 85F:

```bash
./web-server.py
```

For ULX3S 12F, select the matching board configuration explicitly:

```bash
./web-server.py --openocd-board ulx3s-12f
```

Then open `http://localhost:8000/` in a browser that supports Web Serial.

The static UART, H3IMG, IWAD, and FPGA controls also work with a generic static server,
but the console firmware loader will be unavailable:

```bash
python3 -m http.server 8000
```

## GitHub Pages

The files can be served unchanged by GitHub Pages. HTTPS satisfies the secure-context requirement for Web Serial and WebUSB. The console firmware control can also be used from GitHub Pages when `web-server.py` is running locally as a loopback-only helper. The public page calls `http://127.0.0.1:8000/api/console-firmware/...`; Chromium may ask the user to grant loopback/local-network access.

A convenient repository layout is:

```text
docs/
    uart/
        index.html
        app.js
        styles.css
```

The app does not send UART or FPGA programming data to a server. JavaScript communicates directly with the devices selected in the browser permission dialogs. A selected console firmware ELF is sent only to the loopback `web-server.py` helper, written to a temporary file, loaded by the repository's `scripts/load-firmware.sh`, and then deleted. The helper binds only to `127.0.0.1` and accepts cross-origin API requests only from the configured exact origins.

## Console firmware uploader

The collapsible **Console firmware uploader** sits between the FPGA flasher and
the Doom H3IMG uploader. It accepts `hazard3-boot-monitor.elf`, validates that the
file is a 32-bit little-endian RISC-V executable, rejects an ELF whose entry point
is in the Doom application region, and passes the monitor to the existing GDB loader.
The local server listens only on `127.0.0.1`, limits the ELF to
16 MiB, requires a custom local-request header, applies an exact CORS origin
allowlist, supports browser private-network preflights, and deletes the temporary
copy after the loader exits.

By default the loopback API allows the public origins
`https://gojimmypi.github.io` and `https://ulx3s.github.io`, plus the helper's
own exact loopback origins on its configured port (`http://127.0.0.1:<port>`
and `http://localhost:<port>`). This permits the same helper to serve the local
page and accept its ELF upload without broadening access to arbitrary localhost
ports. Additional exact origins can be added with repeated `--allow-origin`
options. Wildcard CORS is intentionally rejected.

The firmware does not need to listen for its own replacement. OpenOCD talks to
the Hazard3 debug module; GDB halts the processor, writes the ELF loadable
sections, runs `compare-sections`, sets the PC to `_start`, resumes the core,
and disconnects. `web-server.py` reuses an existing OpenOCD GDB server on port
3333 or starts OpenOCD with the selected board configuration. The default is
`ulx3s-85f`. For ULX3S 12F from the repository root, use:

```bash
./web/web-server.py --openocd-board ulx3s-12f
```

Then select the matching `hazard3-boot-monitor.elf` and load it. The browser
page may be the local page served by that helper or the public GitHub Pages site.
On the public site, use the **refresh** control next to **Local loader** after
starting the helper. Once the helper reports **Ready**, the page rechecks it every
five seconds and marks it unavailable if the loopback server stops responding.
The same status response reports whether a GDB server is listening on
`127.0.0.1:3333`, so the page can show a live OpenOCD status and disable the ELF
load button until OpenOCD is available. The helper checks the operating system TCP
listener tables rather than opening a connection to the GDB port; health checks must
not consume or disturb OpenOCD GDB connections. Each status request includes a
one-time challenge that the helper must echo, so a stale cached response cannot be
mistaken for a live helper. Do not keep the browser FPGA flasher connected to US1 while
OpenOCD owns that interface. An already-running GDB session may also own port 3333;
exit it before using the web loader.


For an additional authorization layer, start the helper with an access key:

```bash
./web-server.py --access-key
```

With no value after `--access-key`, the helper prompts for the key without echoing
it or placing it in the command line. Enter the same key in the web UI and press
**refresh**. The browser keeps the key only in page memory; it is not written to
local storage. An explicit value is also supported for automation, although it is
less private because it can be retained in shell history or visible in the
process command line:

```bash
./web-server.py --access-key 'example-change-me'
```

The key is defense in depth. The helper still binds only to loopback, checks the
request `Origin`, and requires the custom local-loader request header.

By default the local server invokes `../scripts/load-firmware.sh`. Override the
loader only when testing another checkout:

```bash
./web-server.py --firmware-loader ../scripts/load-firmware-12f.sh
```

## Doom H3IMG UART uploader

The collapsible **Doom H3IMG uploader** loads a packaged `.h3img` Doom image through the same Web Serial connection used by the UART terminal. It does not write the SD card. The UART terminal remains connected and continues to display monitor output during the transfer; the uploader temporarily owns UART writes so unrelated commands cannot corrupt the binary stream. The resident monitor must be active at its `>` prompt; if Doom is running, stop Doom first and wait for the prompt before starting the upload.

The browser validates the fixed 64-byte `H3I1` package header, format version, CRC32 flag, reserved words, package length, and payload CRC32 before sending anything. It then follows the same H3L handshake as `doom/upload-doom-image.py`:

```text
browser -> l
monitor -> H3L READY\r\n
browser -> 64-byte H3IMG header
monitor -> header summary
monitor -> H3L DATA\r\n
browser -> raw H3IMG payload bytes
monitor -> H3L OK ...\r\n
```

The payload is sent in 4096-byte browser writes while the page shows transfer progress. Normal UART command controls and screen-snip capability probes are suspended during the binary transfer so no unrelated byte can be inserted into the H3IMG payload. The monitor still performs its own header and CRC validation before accepting the image. On ULX3S 12F, transfer progress can reach 100% before the monitor finishes copying and CRC-verifying the restart image, so the browser allows an additional 60 seconds beyond the calculated UART wire time while waiting for `H3L OK` and shows a finalization status message. If the initial `H3L READY` response times out, the page shows a prominent monitor diagnostic. When the local helper is available, that diagnostic also reports whether OpenOCD is listening on port 3333 and suggests loading or reloading `hazard3-boot-monitor.elf` when appropriate. OpenOCD is needed to load the monitor, but it does not need to remain running after the monitor has been loaded.

**Launch with `j` after upload** is optional and disabled by default. When selected, the browser sends the monitor's raw `j` command only after `H3L OK` is received.

## Doom IWAD UART uploader

The collapsible **Doom IWAD uploader** accepts a legally obtained `.wad` file and follows the same H3W protocol as `doom/upload-wad.py`. The browser validates the `IWAD` identification, directory bounds, every lump range, Doom-visible filename, reserved SDRAM size, and CRC32 before sending anything.

If the initial `H3W READY` response times out, the page provides the same resident-monitor/OpenOCD diagnostic used by the H3IMG uploader.

Select the memory profile that matches the resident monitor build:

- `64m`: load address `0x22c00000`, for ULX3S and ULX4M-LD.
- `32m`: load address `0x21000000`, for ULX4M-LS.

The transfer sequence is:

```text
browser -> w
monitor -> H3W READY\r\n
browser -> 64-byte H3W header
monitor -> H3W DATA\r\n
browser -> raw IWAD bytes
monitor -> H3W OK ...\r\n
```

The IWAD is sent in 4096-byte writes with visible byte and percentage progress. Normal command controls and screen-snip probes are suspended until the binary transfer completes. **Launch with `j` after upload** remains optional and is sent only after `H3W OK`. Commercial IWAD files are not provided by this project and should not be committed to the repository.

## HDMI screen snip

The **Screen snip** button sends reserved raw control byte `0x1d` to the active Hazard3-Doom display owner. Running Doom and the active I2CDriver GUI respond with a short ASCII header followed by a binary RGB332 palette and indexed source frame. The browser consumes that transfer without placing it in the terminal, reconstructs the FPGA nearest-neighbor scaling, and downloads a 1024x600 PNG.

Before enabling the button, the browser sends capability query byte `0x1c`. A screen-snip provider replies with ACK byte `0x06`. The resident monitor replies with ACK when a retained HDMI frame is available and NAK byte `0x15` only when no capturable frame has been presented yet. A timeout means the active firmware does not implement the capability protocol.

The browser consumes the reserved `0x1c`, `0x1d`, `0x06`, and `0x15` protocol controls rather than rendering them as terminal characters. Hovering the disabled control is passive and only shows the current `title` text; it does not transmit a probe byte. When a NAK changes the capability state, the terminal receives a readable system message instead of an unprintable control glyph.

Once the browser has seen either ACK or NAK, it rechecks capability every two seconds. Running Doom can be captured from the next completed `DG_DrawFrame()`; the I2CDriver GUI can be captured from its current software framebuffer. When Doom exits with Ctrl-X, or the I2CDriver GUI exits normally, the last displayed source frame and palette are copied once into a retained cache in the reserved video SDRAM area. The monitor then serves that retained frame, so Screen snip remains available after returning to the `>` prompt. The resident monitor HDMI test pattern is cached after a successful presentation as well. There is no per-frame cache copy during normal Doom gameplay.

The current UART transfer protocol is:

```text
H3SNIP1 <source-width> <source-height> 1024 600 IDX8 256 <pixel-bytes>\r\n
<256 raw RGB332 palette bytes><source-width * source-height raw index bytes>
```

Supported source sizes are 320x200 and 400x240. At 115200 baud, a 400x240 capture transfers about 96 KiB of binary data, so Doom or the GUI pauses briefly while the UART transfer completes. No screenshot pixels are uploaded to a server.

The retained cache begins at offset `0x00048000` inside the existing reserved video SDRAM region. It stores a committed header, 256-byte RGB332 palette, and up to 96,000 source pixels. A magic value and inverse-magic commit pair prevent the monitor from treating a partially written cache as valid.

## Default UART settings

The initial default is 115200 8-N-1, no flow control, with CR+LF appended to commands. All settings are selectable in the UI and persisted in `localStorage`.

If the Hazard3-Doom monitor expects a different line ending, select LF, CR, or None before sending commands.

## Browser notes

Web Serial is not implemented in every browser. The app checks for `navigator.serial` and displays an error if the API is unavailable.

`navigator.serial.getPorts()` returns ports for which this site already has permission; it is not an unrestricted enumeration of every Windows COM port. Use **Connect** to open the browser picker and grant/select another serial port. The Web Serial API exposes USB VID/PID information to the page but does not provide the Windows `COMx` name, so the authorized-port selector labels ports by position and VID/PID. Only one port is opened by this UART terminal at a time.

Device Tool pages from the same browser origin coordinate UART ownership with `BroadcastChannel` and an exclusive Web Lock. A second same-origin page is warned when another page owns the UART and is prevented from opening it concurrently. If the port is instead owned by another origin or application, such as another Device Tool URL, PuTTY, or another serial terminal, the browser does not expose the owner; the page reports the `port.open()` failure and suggests checking for another tab or application.

Useful references:

- https://developer.mozilla.org/en-US/docs/Web/API/Web_Serial_API
- https://developer.chrome.com/docs/capabilities/serial
- https://googlechromelabs.github.io/serial-terminal/
- https://github.com/xtermjs/xterm.js/

## Suggested next Hazard3-Doom additions

The terminal transport is intentionally generic. Project-specific features can be layered on top without changing the serial transport, for example:

1. Parse monitor status into cards instead of only showing text.
2. Add SD status/load controls when the exact resident-monitor commands are finalized.
3. Add SAO probe/read/write forms with validated I2C address/register fields.
4. Add a board-health summary that combines monitor status with the new JTAG identification result.
5. Add command profiles for different Hazard3-Doom monitor revisions.
6. Add optional ANSI terminal emulation with xterm.js if the resident monitor begins using cursor-control sequences.

## Retro terminal appearance

The UART console uses a local-only classic terminal font stack and CRT-style green
phosphor treatment. No web font is downloaded. If an IBM/VGA or VT220-style font
is already installed locally it is preferred; otherwise the page falls back to
Lucida Console / Courier New / monospace.

## ULX4M and ULX5M-GS USB DFU detection

The separate **FPGA USB DFU** panel provides read-only detection for ULX4M-LD,
ULX4M-LS and ULX5M-GS. Select the board, enter the installed bootloader's DFU
mode, then click **Connect and probe USB DFU**. Both board families use
`1d50:614b`; the browser checks the DFU-mode interface and product descriptor,
but these descriptors alone do not establish hardware identity.

For ULX4M, ordinary DFU exposes alternate 0 for the user image. The probe
rejects the bootloader-upgrade alternate 5. For ULX5M-GS, the existing read-only
vendor status request distinguishes the golden FWTN primary from the opt-in
FWTF secondary writer. An unrecognized response or product descriptor is not
treated as successful identification.

The browser does not send DFU downloads, erase commands, detach requests or
reconfiguration commands. Use the established native programming tools and
board-specific documentation for image installation. The existing ULX3S
WebUSB JTAG flasher and UART uploaders are unchanged.

Run the offline descriptor, profile and mocked USB transaction tests with the same local HTTP server
used for the Device Tool (see Run locally). Open
`http://localhost:8000/tests/test-dfu-probe.html` in Chrome or Edge (adjust
the port if needed). The expected summary is `22 passed, 0 failed`.
No USB device, Node.js, npm or additional test packages are required.
Cancelling the chooser reports USB selection cancelled and restores the controls;
errors after selection remain diagnostics.

Physical qualification (2026-12-30, D7, native Ubuntu, Chrome
159.0.8154.112, ULX5M-GS V005, tested commit `4d5a268`): runtime revision
0100 rejected; BTN2 cold boot revision 0002 detected as FWTF via vendor IN;
ULX4M selection rejected the ULX5M; chooser cancellation restored controls.
Normal power cycle restored revision 0100 (final walking LEDs not confirmed).
No flash writes, FPGA programming or USB permission changes were performed.
Physical ULX4M, FWTN, Windows USB and ULX3S JTAG/UART transfers remain untested
in this session; Windows and Linux UI checks are not transfer qualification.

## FPGA web flasher

The page now includes a collapsible **FPGA web flasher** in the Serial connection panel. It is independent of the Hazard3 UART terminal: the UART continues to use Web Serial and the external USB-to-UART adapter, while FPGA programming uses WebUSB and the ULX3S `US1` FT231X interface.

The first implementation deliberately programs **ECP5 SRAM only**. The programmed image runs immediately but is lost when the board loses power. It does not erase or rewrite the ULX3S SPI configuration flash.

### Programming flow

1. Serve the page from HTTPS or `localhost` in current Chrome/Edge.
2. Expand **FPGA web flasher**.
3. Select a local Hazard3-Doom `.bit` or `.svf` file, or retrieve a remote `.bit` image using the image source controls.
4. Click **Connect ULX3S USB** and select the FTDI/ULX3S device attached to `US1`.
5. Click **Probe JTAG**. The page recognizes these ECP5 IDCODEs:
   - `0x21111043` - LFE5U-12F
   - `0x41111043` - LFE5U-25F
   - `0x41112043` - LFE5U-45F
   - `0x41113043` - LFE5U-85F
6. Click **Program FPGA SRAM**.

For `.bit` files, the browser extracts the ECP5 IDCODE from the bitstream and converts the image to the same SRAM-programming SVF sequence produced by Project Trellis `tools/bit_to_svf.py`. The programming button probes IDCODE again immediately before programming. If the image target does not match the attached FPGA, the browser refuses to continue. Normal SVF `TDO`/`MASK` comparisons are also enforced while the programming stream executes.

### Guided tutorial

The FPGA web flasher has a **Tutorial mode** checkbox, enabled by default. The instruction bubble highlights the next relevant control and advances as USB connects, JTAG identifies the FPGA, an image is selected and loaded, and programming completes. The guidance adapts to local files, GitHub images, custom URLs, shareable links, and target mismatches. It does not initiate any operation or change programming permissions.

Uncheck **Tutorial mode** to hide the instructions and highlighting. The preference is saved in browser local storage when available; recheck it at any time to resume guidance from the current device and image state. **Restart tutorial** re-enables guidance without disconnecting USB, discarding the image, or starting a programming operation. Completed prerequisites remain satisfied.

The programming checklist reports USB, FPGA identification, image loading, target compatibility, and programming stream completion even when tutorial mode is disabled. During programming, elapsed time and an approximate remaining time are updated as SVF commands complete. The estimate is based on stream progress and may vary with command complexity. Completion reports the filename and elapsed time, not whether Doom has booted.

### Remote FPGA images and shareable links

Select **Pre-built image from GitHub**, enter a branch, tag or commit (default `main`), and click **List images**. Select an ULX3S bitstream from `bin/INVENTORY.sha256`, then click **Retrieve and validate image**. The browser resolves the ref to a commit and verifies the downloaded bitstream SHA-256 against the inventory from that same commit. This detects mismatches, not independent publisher authenticity. The test GitHub Pages hostname uses `gojimmypi-test/Hazard3-Doom`; other hosts default to `ulx3s/Hazard3-Doom`.

Select **Custom HTTPS URL** to retrieve a `.bit` file from a public server that permits browser cross-origin requests (CORS). GitHub `blob` links are converted to raw content URLs; use a raw URL for branch names containing slashes. Custom URLs do not have inventory checksum verification. Remote SVF is intentionally unsupported because arbitrary SVF commands can write persistent configuration; local SVF remains available for trusted files.

**Copy image link** copies the selected pre-built image and its resolved commit. A link opens the FPGA panel and selects the requested inventory entry without downloading or programming the bitstream. For example:

- `https://ulx3s.github.io/Hazard3-Doom/?fpga=ulx3s_85f`
- `https://ulx3s.github.io/Hazard3-Doom/?fpga=ulx3s_85f&ref=v0.2.0` (if that tag contains the image and inventory)

Click **Retrieve and validate image**, then connect and explicitly click **Program FPGA SRAM**. Links never connect to USB or program automatically. Public GitHub API rate limits and remote network failures are reported in the flasher log. Local file selection does not require network access.

The implementation uses the ULX3S FT231X synchronous bit-bang JTAG mapping used by `fujprog`:

```text
TCK  0x20
TMS  0x40
TDI  0x80
TDO  0x08
```

The WebUSB FTDI transport uses 1 Mbaud synchronous bit-bang mode and a 1 ms latency timer. Each JTAG clock is emitted as TCK-low followed by TCK-high, with TDO samples returned by the synchronous FTDI read path.

### `.bit` and SVF input

The normal path is now to select the built Hazard3-Doom `.bit` file directly. The browser implements the Project Trellis `tools/bit_to_svf.py` conversion internally, including IDCODE extraction, bit reversal, ECP5 configuration setup, status checks, and the 8000-bit maximum SDR chunks.

Pre-generated SVF remains supported for testing and interoperability. Project Trellis can generate the same stream explicitly:

```bash
python3 /path/to/prjtrellis/tools/bit_to_svf.py \
    bin/fpga_ulx3s-121.bit \
    bin/fpga_ulx3s-121.svf
```

Use the exact bitstream that was built for the board being programmed. The browser reads the ECP5 target ID from the bitstream itself and still verifies the physical JTAG ID immediately before programming; it does not guess the FPGA variant from the filename.

### WebUSB / driver notes

WebUSB and Web Serial are separate browser APIs. The existing UART console can remain connected to the external USB-to-UART adapter while the flasher uses ULX3S `US1`.

Close `fujprog`, OpenOCD, `openFPGALoader`, or any other program that owns the ULX3S FTDI interface before connecting the browser. The FPGA status box detects Windows, Linux, or macOS and shows the host next to **Docs**. The Docs link is adjusted to the matching host setup section when the operating system is recognized.

The required USB setup differs by host. Windows direct WebUSB access requires the ULX3S FT231X interface to use the WinUSB driver rather than the normal FTDI VCP/D2XX driver. Linux may require a udev permission rule and, when the interface is owned by `ftdi_sio`, unbinding only the ULX3S FT231X interface. macOS does not use Zadig/WinUSB or Linux udev rules; close other serial/JTAG applications that own the FT231X and reconnect the board in a current Chromium-based browser.

The flasher log also uses the detected host to provide targeted guidance for common access and interface-claim failures.

The flasher log has its own vertical scrollbar, can be resized vertically, and normally follows new messages. Uncheck **Auto-scroll** to inspect earlier output without being pulled back to the newest line. **Copy log** copies the complete current flasher log to the clipboard, and **Clear log** removes the displayed flasher history without interrupting an active programming operation.

### Supported SVF subset

The parser implements the subset used by the normal ECP5 SRAM-programming stream:

- `SIR`, `SDR` with `TDI`, optional `TDO`, `MASK`, and all-ones `SMASK`
- `STATE`
- `RUNTEST` with `TCK` and/or `SEC`, plus optional `ENDSTATE`
- `ENDIR` (`IRPAUSE` or `IDLE`)
- `ENDDR` (`DRPAUSE` or `IDLE`)
- zero-length `HIR`, `HDR`, `TIR`, and `TDR`
- `FREQUENCY` as a hint (ignored because the FT231X rate is fixed by the browser transport)
- non-driving `TRST OFF`, `TRST Z`, and `TRST ABSENT`

Unsupported commands stop programming with an explicit error instead of being silently ignored.

### Why persistent SPI flash is not enabled yet

A browser write to configuration flash is persistent and therefore has a larger failure cost than loading FPGA SRAM. The UI intentionally stops at temporary SRAM programming until the WebUSB/JTAG path has been exercised on both the ULX3S 12F and 85F boards. After that validation, persistent flash can be added as a second, separately confirmed workflow rather than overloading the safe temporary-program button.

Implementation references:

- ULX3S manual/programming documentation: https://github.com/emard/ulx3s/blob/master/doc/MANUAL.md
- fujprog FT231X/JTAG implementation: https://github.com/kost/fujprog
- Project Trellis: https://github.com/YosysHQ/prjtrellis
- FTDI synchronous bit-bang behavior: https://www.ftdichip.com/Support/Knowledgebase/synchronousbitbangmode.htm
- WebUSB API: https://developer.mozilla.org/en-US/docs/Web/API/WebUSB_API
