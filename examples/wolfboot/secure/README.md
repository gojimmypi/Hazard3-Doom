# Milestone 2: wolfBoot-authenticated blinky (SDRAM integration candidate)

This example uses wolfBoot's documented memory-image verification API, not a
new signature algorithm or the complete upstream update state machine. It
runs from SDRAM after the normal resident monitor has initialized the board.
The existing unsigned blinky remains the independent hardware regression.
This candidate has not yet linked against real wolfBoot or run on the board.
Do not describe it as a qualified secure bootloader until those tests pass.

## Architecture and temporary memory map

| Region | Address range (inclusive) | Purpose |
| --- | --- | --- |
| Application | 0x20400000-0x2040EFFF | Existing linked blinky payload and BSS |
| Application stack | 0x2040F000-0x2040FFFF | Existing 4 KiB stack |
| Staging | 0x20500000-0x2050FFFF | 4-byte actual image length, manifest, payload, zero fill |
| Verifier | 0x20600000-0x206EFFFF | wolfBoot code, public keystore, static data and BSS |
| Verifier stack | 0x206F0000-0x206FFFFF | 64 KiB stack |

All regions are within the ULX3S-85F 64 MiB SDRAM heap; confirm the actual map
and do not launch Doom or use its heap during these tests. Startup disables
interrupts, sets the stack/trap vector and clears BSS. `secure_prepare` bounds
all image lengths before invoking wolfBoot. `secure_verify` requires a normal
Ed25519 application image, checks integrity, authenticity and success flags.
Only on success does the gate copy the verified payload to 0x20400000, compare
it byte for byte, execute a memory/instruction fence and enter `_start` there.
The application initializes its own stack. No unsigned fallback is provided.

Assumptions: a trusted verifier and public key loaded by JTAG, no concurrent
DMA/debugger writes during verification or handoff, working SDRAM and timer.
JTAG can bypass this demonstration; the FPGA bitstream is not authenticated.
No rollback protection, update slots, flash writes or persistent root of trust
are implemented. Flash erase/write HAL calls fail rather than pretend success.
UART diagnostics are not implemented in this revision: LEDs and GDB report
status. A wolfBoot internal panic or CPU trap may stop without an LED code.

## 1. Prepare the pinned dependency (Ubuntu/WSL Bash)

Run all commands from `examples/wolfboot`. Choose a reviewed committed wolfBoot
revision; no default moving branch or unverified hash is used. For the existing
local wolfBoot repository, the following pins its committed HEAD (uncommitted
Windows simulator changes are intentionally not imported). Use a clean upstream
revision instead if preferred.

```bash
source_repo=/mnt/c/workspace/wolfBoot-gojimmypi
revision=$(git -C "$source_repo" rev-parse HEAD)
printf '%s\n' "$revision"
python3 secure/prepare_dependency.py --source "$source_repo" --revision "$revision"
```

Alternatively omit `--source` to clone the upstream repository, and supply an
explicit 40-character commit from it. The helper creates a dedicated ignored
`third_party/wolfBoot` checkout, initializes only `lib/wolfssl` at its recorded
revision, and refuses to overwrite an existing destination. Submodule checkout
may need network access. Save the two printed revisions in test records.
The CMake build checks the commit, wolfSSL gitlink and tracked modifications.
Do not build the upstream firmware in this checkout (it may generate its own
`include/target.h`). Do not copy private keys into it.

## 2. Generate two development keys and sign the existing payload

Use a trusted pair of wolfBoot keytools built from the selected revision (or
record and qualify any differing keytools revision). The tools are host
executables; neither the private key nor the signer is part of the FPGA image.
The public keystore C file is linked into the verifier. The wrong key is used
only to create the rejection fixture. Use fresh directories, never production
keys, and stop on any tool error. The signer should produce
`blinky_v1_signed.bin` in the input file's directory; confirm the reported path.

Build the application if needed (Ubuntu/WSL Bash):

```bash
cmake -S . -B build/rv32-auto -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
  -DHAZARD3_TARGET=ON -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/rv32-auto
```

### Windows PowerShell (existing Visual Studio keytools)

Find the actual executable names in your existing wolfBoot build first:

```powershell
Get-ChildItem C:\workspace\wolfBoot-gojimmypi\IDE\VisualStudio.cmake\Debug\*.exe
```

Set the following two paths to the actual keygen and sign executables from that
listing (names may be `keygen.exe`/`sign.exe` or `keygen_build.exe`/`sign_host.exe`).
From `examples/wolfboot` in Windows PowerShell:

```powershell
$keygen = 'C:\path\to\keygen.exe'
$sign = 'C:\path\to\sign.exe'
$root = (Get-Location).Path
New-Item -ItemType Directory -Path keys\trusted, keys\wrong -ErrorAction Stop
Copy-Item build\rv32-auto\blinky.bin keys\trusted\blinky.bin
Copy-Item build\rv32-auto\blinky.bin keys\wrong\blinky.bin
foreach ($kind in @('trusted', 'wrong')) {
    $dir = Join-Path $root "keys\$kind"
    Push-Location $dir
    try {
        & $keygen --ed25519 --no-overwrite -g dev-key.der -keystoreDir $dir
        if ($LASTEXITCODE -ne 0) { throw 'keygen failed' }
        & $sign --ed25519 --sha256 blinky.bin dev-key.der 1
        if ($LASTEXITCODE -ne 0) { throw 'sign failed' }
    } finally { Pop-Location }
}
```

### Ubuntu/WSL Bash (native keytools alternative)

Point to already built Linux keytools from a separate wolfBoot checkout. The
upstream `make keytools` build can be used in that separate checkout.

```bash
keygen=/absolute/path/to/wolfBoot/tools/keytools/keygen
sign=/absolute/path/to/wolfBoot/tools/keytools/sign
mkdir -p keys
mkdir keys/trusted keys/wrong
for kind in trusted wrong; do
  cp build/rv32-auto/blinky.bin "keys/$kind/blinky.bin" || break
  (
    cd "keys/$kind" || exit 1
    "$keygen" --ed25519 --no-overwrite -g dev-key.der -keystoreDir "$PWD" &&
    "$sign" --ed25519 --sha256 blinky.bin dev-key.der 1
  ) || break
done
```

Run only one key-generation procedure, not both. Verify both signed files and
`keys/trusted/keystore.c` exist. Never use `keys/wrong/keystore.c` in the build.
If regenerating keys, use fresh directories and rebuild the verifier.

## 3. Generate staging cases and compile the verifier (Ubuntu/WSL Bash)

```bash
python3 secure/make_cases.py \
  --signed keys/trusted/blinky_v1_signed.bin \
  --wrong-key keys/wrong/blinky_v1_signed.bin \
  --payload build/rv32-auto/blinky.bin \
  --output build/secure-cases

revision=$(git -C third_party/wolfBoot rev-parse HEAD)
cmake -S . -B build/secure -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=cmake/riscv32-gcc.cmake \
  -DHAZARD3_TARGET=ON -DHAZARD3_WOLFBOOT=ON \
  -DWOLFBOOT_REVISION="$revision" \
  -DWOLFBOOT_KEYSTORE="$PWD/keys/trusted/keystore.c" \
  -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build build/secure
```

The expected `secure_blinky.elf` entry is 0x20600000. Its flat binary and map
are also generated, with the linker and ELF bounds checked. The build includes
upstream `image.c`, `libwolfboot.c`, the required wolfCrypt sources and the
upstream freestanding runtime. This direct-source CMake integration may need
adjustment for the selected revision. If compilation fails, retain the complete
log plus the pinned revisions; do not disable signature verification to make it
build. The example requires real GNU RV32 tools and their target headers.

## 4. Board tests: Windows OpenOCD and GDB

Power-cycle or reload the working FPGA configuration and wait for the normal
monitor with SDRAM initialized. Do not reset the CPU after that. From Windows
PowerShell in the repository root, start `scripts\start-openocd.bat` and keep
it running. The onboard USB interface is sufficient. From a second PowerShell
in `examples/wolfboot`:

```powershell
..\..\bin\gdb\riscv-none-elf-gdb.exe .\build\secure\secure_blinky.elf
```

At the GDB prompt (relative paths assume this directory):

```gdb
target extended-remote 127.0.0.1:3333
monitor halt
load
compare-sections
restore build/secure-cases/valid.bin binary 0x20500000
set $pc = 0x20600000
continue
```

Stop on any load/compare/restore error. Do NOT load `blinky.elf` directly in
this test; that would bypass authentication. A successful run cycles the eight
LEDs. Ctrl-C to halt, then `p/x secure_status` should show 0. For a negative
case, while halted, repeat `load`, `compare-sections`, `restore` with the
selected case filename, `set $pc = 0x20600000`, `continue`. Startup reinitializes
the verifier each time. The fixed-size staging buffer overwrites all stale data.
After a negative case, halt with Ctrl-C and inspect `p/x secure_status` and `info
registers pc sp`. An expected rejection is a fixed 0xA5 LED value and a nonzero
status, not an arbitrary hang or trap. No application entry on a negative case.
Use a hardware breakpoint at 0x20400000 if desired to independently observe
whether control reaches the application; remove it before continuing blinky.

| Fixture | Expected outcome | Status |
| --- | --- | --- |
| valid.bin | Walking LEDs | 0 |
| payload-corrupt.bin | Reject | 5 |
| signature-corrupt.bin | Reject | 6 (or 5 if revision hashes signature field) |
| wrong-key.bin | Reject | 6 |
| truncated.bin | Reject | 3 |
| oversized.bin | Reject | 3 |
| unsigned.bin | Reject | 1 for 158-byte input, otherwise 2 or 3 |
| empty.bin | Reject | 1 |

Other diagnostic codes: 2 bad magic, 4 image/type, 7 verification flags,
8 copy mismatch, 9 unexpected return/panic, 10 verification in progress. If
status remains 10 indefinitely, inspect the program counter for a fault or
internal panic; do not count a hang as a passing rejection. Run valid again
last to prove the normal path still works. Power-cycle to restore the monitor.

## 5. Native regression (both Windows and WSL)

Repeat the original README host CMake commands; CTest now includes
`secure_gate`. The mock verifier exercises ordering, length checks and prevents
copy on rejection; it does not test cryptography. From WSL Bash or Windows
PowerShell with Python 3:

```text
python3 tests/test_secure_cases.py
python3 tests/test_toolchain_discovery.py
```

On Windows, use `python` or `py -3` if `python3` is not installed as an alias.

Reference: upstream wolfBoot `docs/lib.md`, `config/examples/library.config`,
`include/image.h`, `src/image.c`, `options.mk`, and `tools/keytools/keygen.c`.
Source: https://github.com/wolfSSL/wolfBoot
