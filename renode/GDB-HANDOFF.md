# Renode GDB debugging handoff

Checkpoint: 2026-12-04. Next milestone: remote GDB debugging of the existing
standalone CPU and GPIO probes. This is a development handoff, not a completed
or published GDB walkthrough. Do not interpret the proposed commands as
validated test results.

## 1. Known working baseline

- Repository: Hazard3-Doom; working fork `gojimmypi/Hazard3-Doom`.
  Canonical upstream `ulx3s/Hazard3-Doom`. Inspect current branch, HEAD and
  staged changes rather than assuming historical state.
- WSL Ubuntu 22.04.5 x64; checkout `/mnt/c/workspace/Hazard3-Doom`;
  Windows checkout `C:\workspace\Hazard3-Doom`.
- Renode 1.17.1, revision `e91f8232b`, .NET runtime 10.0.15; local SDK
  10.0.115 installed but not required by the hosted functional suite.
- Local GCC 12.2.0 at `/opt/riscv/bin/riscv32-unknown-elf-gcc`, GNU binutils
  2.40, Python 3.10.12, Robot Framework 6.1. Activate
  `~/.venvs/renode-1.17.1` before running regression tests.
- Windows xPack `riscv-none-elf-gdb` 16.3 previously used for physical
  Hazard3 debugging. Its Renode compatibility is not yet tested. Verify
  executable discovery and version before using it.
- Hosted [CI run 47424362161](https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47424362161),
  commit `a6769cff9ac2954a813ba2e406090038a5e6fad4`: both jobs passed.
  Ubuntu 24.04/GCC 13.2; same Renode/runtime; no .NET SDK. ShellCheck clean.
- Local and hosted: 10 Python tests, 4 Robot tests, crypto, ELF validation,
  reproducibility, XML and HTML report checks passed. Local published
  walkthrough retest exited 0 (Robot suite 10.67 s).
- Raw CPU/GPIO firmware hashes matched across the local and hosted toolchains.
  Complete ELF files are reproducible within each environment. The historical
  hashes and detailed results are in `renode/VALIDATION.md`.
- Local EN/FR/HR documentation regression: 8/8 tests and six Sphinx builds
  passed before the latest documentation refinement. Rerun after applying
  the refinement. Published English exercise:
  <https://hazard3-doom-gojimmypi-develop.readthedocs.io/en/latest/walkthroughs/renode.html>.

Relevant sources:

| Path | Purpose |
| --- | --- |
| `renode/examples/cpu-probe.S` | Seven CPU stages and SRAM diagnostics |
| `renode/examples/gpio-probe.S` | MMIO write/readback and success marker |
| `renode/examples/probe.ld` | Entry address and memory placement |
| `renode/platforms/hazard3-minimal.repl` | Generic RV32 CPU, machine mode, mapped SRAM/RAM |
| `renode/platforms/hazard3-gpio.repl` | GPIO and eight virtual LEDs |
| `renode/peripherals/Hazard3DoomGpio.cs` | GPIO mask, connections and reset |
| `renode/scripts/cpu-probe.resc` | Fresh paused machine and ELF loading |
| `renode/scripts/gpio-probe.resc` | Fresh GPIO platform and ELF loading |
| `renode/tools/build-probes.sh` | Deterministic GCC compile/link with debug symbols |
| `renode/tools/test-renode.sh` | Full existing regression wrapper |
| `renode/tests/smoke.robot` | Four functional tests |
| `renode/tools/check-robot-results.py` | Required report cases |
| `.github/workflows/renode.yml` | Source checks and hosted functional tests |
| `docs/walkthroughs/renode.rst` and FR/HR equivalents | Published educational exercise |

## 2. Scope and acceptance criteria

First demonstrate remote debugging on the unchanged CPU probe. Then repeat
on the GPIO probe. Do not introduce a new ISA, change firmware to hide a
simulator defect, or advance to wolfBoot, UART, SD, video or Doom until the
basic debugger connection is reproducible. The generic RiscV32 model is not
Hazard3 RTL and does not implement physical JTAG transport.

- Attach with a RISC-V-capable GDB and confirm RV32, initial PC and symbols.
- Inspect instruction bytes, source/disassembly, registers and SRAM.
- Step one instruction and confirm the expected architectural effect.
- Set a breakpoint at the actual ELF's `done` label; continue to it with a
  finite external timeout in automation. Check that `fail` was not reached.
- Verify all five CPU diagnostic words, and step the final self-branch.
- On GPIO, verify the result, trap field, stage and peripheral readback.
  Existing Robot assertions independently establish the eight LED states.
- Disconnect cleanly; shut down the Renode process and release the port.
- Verify the existing four-case regression still passes unchanged. Add
  automated GDB coverage only after manual validation.

## 3. Prepare the local baseline (WSL Ubuntu Bash)

```bash
cd /mnt/c/workspace/Hazard3-Doom
source ~/.venvs/renode-1.17.1/bin/activate
git status --short
git rev-parse HEAD
bash renode/tools/test-renode.sh
```

Stop if the baseline fails. Save relevant logs outside tracked source files.
The wrapper rebuilds the probes; GDB must use those exact ELF files.

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
cc=$(bash tools/build-probes.sh --print-compiler)
objdump=$("$cc" -print-prog-name=objdump)
"$objdump" -d -l build/cpu-probe.elf
"$objdump" -d -l build/gpio-probe.elf
sha256sum build/cpu-probe.elf build/gpio-probe.elf
```

For a same-WSL GDB client, check available RISC-V cross-GDB executables or
`gdb-multiarch`. If none is installed, Ubuntu's `gdb-multiarch` is a candidate
(`sudo apt install gdb-multiarch`); verify RISC-V support with GDB's
`set architecture` command and record the version. This candidate has not
been validated with our Renode target. Keep native Windows GDB as a separate
alternative rather than a requirement for Linux CI.

## 4. Manual CPU experiment (proposed, not yet executed)

Use two terminals. Port 3334 is selected to avoid the usual physical OpenOCD
port 3333. Verify it is free before starting. Do not connect a debugger to an
unknown listener. The debugger transport can expose or modify target state;
use a trusted isolated host and do not expose it to an untrusted network.
Check actual listener binding with `ss -ltnp` in WSL, not just the client
address. Do not add firewall exceptions or port proxies by default.

Terminal A, WSL Ubuntu Bash:

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
ss -ltnp 'sport = :3334'
renode --console --disable-xwt
```

Terminal A, Renode Monitor (not Bash):

```text
include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
sysbus.cpu PC
machine StartGdbServer 3334
```

The load script sets PC to `0x20400000`. Do not issue `start` before the
initial attach and breakpoint setup. Terminal B, WSL Ubuntu Bash, if
`gdb-multiarch` is installed:

```bash
cd /mnt/c/workspace/Hazard3-Doom/renode
gdb-multiarch --version
gdb-multiarch -nx build/cpu-probe.elf
```

Alternatively, Terminal B, Windows Command Prompt (existing xPack GDB):

```bat
cd /d C:\workspace\Hazard3-Doom\renode
where riscv-none-elf-gdb
riscv-none-elf-gdb --version
riscv-none-elf-gdb -nx build\cpu-probe.elf
```

Windows-to-WSL loopback forwarding depends on WSL networking configuration.
Prefer same-WSL GDB for initial diagnosis if the Windows connection fails.
Do not launch OpenOCD for this virtual machine. In either GDB client:

```gdb
target remote 127.0.0.1:3334
show architecture
info registers
p/x $pc
x/4i $pc
x/5wx 0x0001ffc0
info address done
break *done
monitor start
stepi
p/x $pc
p/x $s0
continue
p/x $pc
x/5wx 0x0001ffc0
stepi
p/x $pc
```

Upstream Renode documents `monitor start` followed by GDB `continue`;
starting the guest time flow is separate from connecting the debugger. The
exact stop/step behavior above must be verified on this release. If the
symbolic breakpoint expression is rejected, obtain the actual `done`
address from the current ELF disassembly and use `break *0xADDRESS` with
that numeric address. If execution stalls, interrupt GDB with Ctrl+C and
inspect PC, Renode Monitor logs and machine state; do not remove the checks.
Do not use `load`, `run`, `monitor reset halt`, or OpenOCD-specific commands
as if the simulator were a physical target. The ELF is already loaded.

Expected observations, based on the validated GCC 12.2 disassembly and
Monitor results (not yet observed through GDB):

| Observation | Expected |
| --- | --- |
| Initial PC | `0x20400000` |
| Initial result word | `0x00000000` |
| First instruction | `lui s0,0x20`; next PC `0x20400004`, s0 `0x00020000` |
| Completion | `done` label (historical address `0x204000ec`) |
| Result at `0x0001ffc0` | `0x600d600d` |
| MISA at `0x0001ffc4` | `0x40001104` observed; check RV32/I/M/C and no A via existing mask |
| mcause at `0x0001ffc8` | `0x00000000` |
| Stage at `0x0001ffcc` | `0x00000007` |
| RAM readback at `0x0001ffd0` | `0x12345678` |
| Step at `done` | PC remains at `done` |

The existing MISA regression uses `(misa & 0xc0001105) == 0x40001104`.
Physical Hazard3 historically reported `0x40801106`; do not spoof identity.
Symbol addresses and exact instruction layout are historical, not fixed
across source or toolchain revisions. Consult disassembly for compressed
instruction lengths. Record breakpoint type and whether GDB altered target
memory; avoid assuming that software breakpoints have physical semantics.

Finish by deleting breakpoints, disconnecting (or detaching if supported),
and quitting GDB. In the Renode Monitor issue `quit`. Confirm no Renode or
GDB process from this experiment remains and port 3334 is released.

## 5. Manual GPIO experiment

Repeat with a fresh Renode instance, `gpio-probe.resc`, and
`build/gpio-probe.elf`. Use the actual GPIO ELF `done` symbol. The historical
GCC 12.2 completion PC is `0x20400090`. Before and after continuing inspect:

```gdb
x/wx 0x0001ffc0
x/wx 0x0001ffc8
x/wx 0x0001ffcc
x/wx 0x40008000
```

Expected after completion: `0x600d600d`, zero, 3, and `0x000000a5`.
The LED pattern is D0/D2/D5/D7 on. If GDB MMIO reads are not supported or
behave differently, record the limitation and compare with the Renode
Monitor's `sysbus ReadDoubleWord 0x40008000`; do not manufacture a pass.
Memory inspection can have peripheral side effects, particularly when future
models contain read-to-clear registers. The standalone `0xA5` pattern is not
proof of secure boot rejection. Do not use signing keys in these exercises.

## 6. Proposed regression and CI integration (after manual success)

- Prefer a separate `renode/tools/test-gdb.sh` and small checked-in GDB
  command fixture(s) if useful. Use configurable executable/port selection,
  a fresh machine per case, `-nx -batch`, bounded connection/startup checks,
  a bounded session timeout, and explicit assertion failures/nonzero exit.
  Do not use arbitrary sleeps as the only readiness test or grep a success
  string from stale logs. If GDB Python is required, explicitly detect it.
- Check initial and final PC, stepping effect, completion diagnostics, and
  GPIO readback. Use symbols or derive addresses from the actual ELF where
  possible. Consider a negative assertion test for the test harness itself.
- Use private temporary files, trap cleanup of only owned child processes,
  fail on a busy port, avoid killing unrelated OpenOCD/Renode instances, and
  record tool versions, ELF hashes, stderr/stdout and failure diagnostics.
- Keep the existing full wrapper and four Robot cases working; integrate
  GDB as an independent check only when prerequisites are documented.
  If extending Robot instead, update the report validator and its tests
  consistently. Do not change the expected count just to make CI green.
- Add Linux GDB installation and the same local GDB test script to CI once
  proven. Retain sanitized diagnostics even on failure. Confirm the workflow
  fails when a GDB assertion fails. ShellCheck is advisory; syntax and actual
  regressions remain mandatory. Set Git executable mode 100755 for new shell
  scripts, not just filesystem permissions.
- Add EN/FR/HR GDB walkthrough and glossary improvements after verified
  results, preserving existing term anchors. Run `./scripts/test-readthedocs.sh`
  and the full Renode suite. Record actual local and hosted commits, versions,
  results and limitations in `VALIDATION.md`; update `ROADMAP.md` only then.

## 7. Boundaries and next-session inputs

Direct ELF loading and debugger access bypass any boot authentication.
No physical JTAG, cycle timing, interrupts, timers, UART, SDRAM controller
or secure boot claim follows from GDB success. Keep private keys, decrypted
firmware and sensitive memory dumps out of Git and public CI artifacts.
After GDB validation, execute the existing unchanged blinky ELF first;
then investigate the actual secure-gate and wolfBoot flows independently.

Start the next session with this handoff, latest `renode/`, workflow and
relevant documentation sources, current Git status, full GDB transcript,
and any new CI logs. Follow the repository's `.AI_REMINDERS_TODO.md`
working conventions: minimal changes, LF/CRLF preserved, ASCII technical
output where practical, one versioned ZIP containing only changed files,
no unrelated submodule or firmware modifications.

References:

- Renode GDB integration: <https://renode.readthedocs.io/en/latest/debugging/gdb.html>
- GNU GDB documentation: <https://sourceware.org/gdb/current/onlinedocs/gdb.html/>
- Existing physical debugging guide: `docs/user-guide/jtag-debugging.rst`.
