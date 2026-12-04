#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
mkdir -p build
# Never leave stale outputs after a failed build.
rm -f build/{cpu-probe,gpio-probe}.elf
cc=${RISCV_CC:-}
if [[ -z "$cc" ]]; then
    for candidate in /opt/riscv/bin/riscv32-unknown-elf-gcc riscv32-unknown-elf-gcc riscv64-unknown-elf-gcc riscv-none-elf-gcc; do
        if command -v "$candidate" >/dev/null 2>&1; then
            cc=$candidate
            break
        fi
    done
fi
if [[ -z "$cc" ]]; then
    echo 'ERROR: RISC-V GCC not found. Set RISCV_CC to its executable path.' >&2
    echo 'Optional alternate toolchain: RISCV_CC=clang (requires LLD).' >&2
    exit 1
fi
extra=()
if [[ $(basename "$cc") == clang* ]]; then
    extra=(--target=riscv32-unknown-elf -fuse-ld=lld)
fi
"$cc" --version
for name in cpu-probe gpio-probe; do
    "$cc" "${extra[@]}" -march=rv32imc_zicsr_zifencei_zba_zbb_zbs -mabi=ilp32 \
        -nostdlib -static -g -Wl,--no-relax,--build-id=none \
        -T examples/probe.ld "examples/$name.S" -o "build/$name.elf"
done
python3 tools/check-elf.py build/cpu-probe.elf build/gpio-probe.elf
