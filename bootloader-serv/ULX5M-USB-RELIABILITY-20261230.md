# Native Linux USB qualification results: 2026-12-30

Scope: read-only functional qualification of one ULX5M-GS V005 board.
The operator approved reducing the original 50 supervised transitions to ten
consecutive transitions after reviewing the completed stress tests. This is not
statistical production reliability qualification. No firmware or test logic changed.

## Configuration and identity

* Host: desktop-7060, Ubuntu 26.04.1, kernel 7.0.0-48-generic, x86_64.
* PyUSB 1.2.1-2; libusb 2:1.0.29-2build1.
* Host commit: `0543e2397f8ff1f6a6793229ee87b5f01bbbe942`.
* Merged same-session claim fix ancestry checked by operator.
* Waveshare CM5 Mini Base Board; SW1 OFF/OFF, JP1 closed, BTN2 released.
* Direct USB attested; port 1-1, VID:PID 1d50:614b; Saleae disconnected.
* Cable identity and explicit confirmation of other disconnected accessories
  were not recorded in the supplied results; retain these as setup limitations.
* Firmware identities and independent full-flash hash: [operator evidence](usb-qualification-20261230/evidence.json).
* Physical 4194304-byte readback matched the independently retained expected
  image byte-for-byte before stress. No flash writes during qualification.

## Results

| Check | Observed result |
| --- | --- |
| Cold startup | 11 consecutive walking-LED/runtime boots (operator attestation) |
| Runtime revision 0100 | 3600.0 s; 35648 GETSTATE; PASS |
| Primary revision 0002 | 3600.0 s; 35617 GETSTATE; PASS |
| Primary flash samples | 100 aligned 32-byte comparisons; PASS |
| Supervised cold runtime-to-primary transitions | 10/10 PASS; two successful claim checks per cycle |

Both stress runs reported evidence SHA256
`cde0bb4abf6761f6a8c4a41824a0f5f40b1f6f83c22df4cf50b3c78f34dbbfd9`.
Total successful GETSTATE requests: 71265. No reported transfer failures.
The commanded handoff after runtime stress rediscovered primary in 0.603 s;
revision 0002 remained after the 20-second wait. An initial primary stress
launch stopped before USB access because the evidence directory variable was
unset; the corrected launch passed. The first handoff log could not be saved
by tee for the same reason; its console output was supplied separately.

The [target kernel excerpt](usb-qualification-20261230/kernel-usb-1-1.log)
contains eleven primary/runtime startup pairs, the commanded handoff at
16:37:33-34, and ten primary/runtime/primary transition triples from
17:41:23 through 17:49:47 (host local time). No target USB error or reset
messages were found in this interval. Disconnects match the observed boot
and handoff sequence. Unrelated kernel messages are excluded. The raw log,
full flash reference and original console logs should be retained locally.
The excerpt ends after transition ten; no result is claimed for transition eleven.

## Disposition

The measured host stress and ten supervised transitions passed the revised
functional scope. Independent PLL frequency/lock, electrical reset behavior,
programming and recovery were not qualified by this run. No usbmon capture was
provided. This record summarizes operator output, not a new hardware test.
