#!/usr/bin/env bash
# Compare two fresh builds in the same checkout and toolchain environment.
# Debug paths and toolchain changes are intentionally outside this guarantee.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
cc=$(bash tools/build-probes.sh --print-compiler)
# Use the compiler's matching binutils, or explicitly override for other setups.
objcopy=${RISCV_OBJCOPY:-}
if [[ -z "$objcopy" ]]; then
    if [[ $(basename "$cc") == clang* ]]; then
        objcopy=llvm-objcopy
    else
        objcopy=$("$cc" -print-prog-name=objcopy)
    fi
fi
if ! command -v "$objcopy" >/dev/null 2>&1; then
    echo 'ERROR: RISC-V objcopy not found. Set RISCV_OBJCOPY.' >&2
    exit 1
fi
"$objcopy" --version
mkdir -p build
work=$(mktemp -d "$root/build/reproducibility.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
for pass in first second; do
    # build-probes removes its prior object and ELF outputs before each build.
    bash tools/build-probes.sh
    for probe in cpu gpio; do
        cp "build/$probe-probe.elf" "$work/$probe-$pass.elf"
        "$objcopy" -O binary "$work/$probe-$pass.elf" "$work/$probe-$pass.bin"
        test -s "$work/$probe-$pass.bin"
    done
done
status=0
for probe in cpu gpio; do
    for format in elf bin; do
        first="$work/$probe-first.$format"
        second="$work/$probe-second.$format"
        sha256sum "$first" "$second"
        if cmp -s "$first" "$second"; then
            echo "PASS: $probe $format is byte-for-byte reproducible"
        else
            echo "FAIL: $probe $format differs between builds" >&2
            status=1
            # Show ELF metadata differences without making readelf mandatory.
            if [[ $format == elf ]] && command -v readelf >/dev/null 2>&1; then
                diff -u <(readelf -h -l -sW "$first") <(readelf -h -l -sW "$second") || true
            fi
        fi
    done
done
exit "$status"
