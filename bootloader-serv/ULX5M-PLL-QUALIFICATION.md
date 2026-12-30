# ULX5M-GS 48 MHz USB PLL candidate qualification

The SERV primary, USB runtime secondary, maintenance and startup diagnostic
use the same explicit CC_PLL_ADV. Both banks must be
`01cb01106400640408206082` (nominal 1536 MHz DCO, nominal 48 MHz CLK0).
Do not revert to automatic CC_PLL: the earlier tool selected 47.5 MHz.
The old explicit 1920 MHz DCO configuration is not accepted by the qualifier.

The complete 96-bit field map, values, and reasons are documented beside
`CC_PLL_ADV` in `rtl/sysmgr_gatemate.v`. The mapping and divider selection
follow [nextpnr ff473630's GateMate packer](https://github.com/YosysHQ/nextpnr/blob/ff473630/himbaechel/uarch/gatemate/pack_clocking.cc)
and its [PLL search](https://github.com/YosysHQ/nextpnr/blob/ff473630/himbaechel/uarch/gatemate/pll.cc).
In particular, the packer interprets bit 87 (`PDIV0_MUX=1`) as the divided
output path; do not substitute the bare PLL core diagram's mux polarity.
The revised parameters change reference/PFD frequency from 5 to 1 MHz,
DCO from 1920 to 1536 MHz and output division from 40 to 32. The nominal
output stays 48 MHz. All non-divider settings are carried over unchanged,
not independently optimized for this board.

## Evidence and limitations

The December 18/19 V005 startup diagnostic investigation observed a loss of
raw PLL lock and the PLL clock for approximately 100 us with the old
1920 MHz DCO configuration, while the reference clock continued and
configuration reset and external reset were stable. The revised candidate
was monitored in SRAM for 60.013 s; no lock loss or bootloader reset was
observed during the 55.408 s after acquisition. This is preliminary
single-board evidence, not a comparative reliability qualification.

The same revised diagnostic was verified in primary flash, but its first
autonomous cold boot failed. Delayed external reset recovered startup.
That failure predates the production pair below. The effect of POR
on other hardware remains unresolved.

## Production acceptance (2026-12-24)

One ULX5M-GS V005 with JP1 closed ran the [production pair now packaged under the canonical filenames](https://github.com/gojimmypi-test/Hazard3-Doom/blob/3c306c49f7a10452d6f329e184dbd6d33aa0008f/bin/ulx5m-gs/91444761/README.md)
from source `914447610b705d12c2132ba6f2cfd25785708761`. The earlier
primary diagnostic measured 47.999861 +/- 0.002401 MHz from the divided
clock and maintained lock for 1802.017 seconds after acquisition.
This measurement applies to the diagnostic only. The runtime clock was
not measured independently.

- In SRAM, maintenance and runtime each passed 20 USB bus resets and
  10,000 read-only transfers. The exact production primary passed BTN2
  admission and DFU retention. USB bus resets do not reload the FPGA.
- Two matching 4 MiB backups preceded installation. Primary writes were
  confined to `0x000000-0x07FFFF`, secondary writes to `0x201000-0x254FFF`.
  Independent whole-chip reads matched the predicted bytes, including
  erased padding and every protected byte. Full-chip hashes below include
  board-specific preserved contents.
- With SW1 OFF/OFF and JTAG disconnected, BTN2 boot before and after the
  secondary update returned revision 0002 in dfuIDLE at 4 and 16 seconds
  without a host claim.
- All [13 unassisted cold starts](https://github.com/gojimmypi-test/Hazard3-Doom/blob/3c306c49f7a10452d6f329e184dbd6d33aa0008f/bin/ulx5m-gs/91444761/cold-starts.csv)
  enumerated primary 0002 then runtime 0100 with walking LEDs. Linux
  identified the runtime 14.024 to 14.035 seconds after the primary.
  Disconnect intervals measure USB events, not supply discharge. Direct
  descriptor and appIDLE checks passed on the first nine starts. The
  other four have enumeration and LED evidence only.

| Full-chip readback | SHA256 |
| --- | --- |
| Original | `9f062b5495833aea3bf0f0c5d4c439f0e2eacb5a23171b21d955b6834cf5bd3a` |
| After primary | `4bd2c88b3372cf87d7d54d247aeff2e0962080600bdd526f4253bd878469a597` |
| After runtime | `593758ee709d17417ab9eeb33d7d4abd43d4de39fec9769c7893b3c9af6be4a7` |

### Warm-reset limitation

The first manual RST_N attempt enumerated the primary twice, 1.281 seconds
apart, before runtime returned. There was no reset trace for that attempt.
The cause is unknown. On the instrumented repeat, one primary and one
runtime enumerated. Runtime descriptors, appIDLE and walking LEDs passed.
At 31,250 samples/s, A9 stayed below 0.45 V for 584.768 ms, followed by
about 14 ms of release chatter. The 0.9 V analysis level was crossed three
times in each direction. These are analysis levels, not FPGA trip points.
The repeat demonstrates functional recovery. A clean electrical release
and the broader 20 cold / 20 warm screen remain unverified.

## Offline acceptance

Use the existing pinned GateMate toolchain and seed 160. Require
the exact configuration guard, successful routing at the unchanged 25/48 MHz
constraints, source fingerprints, pack/command-ROM consistency and final
image qualification for the four selected USB-bearing build profiles:
runtime-capable primary, USB runtime secondary, SRAM-only maintenance and
startup diagnostic. Do not relax timing or bypass a failed check. The native LED-only secondary has no PLL.
The SERV regression workflow runs these profile builds without programming.

## Broader hardware screening targets

After reliable autonomous startup is established, test the exact identified
source revision, tool versions, build receipt and bitstream hashes.
Use a direct USB cable, no inline breakout/hub, and corrected native
session claiming (PR #29). Keep the POR investigation independent.

- Measure reference/2 (12.5 MHz) and PLL/2 (24 MHz) on the existing PR #30
  startup diagnostic witnesses (header pins 11 and 13). Verify carrier
  routing and bank voltage before passive probing. Calculate actual USB
  frequency from the divided output; include instrument timebase uncertainty.
  Full-speed USB nominal 48 MHz target: 47.88 to 48.12 MHz (+/-0.25%).
  Frequency alone does not establish USB signaling or jitter compliance.
- Monitor raw lock, configuration reset and bootloader reset for at least
  30 minutes after acquisition; no unexpected lock losses or resets.
  Use status-only long captures and short high-rate clock captures.
- Initial screen: 20 consecutive unassisted cold starts and 20 warm resets.
  Record acquisition and startup outcomes; distinguish inability to configure
  from post-configuration PLL loss.
- At least 10,000 control transfers on a direct connection, zero unexpected
  errors, retries or disconnects; stop and preserve evidence at first fault.
- Repeated read-only flash comparisons with identical hashes while monitoring
  lock; programming only with separate explicit authorization and verified
  backups, protected regions and complete postwrite readback.
- Ten BTN2 DFU entries and ten runtime-to-DFU returns/claims and secondary
  handoffs; verify the actual runtime USB clock too, not just walking LEDs.
- Preserve raw results, failures and exact artifacts. These counts are initial
  screening targets, not population reliability or USB certification.

No production bitstream replacement, flash programming, POR modification or
additional hardware testing is authorized by this record.
