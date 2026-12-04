#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
cc=${RISCV_CC:-}
if [[ -z "$cc" ]]; then
    for candidate in /opt/riscv/bin/riscv32-unknown-elf-gcc riscv32-unknown-elf-gcc riscv64-unknown-elf-gcc riscv-none-elf-gcc; do
        if command -v "$candidate" >/dev/null 2>&1; then
            cc=$candidate
            break
        fi
    done
fi
if [[ -z "$cc" ]] || ! command -v "$cc" >/dev/null 2>&1; then
    echo 'ERROR: RISC-V GCC not found. Set RISCV_CC to its executable path.' >&2
    echo 'Optional alternate toolchain: RISCV_CC=clang (requires LLD).' >&2
    exit 1
fi
# Reuse the exact compiler selection in the environment and reproducibility tests.
if [[ ${1:-} == --print-compiler && $# == 1 ]]; then
    command -v "$cc"
    exit 0
fi
if (( $# != 0 )); then
    echo 'Usage: build-probes.sh [--print-compiler]' >&2
    exit 2
fi
mkdir -p build
# Never use stale objects or ELF files after a failed build.
rm -f build/{cpu-probe,gpio-probe}.{o,elf}
extra=()
link_extra=()
if [[ $(basename "$cc") == clang* ]]; then
    extra=(--target=riscv32-unknown-elf)
    link_extra=(-fuse-ld=lld)
fi
isa=(-march=rv32imc_zicsr_zifencei_zba_zbb_zbs -mabi=ilp32)
"$cc" --version
for name in cpu-probe gpio-probe; do
    # Explicit object names keep GCC's random temporary filenames out of ELF
    # symbol tables. Keep debug information for GDB and Ghidra.
    "$cc" "${extra[@]}" "${isa[@]}" -g -c \
        "examples/$name.S" -o "build/$name.o"
    "$cc" "${extra[@]}" "${link_extra[@]}" "${isa[@]}" \
        -nostdlib -static -g -Wl,--no-relax,--build-id=none \
        -T examples/probe.ld "build/$name.o" -o "build/$name.elf"
done
python3 tools/check-elf.py build/cpu-probe.elf build/gpio-probe.elf
