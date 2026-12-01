# Hazard3 wolfBoot educational example

## Milestone 1: unsigned RV32 blinky

This optional example establishes the application and host development paths
for the eventual wolfBoot-authenticated blinky and Doom examples. The unsigned blinky target does not
install wolfBoot or enforce authentication; see `secure/README.md` for the
optional milestone 2 verifier integration. Normal Hazard3-Doom builds are
unchanged; no RTL, flash layout, submodule or root build changes are required.

The same C LED-pattern function runs in a native host console application and
in a freestanding Hazard3 RV32 application. The host application simulates
LEDs, not the RISC-V CPU, FPGA or secure bootloader.

### Windows: Visual Studio 2026 and PowerShell

Install the Desktop development with C++ workload and a CMake release that
supports the installed Visual Studio generator. From the repository root:

```powershell
cd examples/wolfboot
cmake -S . -B build/vs -G "Visual Studio 18 2026" -A x64
cmake --build build/vs --config Debug
ctest --test-dir build/vs -C Debug --output-on-failure
.\build\vs\Debug\blinky_host.exe
```

Open the generated `build/vs/hazard3_wolfboot_blinky.sln` if CMake emits a
solution in that format, or open the generated solution file in the build
directory. Set `blinky_host` as the startup project. Change the CMake source,
not the generated projects; automatic regeneration remains enabled. For a
Release build, use `--config Release` and `-C Release` consistently. If using
Visual Studio 2022, select `Visual Studio 17 2022` in a different build directory.

### Ubuntu native or Ubuntu under WSL: Bash

Install CMake, a native C compiler, Ninja and Python 3. Run from the repository
root:

```bash
cd examples/wolfboot
cmake -S . -B build/host -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/host
ctest --test-dir build/host --output-on-failure
./build/host/blinky_host
```

Expected sequence, repeated twice: `01 02 04 08 10 20 40 80` (hex).
The unit test checks three complete cycles and every possible input byte.

### Ubuntu/WSL: build the actual Hazard3 firmware

Use the existing RISC-V bare-metal GCC toolchain (not the host compiler).
From `examples/wolfboot`:

```bash
cmake -S . -B build/rv32 -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
  -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/rv32
```

The GNU toolchain file selects the first complete compiler/objcopy pair in
this order:

1. Explicit CMake `-DRISCV_PREFIX=...` (including a previously cached selection).
2. The `TOOLCHAIN_PREFIX` environment variable, if set.
3. Tools on PATH, in prefix order: `riscv32-unknown-elf-`,
   `riscv-none-elf-`, `riscv64-unknown-elf-`.
4. The historical `/opt/riscv/bin/riscv32-unknown-elf-` installation.

Both tools must come from the same directory. An incomplete explicit selection
is an error, not a reason to select another compiler. The resolved absolute
prefix is printed and cached so that subsequent builds and automatic CMake
regeneration use the same installation. A multilib compiler must support RV32.

For example, to explicitly use the historical WSL installation, without
modifying PATH:

```bash
cmake -S . -B build/rv32-opt -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
  -DRISCV_PREFIX=/opt/riscv/bin/riscv32-unknown-elf- \
  -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/rv32-opt
```

Alternatively, use the same environment variable as the existing project
scripts (Ubuntu/WSL Bash):

```bash
TOOLCHAIN_PREFIX=/opt/riscv/bin/riscv32-unknown-elf- \
cmake -S . -B build/rv32-env -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
  -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/rv32-env
```

Always use a fresh build directory when changing compilers or toolchains.
The example does not install a compiler, change PATH or modify the user's
shell startup files. To check discovery without building firmware, run
`python3 tests/test_toolchain_discovery.py` from `examples/wolfboot`.
This uses temporary executable fixtures, not real RISC-V compilers.

Optional independent compile/link check using Clang, LLD and llvm-objcopy:

```bash
cmake -S . -B build/rv32-clang -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-clang.cmake \
  -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/rv32-clang
```

The build produces `blinky.elf` (GDB), `blinky.bin` (flat payload), and
`blinky.map`. The post-link Python check verifies ELF32/RISC-V, entry address,
segment bounds and correspondence between the ELF and flat binary. It is a
layout sanity check, NOT a cryptographic verifier.

### ULX3S-85F first hardware test: volatile JTAG only

Use the normal, known-working ULX3S-85F FPGA configuration with its resident
monitor. Boot to the monitor prompt; confirm SDRAM initialization succeeded.
Do not run Doom or allocate its heap. The temporary example reservation is the
first 64 KiB of the 64 MiB SDRAM profile's heap at 0x20400000..0x2040FFFF,
including 4 KiB of stack at the top. Check your current monitor memory map
before loading: this is not a permanent allocation or a 12F/ULX4M port.
This test overwrites that volatile heap reservation and takes over the CPU.

The published monitor source identifies the LED output register at 0x40008000
and timer low word at 0x40000008. The example uses the already-enabled timer
and disables interrupts during its one-way handoff. Each step waits 250000
counter ticks; actual wall-clock timing must be checked on the board.

In a separate Windows PowerShell window, start the repository OpenOCD server:

```powershell
cd C:\workspace\Hazard3-Doom
.\scripts\start-openocd.bat
```

The tested configuration is `openocd/ulx3s-85f-openocd.cfg`. The onboard USB
JTAG adapter works without a Tigard. Wait for `Listening on port 3333 for gdb
connections`. Keep OpenOCD running. From a second Windows PowerShell window
in `examples/wolfboot`:

```powershell
..\..\bin\gdb\riscv-none-elf-gdb.exe .\build\rv32-auto\blinky.elf
```

From Ubuntu/WSL Bash in `examples/wolfboot`, using the Windows GDB executable:

```bash
../../bin/gdb/riscv-none-elf-gdb.exe \
  "$(wslpath -w "$PWD/build/rv32-auto/blinky.elf")"
```

Use the actual build directory if different. PowerShell uses backticks for
continuations; Bash uses backslashes.

At the GDB prompt, with the normal monitor already running:

```gdb
target extended-remote 127.0.0.1:3333
monitor halt
info registers pc sp
load
compare-sections
set $pc = _start
continue
```

Use the IPv4 address: `localhost` produced Windows GDB error 138. Stop if
the connection fails; `monitor` requires a connected target. Confirm the actual
OpenOCD port if different. Stop if load or section
comparison reports an error. Do not issue `reset halt` before loading: the
monitor must have already initialized SDRAM and the timer. No flash write or
FPGA reconfiguration is needed for this test. Expect D0 through D7 to walk
repeatedly. Halt with Ctrl-C for debugging; power-cycle or reload the normal
FPGA configuration to restore the monitor. Do not resume the old monitor
context after the handoff. Never use these commands as evidence of secure boot:
JTAG deliberately bypasses authentication.

### Prepare for wolfBoot signing (optional, not tested in milestone 1)

Reuse the existing wolfBoot host keytools built from a known revision. No new
wolfBoot checkout is necessary for this first milestone. Record that revision
when integrating the verifier. The following commands require an existing
ED25519 development key generated by wolfBoot keygen. Do not use production
keys. Store private keys outside Git; `keys/` is ignored as an additional
precaution. Key generation can write a keystore into the wolfBoot source tree,
so use a separate development checkout for the example key.

Ubuntu/WSL Bash, from `examples/wolfboot`:

```bash
/path/to/wolfBoot/tools/keytools/sign --ed25519 --sha256 \
  build/rv32/blinky.bin /path/to/dev-key.der 1
```

Windows PowerShell, from `examples/wolfboot` (sign.exe from the native
Visual Studio wolfBoot keytools build):

```powershell
& 'C:\path\to\sign.exe' --ed25519 --sha256 `
  build/rv32/blinky.bin 'C:\path\to\dev-key.der' 1
```

These commands prepare the signed payload for the next milestone. Use the
signer's reported output filename. Do not directly load the signed image at
0x20400000 or jump into its manifest; a verifier must authenticate the image
and arrange for its payload to execute at the linked address. Match the
manifest size, algorithm, partition ID and trusted public key in the verifier.
Signing alone does not establish secure boot.

Next milestone: see [SDRAM wolfBoot authentication](secure/README.md) for
the optional verifier, pinned checkout, signing and rejection test procedure.

### Validation of this file set

See `TEST-RESULTS.md`. Windows/MSVC, WSL native GCC and WSL RISC-V GCC
builds have passed, and the physical ULX3S-85F walking LEDs were confirmed.
Milestone 2 integration is supplied separately; real wolfBoot compilation and
authentication remain unqualified until the target tests pass.

### References

- Hazard3-Doom develop `src/main.c`: GPIO and timer register definitions.
  https://github.com/gojimmypi/Hazard3-Doom/blob/develop/src/main.c
- wolfBoot signing documentation:
  https://github.com/wolfSSL/wolfBoot/blob/master/docs/Signing.md
