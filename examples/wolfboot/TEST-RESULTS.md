# Milestone 1 validation - 2026-11-30

Initial tests performed in a Linux container, not WSL or Windows:

| Test | Result |
| --- | --- |
| CMake 3.31.6 / Ninja / native GCC 14.2 Release | Build PASS; CTest 2/2 PASS |
| Native Clang 17 Debug | Build PASS; CTest 2/2 PASS |
| Clang 17 RV32 / LLD / llvm-objcopy MinSizeRel | Build PASS |
| RV32 ELF / flat binary check | PASS; entry 0x20400000, 156-byte payload |
| Corrupted binary, wrong entry, wrong machine, truncated ELF, truncated binary, trailing binary | All six rejected by layout checker |
| Visual Studio 2026 / MSVC | See user-reported results below |
| RISC-V GCC toolchain configuration | See user-reported results below |
| FPGA, OpenOCD, GDB, physical LEDs and timer | Not run; board unavailable |
| wolfBoot signing and target authentication | Not run; upstream checkout and keytools unavailable |

The native pattern test checks all 256 possible byte inputs and 24 sequential
LED transitions. The RV32 binary was linked without a C runtime. No source
archive of the current local develop branch was available; published monitor
register definitions and the previous 64 MiB heap map informed the proposed
hardware bring-up. Confirm the current map on the local checkout before JTAG.
Network access from the build container could not resolve GitHub. No existing
repository files were modified in the initial file set. No Bash scripts are included; ShellCheck and
executable script Git modes are not applicable.

## User-reported tests - 2026-11-30

The following tests were performed on the user's Windows/WSL workstation
with the initial file set. Results are recorded from the supplied console logs.

| Test | Result |
| --- | --- |
| Visual Studio 2026, MSVC 19.51, x64 Debug | Configure/build PASS; CTest 2/2 PASS |
| Windows host LED simulation | PASS; two complete walking-LED cycles |
| WSL GCC 11.4, Ninja, Release | Configure/build PASS; CTest 2/2 PASS |
| WSL host LED simulation | PASS; two complete walking-LED cycles |
| WSL RV32 GCC 12.2.0, Ninja, MinSizeRel | Configure/build PASS with absolute prefix |
| WSL RV32 ELF / flat binary check | PASS; entry 0x20400000, 158-byte payload |

The initial RV32 configuration failed because `/opt/riscv/bin` was not on
PATH. The compiler and objcopy were confirmed at that location. Explicitly
selecting `/opt/riscv/bin/riscv32-unknown-elf-` resolved the failure.

## Toolchain discovery update - 2026-11-30

The following tests were performed in a Linux container with CMake 3.31.6.

| Test | Result |
| --- | --- |
| `python3 tests/test_toolchain_discovery.py` | 9/9 PASS (temporary executable fixtures) |
| No tools on PATH and no `/opt/riscv` installation | Expected diagnostic PASS |
| `/opt/riscv/bin` fallback, empty tool search PATH | PASS (temporary executable fixtures) |
| Configure, compile and reconfigure with cached absolute prefix and spaces in path | PASS (Clang/LLD/llvm-objcopy via fixture tool names; not GNU GCC) |
| Native GCC 14.2 Release regression | Build PASS; CTest 2/2 PASS |
| RV32 Clang 17 MinSizeRel regression | Build PASS; entry 0x20400000, 156 bytes |

No real GNU RISC-V compiler or MSVC was available in the container for this
update. Retest automatic discovery with the workstation's actual GNU tools in
a fresh build directory. The updated GNU toolchain file does not affect the
native host builds or the independent Clang toolchain file.

Physical ULX3S-85F hardware execution and wolfBoot signing/authentication
remain pending. No application source, memory map or existing root build
configuration was changed by this update.

## Workstation qualification of milestone 1 - 2026-11-30

Recorded from the supplied terminal logs and physical LED confirmation:

| Test | Result |
| --- | --- |
| Toolchain discovery | 9/9 PASS |
| Automatic RV32 GNU 12.2.0 configuration and build | PASS, 158 bytes |
| Windows xPack OpenOCD, onboard USB JTAG | PASS, IDCODE 0x41113043, one RV32 hart |
| Windows GDB 16.3 IPv4 connection | PASS, 127.0.0.1:3333 |
| GDB load and compare-sections | PASS, 0x20400000..0x2040009e |
| Physical walking LED pattern | PASS, user observed cycling |

`localhost` failed with Windows error 138; numeric IPv4 succeeded. No Tigard,
RTL change or persistent flash write was needed.

## Milestone 2 integration candidate - container tests

| Test | Result |
| --- | --- |
| Native GCC Release host CTest | 3/3 PASS, including 11 gate cases with mock verifier |
| Native Clang Debug host CTest | 3/3 PASS |
| RV32 Clang compile of gate and startup objects | PASS, no upstream verifier linked |
| Pinned dependency setup | PASS, local Git fixtures (exact commit, exact gitlink, refusal to overwrite) |
| Unsupported verifier compiler | Expected configure rejection PASS |
| Toolchain discovery fixture regression | 9/9 PASS |
| Staging fixture generation tests | 4/4 PASS, synthetic manifests only |
| Independent unsigned RV32 Clang regression | PASS, 156 bytes |
| Real wolfBoot and wolfSSL source compile/link | NOT RUN: dependency checkout unavailable |
| Actual Ed25519/SHA-256 verification and hardware execution/rejection | NOT RUN |
| Updated MSVC and real GNU RV32 tests | NOT RUN in container |

The container cannot resolve GitHub. The proposed direct source build was
reviewed against published wolfBoot library APIs and source lists, not linked
with real wolfBoot. No cryptographic result is claimed by mock gate tests.
See secure/README.md for the explicit qualification procedure.
