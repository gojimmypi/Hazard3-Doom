# Initial archive validation - 2026-12-04

## Checks actually performed

- Clang 17.0.0 and LLD: both standalone RISC-V probes assembled and linked.
- ELF validation: both are static ELF32 little-endian RISC-V executables,
  entry `0x20400000`, executable segment within the reserved code area.
- CPU probe disassembly reviewed: explicit compressed instruction, `mul`,
  `div`, `sh2add`, `cpop`, `bseti`, `fence.i`, CSR accesses and trap handler.
- ELF validator rejected truncated, wrong-entry and wrong-machine samples.
- `bash -n`: both shell scripts passed syntax checks.
- Test wrapper returned failure for missing Renode runner, and forwarded
  arguments and nonzero exit status from a mock runner. The mock did not
  execute firmware or simulate Renode.
- Source files checked for ASCII and LF line endings; ZIP integrity checked.

## Not validated yet

- Renode executable, REPL/RESC parsing and dynamic C# compilation.
- Robot Framework execution and LED assertions.
- RISC-V GCC build, native Windows operation, WSL execution, GDB connection.
- Actual Hazard3 CSR and instruction behavior, real firmware, FPGA comparison.
- ShellCheck (not installed here).

The current environment has no Renode, GCC cross-compiler, Robot Framework,
.NET runtime or network access to fetch them. The APIs and SoC configuration
were reviewed against public documentation and upstream source. The latest
local development branch and pinned RTL were not supplied for this task.
No simulator or physical board pass is claimed. The first local experiment
should be the manual CPU-only probe, then GPIO, then the Robot suite.

Generated binaries and mock files are not included in the ZIP. Build locally
using the existing GCC installation. Only the new `renode/` source tree is
included; the original repository files are not modified.
