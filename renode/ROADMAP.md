# Roadmap and acceptance criteria

Status labels refer to validation, not just whether files exist.

| Milestone | Goal | Acceptance criterion | Status |
| --- | --- | --- | --- |
| M1 | Minimal CPU execution | CPU probe passes in installed Renode | PASS (local) |
| M2 | CPU compatibility | Compare ISA, CSRs, traps and counters with pinned RTL and board | Partial probe PASS; board comparison pending |
| M3 | GPIO | Word masking, reset and eight LEDs pass Robot tests | PASS (local) |
| M4 | Existing blinky | Run unchanged hardware-tested ELF and compare patterns | Pending |
| M5 | Existing secure gate | Valid and tampered fixtures reach distinct expected code paths | Pending |
| M6 | CI | Pin Renode; record toolchain; reproduce local passes headlessly | PASS (hosted 2026-12-04) |
| M7 | Timer and UART | Match documented registers and test interrupts and timer behavior | Pending |
| M8 | Boot monitor | Existing monitor runs; UART/H3IMG tests | Pending |
| M9 | Full wolfBoot | Real bootloader, authentication and configured update policy | Pending |
| M10 | Ghidra debugging | Reproducible remote debugger walkthrough | Pending |
| M11 | Virtual Doom | SD/IWAD, framebuffer, input and startup regression | Pending |
| M12 | RTL co-simulation | Investigate Hazard3 Verilator bus adapter and reference tests | Pending |
| M13 | GDB debugging | Attach, step, break, inspect results and verify cleanup | Next; see GDB-HANDOFF.md |

## Design boundaries

Keep generic CPU extensions separate from Hazard3-Doom board models. Use
project-pinned RTL and hardware observations as the reference; the public
main-branch docs are only the initial source of configuration. Do not modify
existing firmware to conceal simulation incompatibilities. A separately
labeled simulator-specific fixture is acceptable when needed.

Future board profiles should share CPU and peripherals and differ in RAM
size, aliasing, peripherals and board wiring where appropriate. Add the
uncached alias using the same backing memory, not a second unrelated RAM.

The secure-gate example is not equivalent to a complete wolfBoot bootloader.
Verify control flow, not merely an LED pattern: the standalone GPIO probe
also writes 0xA5. Test valid, invalid and corrupted images against the actual
verification code before making any security assertions.

## Security considerations

Direct ELF loading bypasses boot authentication. Monitor and GDB access can
inspect/modify simulated state. Snapshots, traces, RAM exports and decrypted
firmware may contain sensitive material. Use public educational keys and
fixtures only, keep sensitive outputs out of Git and CI artifacts, and
clearly label any future export or inspection features. Do not equate
functional simulation with hardware root-of-trust assurance, physical
fault-injection resistance or side-channel analysis.

Before upstream contribution, review the license boundary for this new
component with maintainers and update root LICENSING.md as appropriate.
The scaffold is project-authored; no third-party code is bundled. Renode
remains an external dependency. No new separate license is asserted here.
