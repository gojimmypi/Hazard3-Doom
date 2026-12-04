# Renode validation records

## WSL baseline - 2026-12-04

The local installation and original three-case Robot suite were exercised
on the following environment:

| Component | Version |
| --- | --- |
| WSL Ubuntu | 22.04.5 LTS, x86-64 |
| Renode | 1.17.1+20261123gite91f8232b |
| .NET SDK / runtime | 10.0.115 / 10.0.15 |
| RISC-V GCC | 12.2.0 (g2ee5e430018) |
| GNU assembler | 2.40.0 |
| Python / Robot Framework | 3.10.12 / 6.1 |
| OpenSSL Ubuntu packages | 3.0.2-0ubuntu1.31 |

- Host SHA-256 and Ed25519 sign/verify: PASS.
- Mi-V reference platform: three raw instructions executed; T0=42, T1=43,
  PC remained at `0x80000008` during three self-branch steps.
- CPU probe: ELF entry `0x20400000`, 240 bytes loaded, 128 steps,
  result `0x600d600d`; guest `misa=0x40001104` (not physical Hazard3 identity).
- GPIO probe: 148 bytes loaded, 128 steps, result `0x600d600d`;
  custom C# peripheral instantiated with eight LED objects.
- Robot Framework: 3 passed, 0 failed, 0 skipped, suite time 14.71 s.
  CPU selected instructions (4.98 s), GPIO masking/reset (8.06 s), and
  firmware-driven LED states (1.51 s). All eight LED states were asserted.
- Two pre-fix GCC builds had different ELF hashes because their local FILE
  symbols contained randomly named temporary object files. Raw extracted
  binaries were identical across both builds:

| Probe | Historical raw SHA-256 (GCC 12.2) |
| --- | --- |
| CPU | `329511cab1383b52c2ce48484bb6e9692aab0c0b772fec6e47a28ea7dc48128c` |
| GPIO | `ab4487a7b0b78c2b76939eb6717d9f1b7486bab7c65a8ffea5a60ccff4b08a73` |

These are recorded observations, not fixed regression expectations. The
original Robot XML and user console logs support this baseline. The fourth
Robot case in the expanded suite reproduces the manual Mi-V experiment;
see the later WSL validation below.

## Expanded regression scripts - 2026-12-04

Checks performed in the source preparation environment:

- Clang 17.0.0/LLD and LLVM objcopy: two fresh builds of each probe;
  complete ELF and raw binary comparisons PASS (four comparisons).
- Both original GCC ELF fixtures pass the expanded ELF validator.
- Python unittest: 10 test methods PASS, including malformed ELF headers,
  truncated and overlapping segments, missing/duplicate/failed/skipped
  Robot records and malformed XML.
- Host cryptography: SHA-256 known-answer, Ed25519 sign/verify, rejection of
  modified message and modified signature, and final positive verification PASS.
- Bash syntax for all five shell scripts and workflow run blocks: PASS.
- Workflow YAML parsing: PASS.

The preparation environment does not contain Renode, .NET, the GCC cross
compiler or ShellCheck. Attempts to obtain the missing tooling encountered
network/DNS restrictions. ShellCheck is run by the new CI workflow. The
expanded four-case Robot suite and GCC deterministic build were subsequently
validated in WSL (see below). Hosted CI execution remains pending.
The workflow pins the Renode release and verifies its official SHA-256;
Ubuntu distribution compiler and runtime updates are not fully pinned.

No physical FPGA, actual wolfBoot authentication, native Windows Robot
execution or cycle-accurate Hazard3 validation is claimed. Generated reports,
firmware binaries and temporary keys are not part of the source deliverable.

## Expanded WSL regression run - 2026-12-04

- All 10 Python unit tests: PASS.
- Host SHA-256 known-answer and Ed25519 positive/negative tests: PASS.
- GCC 12.2.0 and GNU objcopy 2.40: both probes reproduced byte-for-byte
  as complete ELF files and raw binaries, including a separate rerun.
- Extracted raw binary hashes match the pre-fix historical values above.
- Robot Framework 6.1: all four cases PASS, 0 failed, 0 skipped;
  suite elapsed time 8.96 s. XML verification and non-empty HTML reports PASS.

| Probe | Historical reproducible ELF SHA-256 (GCC 12.2) |
| --- | --- |
| CPU | `feccdde4f013e654ab7c20a5dd745be21fb492128694da060270eccc144637d4` |
| GPIO | `b6ba1e9ef537331190b0882a29011a4ab7d0c9d45270f7ee5211d70ce42e6916` |

The full wrapper returned failure solely because its Robot Framework version
check used the CLI, which returns status 251 for version/help output. The
check now imports Robot Framework and prints its version instead. This does
not suppress import errors or change the simulator test failure policy.
A complete WSL rerun after this correction and the first hosted CI run
remain pending.
