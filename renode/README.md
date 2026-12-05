# Hazard3-Doom Renode experiments

Initial functional simulation scaffold (M1-M3, experimental).

This directory is self-contained. It does not change the FPGA, firmware,
wolfBoot example, submodules or root documentation. A separate Renode CI
workflow exercises these fixtures. The aim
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
* Use a compatible Linux bare-metal RISC-V GCC 12 or newer with matching
  binutils supporting RV32IMC, Zicsr, Zifencei, Zba, Zbb and Zbs, and Python 3.
  Ubuntu 22.04 stock GCC 10.2 is too old; use a compatible Linux x64 toolchain
  such as xPack. Ubuntu 24.04 GCC 13.2 passed CI. The
  scripts look first for `/opt/riscv/bin/riscv32-unknown-elf-gcc`, then common
  RISC-V GCC names on PATH. An explicit `RISCV_CC` overrides discovery.

Record the actual Renode version and compiler version in any test report.
Renode 1.17.1 with .NET 10 was validated on WSL Ubuntu 22.04.5 LTS.
The separate Linux CI workflow pins this Renode release. No minimum supported
version is claimed.

### WSL Ubuntu 22.04 Bash: Debian package and Python environment

The Debian package requires the .NET 10 runtime. Hosted CI passed including
the custom C# model with no SDK installed. An existing .NET 10 SDK is also
suitable; it is optional for additional .NET development. Portable releases
bundle .NET. The following installs the runtime and Debian package on Ubuntu
22.04; for other Ubuntu releases consult the official .NET installation
instructions. A fresh runtime-only Ubuntu 22.04 installation has not yet been
validated by the local walkthrough retest.

```bash
sudo apt update
sudo apt install software-properties-common python3-venv python3-pip wget openssl
sudo add-apt-repository ppa:dotnet/backports
sudo apt update
sudo apt install dotnet-runtime-10.0

cd /tmp
wget https://github.com/renode/renode/releases/download/v1.17.1/renode_1.17.1_amd64.deb
printf '%s  %s\n' 56617b19c42e1ed9d674e201cf243c05593f20f221b6377db8251adbcd69cfa0 renode_1.17.1_amd64.deb | sha256sum --check && \
    sudo apt install ./renode_1.17.1_amd64.deb

mkdir -p ~/.venvs
python3 -m venv ~/.venvs/renode-1.17.1
source ~/.venvs/renode-1.17.1/bin/activate
python -m pip install -r /opt/renode/tests/requirements.txt
python -m pip check
python -c 'import robot; print("Robot Framework", robot.__version__)'
dotnet --info
renode --version
```

The checksum is from the official Renode release assets. A checksum mismatch
must be resolved before installing the package. Activate the virtual
environment again in each new Bash session
before running automated tests. No system package changes are made by the
regression scripts.

### Windows PowerShell: native Renode (optional)

Download the Windows installer or portable ZIP from the same release page.
The portable ZIP includes the runtime. For example, after extracting it to
`C:\tools\renode-1.17.1`, locate and launch the executable:

```powershell
Get-ChildItem C:\tools\renode-1.17.1 -Recurse -Filter Renode.exe
& 'C:\tools\renode-1.17.1\Renode.exe' --version
```

Adjust the executable path to match the extracted directory structure. The
native Windows installation is separate from WSL. The Bash regression suite
and Linux CI use the Linux installation; native Windows Robot automation is
not covered by this baseline.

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

The build creates `build/cpu-probe.elf` and `build/gpio-probe.elf`, using
explicitly named intermediate `.o` files to retain debug symbols without
random object filenames. The ELF
checker verifies the RISC-V ELF32 format, entry address, ABI flags, executable
segment bounds, alignment, non-overlap and SHA-256. Build products are
ignored by Git. There is no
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
renode --console --disable-xwt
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

The wrapper runs the following checks independently where possible, returning
nonzero if any required check fails. It rebuilds the probes before simulation
and never launches the Robot suite after a failed firmware build.

| Command (from `renode/`, WSL / Ubuntu Bash) | Purpose |
| --- | --- |
| `bash tools/test-environment.sh` | Tool versions, Robot, pip consistency, host crypto |
| `bash tools/test-crypto.sh` | SHA-256 known answer; Ed25519 acceptance and rejection |
| `python3 -m unittest discover -s tests -p 'test_*.py' -v` | ELF validator positive and malformed fixtures |
| `bash tools/test-reproducibility.sh` | Two clean probe builds; compare ELF and raw binaries |
| `bash tools/test-renode.sh` | All of the above plus the functional simulator suite |

`RISCV_CC` overrides compiler discovery. `RISCV_OBJCOPY` overrides objcopy
selection; by default GCC supplies its associated objcopy path, or the Clang
alternative uses `llvm-objcopy`. `RENODE` and `RENODE_TEST` override the
simulator and runner executables for custom installations. Additional arguments
are passed to the Robot runner, for example to select a test when debugging.
A full regression run should not filter out tests. With no additional
arguments the wrapper verifies all four expected Robot records and non-empty
HTML reports; custom runner arguments bypass that full-suite report check.

Reproducibility is checked within the same checkout, toolchain and build
options. The test compares bytes and prints SHA-256 values; it does not require
historical hashes to stay constant across source changes or compiler upgrades.
Debug information is retained, so absolute checkout paths may differ across
machines. The build and tests share `build/`; do not run them concurrently in
one checkout.

The Robot suite contains four cases:

1. Reference RISC-V Platform Executes Raw Instructions (Mi-V reference model).
2. CPU Executes Selected Standard Instructions.
3. GPIO Model Supports Masking And Reset.
4. Firmware Drives Eight Virtual LEDs.

The tests use finite stepping and assert results, not sleeps. They exercise
the Renode CPU model, not the physical Hazard3 RTL. A pass does not establish
full ISA compliance or wolfBoot authentication. Host crypto tests generate
only temporary test keys, verify a signature, reject a modified message and
signature, and remove all temporary key files on exit.

Renode 1.17.1 writes aggregate `report.html`, `log.html` and `robot_output.xml`
in the current directory, even with `--results-dir`. The runner may also
produce files under `results/` and `logs/`. All are ignored by Git. The wrapper
replaces the aggregate reports on a new run; copy them elsewhere if needed. Open the
HTML report from WSL using Windows Explorer:

```bash
explorer.exe "$(wslpath -w report.html)"
explorer.exe "$(wslpath -w log.html)"
```

### GitHub Actions

`.github/workflows/renode.yml` runs on changes to the Renode directory or its
workflow, and on manual dispatch. It uses Ubuntu 24.04 x64, the distribution's
bare-metal RISC-V GCC/binutils, Python 3.10 and Renode 1.17.1 verified against
its published SHA-256. The exact Renode version is pinned; distribution
packages and Python patch versions may receive updates. The CI compiler may
produce different firmware bytes than local GCC 12.2, but repeated builds
within each run must match.

The source-check job checks syntax, ShellCheck diagnostics, Git executable
modes, ignore rules and ELF validator tests. The simulation job invokes the
same local regression wrapper and checks the four Robot results in XML.
Reports, regression output and standalone probe ELF files are retained as
artifacts when available, including on failure. No FPGA toolchain, submodule
checkout, physical board, private signing key or display is required.

## 6. GDB (optional; not yet validated)

Build the probes first. Start a fresh Renode console without starting guest
execution (WSL Ubuntu Bash):

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
renode --console --disable-xwt
```

In the Renode Monitor:

```text
include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
machine StartGdbServer 3334
```

In another Windows CMD, using the existing xPack GDB:

```bat
cd /d C:\workspace\Hazard3-Doom\renode
riscv-none-elf-gdb build\cpu-probe.elf
```

In GDB:

```gdb
target remote 127.0.0.1:3334
info registers
x/5wx 0x0001ffc0
break *done
monitor start
stepi
continue
x/5wx 0x0001ffc0
```

No OpenOCD or JTAG is needed for this virtual machine. Renode requires
starting emulation after attachment; `monitor start` forwards that command.
The example uses port 3334 rather than the usual physical OpenOCD port 3333.
Check the listener and keep it on a trusted, isolated host; a loopback client
address does not prove that the server binds only to loopback. Windows-to-WSL
localhost forwarding is configuration-dependent. The proposed GDB sequence
is not yet a validated exercise; see `GDB-HANDOFF.md` for acceptance criteria.

## 7. Scope and next steps

See [ROADMAP.md](ROADMAP.md) for milestones and [VALIDATION.md](VALIDATION.md)
for actual validation records. The minimal CPU and GPIO model passed manual
and automated local checks, and the expanded suite passed hosted CI. Compare
with physical hardware before claiming Hazard3-specific behavior. GDB is the
next milestone.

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
