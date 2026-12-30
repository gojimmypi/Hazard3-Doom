# ULX5M-GS V005 standalone BRAM screen

This GateMate CCGM1A1 diagnostic tests all 64 20-Kbit halves without CPU,
firmware, PLL, USB logic or an SPI controller. A 25 MHz oscillator drives
the test. Each 4096 x 5 memory starts with a distinct address-dependent
pattern. The design reads every word, writes the same pattern and reads
it back, then writes and reads its complement. The writes affect only
volatile FPGA memory. This is a functional screen of one build and board.
A failing half may reflect routing or logic. A pass does not qualify other
memory modes, clock frequencies, retention or every coupling fault.

## Build and simulation

From this directory in a clean checkout use Bash, Python 3.10+, Icarus
Verilog and OSS CAD Suite (tested with 2026-12-05 on Linux).

    bash test.sh
    bash build.sh

Simulation checks 786496 samples and an injected error. The build checks
the reserved pad, timing, command CRCs and the unique 2560-byte signature
of each logical bank in the routed and unpacked configuration. Use only
a successful build. Keep screen.bit and mapping.csv together with their
SHA256 hashes. Never reuse a mapping from another build.

## Bench procedure

Follow the [hardware preflight](../../docs/hardware/ulx5m/hardware-test-preflight.rst) and
[POR_EN reservation](../../bootloader-serv/ULX5M-POR-PIN-SAFETY.md).
Power everything down before wiring. Keep IO_WA_A3 / U1 unused. Use
1.8 V JTAG; keep Tigard VTGT disconnected as specified in the hardware
preflight. Connect Logic Pro 16 D0-D5
to carrier pins 11,13,15,16,18,22 respectively, grounds to 14 and 34.
Check plug orientation. Use SW1 ON/ON with JP1 closed and BTN2 released. Power the
board before the adapter. Arm digital capture at 250 MS/s, 1.8 V before
configuration. Use only a guarded volatile JTAG transfer verifying
TAP 0x20000001 and IR capture in the same session. Never write flash.
Stop on any initialization or transfer error. Capture through at least
0.6 seconds after configuration. Export digital binary v0 channels into
a fresh directory as digital_0.bin through digital_5.bin.

    python3 decode.py CAPTURE_DIRECTORY mapping.csv

D5 strobes D0-D4 (least significant bit first in the parallel word).
A counting preamble 0..31 and trailer 31..0 bracket three passes in
address order, banks 0..63 per address. Each sample takes 16 clocks.
The silent interval between scans adds 4096 write slots. The decoder
rejects invalid framing, unstable data or a malformed map. Use only a
capture with all six channels initially low and no unrelated edges.

summary.csv lists failing word counts for each packed half. errors.csv
lists decimal addresses, expected, observed and XOR for phases 0 (initial),
1 (rewrite) and 2 (complement). Half 0/1 selects the first/second five
bytes in each ten-byte group of a packed BRAM initializer. Require exit
status zero and 64 passing halves. On a nonzero exit inspect the message
before interpreting any results. Keep raw traces for independent review.

### Guarded JTAG loading

Run the following commands from the repository root. On WSL1 use the
Windows executable; native Linux USB access is not available in WSL1.
On native Linux use the OpenOCD executable and scripts from OSS CAD Suite.
The Windows build tested below was xPack 0.12.0+dev-02228-ge5888bda3-dirty.

The standalone `openocd/ulx5m-sram.cfg` used in the qualification is
separate programmer maintenance work (see [PR 25](https://github.com/gojimmypi-test/Hazard3-Doom/pull/25));
do not assume it is present in a clean checkout. The following inline
procedure does not require that file. It requires compatible Tigard and
GateMate scripts. For Windows, copy the two scripts from the Linux OSS
CAD Suite 2026-12-05 installation into the corresponding repository paths
if they are not already present. Do not overwrite differing tracked files
without review. The tested source files were:

    interface/ftdi/tigard.cfg
    fpga/gatemate.cfg

Their SHA256 hashes, respectively, were:

    d463833c32a5abb7545d7c645ad6110a63366809f0f7960a63f0be9dcc587b73
    e5cc69d547722b17a831a4249af2eed529f5800e51cc626ca39eb1e7efb74cce

The GateMate script must declare gatemate.tap with IR length 6 and
expected ID 0x20000001, and gatemate.pld. Verify the script provenance and
hardware preflight before proceeding. Choose one environment:

```bash
# WSL1 (Windows executable and repository-local scripts)
OCD=./bin/openocd.exe
SCRIPTS=openocd

# Native Linux alternative (OSS CAD Suite on PATH)
# OCD=openocd
# SCRIPTS="$HOME/.local/oss-cad-suite/2026-12-05/oss-cad-suite/share/openocd/scripts"
```

Detection only (no load):

```bash
"$OCD" -s "$SCRIPTS" -f interface/ftdi/tigard.cfg \
    -f fpga/gatemate.cfg \
    -c 'set ::jtag_ok 0; jtag configure gatemate.tap -event setup {set ::jtag_ok 1}; adapter speed 1000; init; if {!$::jtag_ok} {error "JTAG setup failed"}; echo "PASS: JTAG setup guard"; shutdown'
```

Require the expected TAP ID and PASS message with no scan or IR capture
errors. The setup event is the guard for successful chain validation;
this is not an independent measurement of IR capture. The guard success
path was tested on Windows; the failure path and native Linux variant
were not qualified in this run. Stop if the executable or scripts do not
support this procedure. Do not bypass the guard.

Select the exact bitstream from the successful build and retain its map:

```bash
BIT=diagnostics/ulx5m-bram/readonly-build/screen.bit
# For the writable screen instead:
# BIT=diagnostics/ulx5m-bram/screen.bit
sha256sum "$BIT"
```

Arm Saleae before executing the load. Use a timed capture of at least
10 seconds initially, with only digital D0-D5 enabled. Increase the
capture duration if configuration takes longer; retain at least 0.6 s
after configuration. The diagnostic strobe sequence lasts about 509 ms.

```bash
"$OCD" -s "$SCRIPTS" -f interface/ftdi/tigard.cfg \
    -f fpga/gatemate.cfg -c "set SRAM_BITSTREAM $BIT" \
    -c 'set ::jtag_ok 0; jtag configure gatemate.tap -event setup {set ::jtag_ok 1}; adapter speed 1000; init; if {!$::jtag_ok} {error "JTAG setup failed"}; echo "PASS: JTAG setup guard"; pld load gatemate.pld $SRAM_BITSTREAM; echo "SRAM load command completed"; shutdown'
```

The inline load is equivalent in intent to the tested standalone script,
but has not itself been bench-tested. Require both PASS and completion
messages and no errors; a completed load is not proof of correct BRAM
operation. No SPI flash operations are permitted.

### Capture export and troubleshooting

Save the complete .sal session and original export. Zoom in on D5 and
place timing markers in the quiet low intervals immediately before the
preamble and after the trailer. Export Raw Data using Timing Markers,
T0 to T1, digital binary v0, channels D0-D5 only, into a new directory.
All six channels must be low at the export start. Do not reuse the
historical absolute timestamps for a new acquisition.

Both variants require exactly 1572992 D5 transitions and a D5 binary
file size of 12583980 bytes (44-byte header plus 8 bytes per transition).
A `ValueError: bad size` may indicate extra configuration edges or an
invalid export. Check the exact file size and re-export the complete
framed sequence, excluding unrelated activity. Do not remove edges
inside the diagnostic or relax the decoder. A nonzero decoder status
before comparison is an invalid capture, not evidence of a BRAM fault.

### Restore normal operation

After preserving the evidence, remove all power including USB, allow
rails to discharge and disconnect debug equipment according to the
hardware preflight. Set SW1 OFF/OFF, leave JP1 closed and BTN2 released,
then power up normally. For the qualified production image, verify the
expected walking LEDs, USB VID:PID 1d50:614b, revision 0100 and runtime
DFU GETSTATE [0] using the existing host procedure. On WSL1 use Windows
Python/USB tools rather than native Linux USB. If normal boot fails,
record the observations and stop; do not erase or reprogram flash as
part of this diagnostic. Restoration was not verified in this record.

## Read-only control

The alternative screen_readonly.v uses the same clock, address traversal,
patterns, mux pipeline and strobe framing, but explicitly requests block
RAM and never writes memory after configuration. All three scans expect
initial contents; the silent intervals are traversals rather than writes.

    bash test-readonly.sh
    bash build-readonly.sh

The read-only build writes to readonly-build/ and refuses to reuse an
existing output directory. Preserve its bitstream and mapping together.
Use the same SRAM-only bench procedure above, substituting the read-only
bitstream and its own mapping. Never program either diagnostic into flash.

    python3 decode_readonly.py CAPTURE_DIRECTORY readonly-build/mapping.csv

The read-only decoder creates readonly-errors.csv and readonly-summary.csv
in a fresh capture directory; the errors0 through errors2 columns count
mismatched words, not successful reads.

## Historical findings and production status

The original read/write screen at commit be941ab537d81a3df44997a4c2b49c580f0c317a
passed simulation and packed initialization checks. On one V005 board,
only 2 of 64 halves passed all phases, 60 passed both write/read phases,
and 57 showed initial errors at address 4095. These are diagnostic
observations, not proof of a silicon defect.

The subsequent read-only 20K control showed that initialized read-only
memory could operate correctly on that board. The production bootloader
investigation adopted a ROM-to-RAM startup workaround rather than relying
on configuration-time initialization of writable RAM. See the merged
[ROM convergence work (PR 35)](https://github.com/gojimmypi-test/Hazard3-Doom/pull/35),
[production qualification (PR 34)](https://github.com/gojimmypi-test/Hazard3-Doom/pull/34)
and [packaging milestone (PR 42)](https://github.com/gojimmypi-test/Hazard3-Doom/pull/42).
The bootloader workaround does not establish the cause of the original
screen failures. The two screen variants differ in both RAM inference
attribute and write-port presence; they do not isolate those variables.
Neither screen qualifies every memory mode or board. The fresh read-only
qualification is recorded below; the writable screen was not retested.


## Physical read-only qualification - 2026-12-30

PASS on one ULX5M-GS V005 board. JP1 closed, SW1 ON/ON, BTN2 released.
Tigard at 1.8 V and 1000 kHz, Windows xPack OpenOCD
0.12.0+dev-02228-ge5888bda3-dirty (2025-10-04), invoked from WSL1.
The same-session JTAG setup guard passed and the volatile SRAM load
completed. No SPI flash writes were performed. The local OpenOCD
configuration is separate programmer maintenance work, not included
in this diagnostic PR. Its failure path was not exercised here.

The read-only build used OSS CAD Suite 2026-12-05, seed 161, router2,
and placer heap beta 0.6. Simulation, packed initialization verification
and POR pin reservation checks passed.

Saleae Logic Pro 16 captured D0-D5 at 250 MS/s with a 1.8 V digital
threshold. Save the original session, then use Export Raw Data, Time
Range: Timing Markers, Export Start: T0, Export End: T1, Binary format,
and select only digital channels 0-5. Place T0 in the quiet low interval
before the diagnostic and T1 after its trailer. Export into a fresh
capture directory. All six channels must initially be low.

For Session 93.sal, the first diagnostic rising edge was 8.326233316 s
and the last falling edge was 8.834835100 s. The full export contained
six earlier configuration transitions on D5; the strict decoder rejected
it with bad size. The timing-marker export contained exactly 1572992
D5 transitions (12583980 bytes). No decoder changes were made.

The unmodified decoder passed pulse width, spacing, data stability,
framing, mapping and memory contents. Observed normal strobe width and
period were 160 ns and 640 ns respectively.

    64 passing halves, 0 suspect
    Decoder exit status: 0

All 64 halves, 4096 addresses per half, and three scans passed:
786432 word comparisons, 3932160 bit comparisons, zero mismatches.
There were 786496 samples including framing. The errors CSV contained
only its header. This establishes correct initialized read-only BRAM
operation for this build and board, not resolution of the writable
initialization anomaly.

See [qualification evidence](evidence/2026-12-30-readonly/README.md)
for artifact and capture hashes. Raw captures remain outside Git.
Normal SPI boot restoration has not yet been verified in this record.
