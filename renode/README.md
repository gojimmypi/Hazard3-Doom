# Hazard3-Doom Renode experiments

Initial functional simulation scaffold (M1-M3, experimental).

This directory is self-contained. It does not change the FPGA, firmware,
wolfBoot example, submodules, root documentation or GitHub Actions. The aim
is to run the same firmware on a real FPGA and a virtual platform eventually.
The first tests intentionally use tiny independent assembly programs to isolate
CPU and peripheral issues before trying existing production binaries.

## 1. What is modeled?

| Component | Configuration |
| --- | --- |
| CPU | Renode `CPU.RiscV32`, not actual Hazard3 RTL |
| ISA | RV32IMC, Zicsr, Zifencei, Zba, Zbb, Zbs |
| Privilege | Machine mode only |
| Internal SRAM | 128 KiB at `0x00000000` |
| External RAM | 64 MiB at `0x20000000` |
| GPIO (optional overlay) | 32-bit access to 8-bit output at `0x40008000` |
| LEDs | Eight Renode LED objects, active-high logical bit states |

This represents the 64 MiB software-visible profile used on ULX3S 85F and
ULX4M-LD, not a complete board simulation. The 32 MiB profile, uncached RAM
alias, timer/time CSR provider, UART, interrupts, SDRAM/DDR3 controllers, SD,
video, SAO, reset/boot ROM, JTAG hardware, custom CSRs, counters and precise
trap behavior remain future work. No cache, pipeline, timing or electrical
fidelity is claimed. The ISA string deliberately does not explicitly request
Zicntr until counter behavior is verified. PMP and processor identity behavior
are not matched yet. No Hazard3-specific identity registers are spoofed.

The GPIO model implements the documented word read/write interface at offset
zero, retaining bits 7:0. Reset clears the latch and LED outputs. Other word
register offsets log a warning, read as zero and ignore writes; this is a
model policy, not a claim about undocumented RTL behavior. Byte/halfword
accesses are outside this first model's scope.

## 2. Install the tools

* Install Renode from <https://github.com/renode/renode/releases>.
* Follow <https://renode.readthedocs.io/en/latest/introduction/installing.html>
  for the native Windows and/or Linux distribution.
* For automated tests, follow the Robot dependency setup for your Renode
  release in <https://renode.readthedocs.io/en/latest/introduction/testing.html>.
  Use the requirements supplied with that release, not an arbitrary latest
  Robot Framework installation.
* Use the existing WSL RISC-V bare-metal GCC toolchain and Python 3. The
  scripts look first for `/opt/riscv/bin/riscv32-unknown-elf-gcc`, then common
  RISC-V GCC names on PATH. An explicit `RISCV_CC` overrides discovery.

Record the actual Renode version and compiler version in any test report.
No minimum tested Renode version has been established yet. The platform and
peripheral APIs were checked against the public Renode documentation and
source, not executed against a specific installed release.

## 3. Build the probes (WSL / Ubuntu Bash)

Extract the archive into the root of the Hazard3-Doom checkout so the new
`renode/` directory sits next to `examples/`, `docs/` and `ghidra/`.

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
bash tools/build-probes.sh
```

If GCC is installed somewhere else:

```bash
RISCV_CC=/opt/riscv/bin/riscv32-unknown-elf-gcc bash tools/build-probes.sh
```

A Clang/LLD alternative is available for experimentation (not the default):

```bash
RISCV_CC=clang bash tools/build-probes.sh
```

The build creates `build/cpu-probe.elf` and `build/gpio-probe.elf`. The ELF
checker verifies the RISC-V ELF32 format, entry address, ABI flags, executable
segment bounds and SHA-256. Build products are ignored by Git. There is no
network access or dependency download during the build.

To inspect the generated machine code:

```bash
/opt/riscv/bin/riscv32-unknown-elf-objdump -d build/cpu-probe.elf
/opt/riscv/bin/riscv32-unknown-elf-readelf -h -l -A build/cpu-probe.elf
```

## 4. First manual simulation

The preferred first experiment is native Windows Renode using the ELF built
in WSL. Alternatively use Linux Renode in WSL. Do not run Bash commands in
CMD, or paste Renode Monitor commands into Bash or CMD.

### Windows CMD

```bat
cd /d C:\workspace\Hazard3-Doom\renode
where Renode.exe
Renode.exe --version
Renode.exe
```

If the executable is not on PATH, launch it from the installation directory
or use its full path. The Monitor is Renode's own command console.

### WSL / Ubuntu Bash (alternative)

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
renode --version
renode
```

If a GUI is unavailable, consult the installed release's `renode --help` for
console/headless options. The Robot suite below does not require a GUI.

### Renode Monitor: CPU-only test

In a fresh Renode session, enter the following commands. If Renode's working
directory is not the project directory, use an absolute path to the script.
For Windows, for example:

```text
include @C:/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
```

For WSL, alternatively:

```text
include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
```

Then, in either Monitor:

```text
peripherals
sysbus.cpu PC
sysbus ReadDoubleWord 0x0001ffc0
sysbus.cpu Step 128
sysbus ReadDoubleWord 0x0001ffc0
sysbus ReadDoubleWord 0x0001ffc4
sysbus ReadDoubleWord 0x0001ffc8
sysbus ReadDoubleWord 0x0001ffcc
sysbus ReadDoubleWord 0x0001ffd0
```

Use `Step` rather than `start` for the bounded experiment. The probe enters
an infinite self-branch on completion or failure. It writes its own result
rather than relying on elapsed host time. The final expected readings are:

| Address | Purpose | Expected after successful CPU probe |
| --- | --- | --- |
| `0x0001ffc0` | Result | `0x600d600d` |
| `0x0001ffc4` | Guest `misa` | Record actual value |
| `0x0001ffc8` | Trap cause (`mcause`) | `0x00000000` |
| `0x0001ffcc` | Last test stage | `0x00000007` |
| `0x0001ffd0` | External RAM readback | `0x12345678` |

The initial result should be zero. A value of `0xbad00000` indicates a failed
comparison or trap; zero after stepping indicates the probe did not finish.
Stages: 1=RAM, 2=M, 3=C, 4=Zba, 5=Zbb, 6=Zbs, 7=Zifencei. A trap before
stage 1 suggests checking CSR access and the CPU configuration. The physical
board previously reported `misa=0x40801106`. Record differences; this is not
an exact identity-match test. The automated test checks RV32, I, M, C and
absence of A, while the assembly tests selected B-subset instructions.

These scratch addresses are reserved only for the standalone probes. They
are not a new Hazard3-Doom ABI. Do not load these probes into a live Doom heap
or assume that arbitrary hardware SRAM is safe to overwrite.

### Renode Monitor: GPIO and virtual LEDs

Exit and relaunch Renode to start with a fresh session. Load the GPIO probe
script using the same absolute path convention:

```text
include @C:/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc
sysbus.cpu Step 128
sysbus ReadDoubleWord 0x0001ffc0
sysbus ReadDoubleWord 0x40008000
```

On Linux substitute `/mnt/c/workspace/Hazard3-Doom/renode/scripts/` for the
Windows script directory. Expected result: `0x600d600d` and GPIO `0x000000a5`.

| LED | D7 | D6 | D5 | D4 | D3 | D2 | D1 | D0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0xA5 | On | Off | On | Off | Off | On | Off | On |

These are logical LED peripherals, not a graphical rendering of the board.
Inspect them with `peripherals` and use the Robot assertions to check them.
The result is a static pattern, not a timed blinky or a secure boot test.

To explore direct register writes while the CPU is paused:

```text
sysbus WriteDoubleWord 0x40008000 0xffffffff
sysbus ReadDoubleWord 0x40008000
sysbus.gpio Reset
sysbus ReadDoubleWord 0x40008000
```

Expected: `0xff` followed by `0x00`. Monitor writes bypass guest execution;
that is why the separate CPU-driven GPIO test is important.

## 5. Automated tests (WSL / Ubuntu Bash)

Install the Renode test runner and its Python dependencies for your release.
From the `renode/` directory:

```bash
bash tools/test-renode.sh
```

Or, when the runner is outside PATH:

```bash
RENODE_TEST=/path/to/renode-test bash tools/test-renode.sh
```

The wrapper builds the probes, then runs `tests/smoke.robot` and places the
runner's output in `results/`. It returns a nonzero exit status for failures.
Do not treat missing Renode as a passing or skipped test. If the installed
release uses different runner flags, check `renode-test --help`; the manual
fallback is `renode-test tests/smoke.robot` after building the probes.

Expected test cases (not yet observed running):

1. CPU Executes Selected Standard Instructions.
2. GPIO Model Supports Masking And Reset.
3. Firmware Drives Eight Virtual LEDs.

The tests use finite stepping and assert results, not sleeps. They exercise
the Renode CPU model, not the physical Hazard3 RTL. A pass does not establish
full ISA compliance. Run in a fresh test session. If something fails, retain
`results/`, the Renode console log and the compiler/version output.

## 6. GDB (optional)

Load the CPU probe in a fresh paused machine. In the Renode Monitor:

```text
machine StartGdbServer 3333
```

In another Windows CMD, using the existing xPack GDB:

```bat
cd /d C:\workspace\Hazard3-Doom\renode
riscv-none-elf-gdb build\cpu-probe.elf
```

In GDB:

```gdb
target remote localhost:3333
info registers
x/5wx 0x0001ffc0
stepi
```

No OpenOCD or JTAG is needed for this virtual machine. Keep the debugger
local and avoid exposing the GDB port to untrusted networks. To avoid port
conflicts, do not run OpenOCD on the same port at the same time.

## 7. Scope and next steps

See [ROADMAP.md](ROADMAP.md) for milestones and [VALIDATION.md](VALIDATION.md)
for the actual checks performed on this archive. The first local goal is a
clean CPU-only pass; then validate GPIO and compare with physical hardware.
Do not integrate this suite into CI until a Renode version is pinned and
both the manual and automated baselines pass.

## References

- [Hazard3-Doom ISA configuration](https://github.com/ulx3s/Hazard3-Doom/blob/main/docs/architecture/hazard3/isa-and-configuration.rst)
- [Memory map](https://hazard3-doom.readthedocs.io/en/latest/architecture/memory-map.html)
- [APB peripheral map](https://hazard3-doom.readthedocs.io/en/latest/reference/apb-peripherals.html)
- [Renode RISC-V CPU configuration](https://renode.readthedocs.io/en/latest/basic/configuring-a-risc-v-cpu.html)
- [Renode platform descriptions](https://renode.readthedocs.io/en/latest/basic/describing_platforms.html)
- [Peripheral modeling](https://renode.readthedocs.io/en/latest/advanced/writing-peripherals.html)
- [Monitor syntax](https://renode.readthedocs.io/en/latest/basic/monitor-syntax.html)
- [Renode testing API](https://renode.readthedocs.io/en/latest/basic/renode-testing-api.html)
- [Renode source](https://github.com/renode/renode)
- [Renode GDB debugging](https://renode.readthedocs.io/en/latest/debugging/gdb.html)
