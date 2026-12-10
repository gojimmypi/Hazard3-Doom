#!/usr/bin/env bash
# Verify the qualified OSS CAD Suite tool builds for ULX5M-GS bootloader sweeps.
set -euo pipefail

# Update the release and tool signatures together in the shared defaults.
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck disable=SC1090,SC1091
source "$script_dir/oss-cad-suite-defaults.sh"
expected_suite=$DEFAULT_OSS_CAD_SUITE_VERSION
expected_yosys=$QUALIFIED_OSS_CAD_YOSYS_VERSION
expected_nextpnr=$QUALIFIED_OSS_CAD_NEXTPNR_VERSION

nextpnr=${NEXTPNR:-nextpnr-himbaechel}

if [[ ${OSS_CAD_SUITE_VERSION:-$expected_suite} != "$expected_suite" ]]; then
    printf 'ERROR: ULX5M sweep requires OSS CAD Suite %s, not %s.\n' \
        "$expected_suite" "${OSS_CAD_SUITE_VERSION}" >&2
    exit 1
fi

yosys_version=$(yosys -V)
nextpnr_version=$("$nextpnr" --version 2>&1)
printf '%s\n%s\n' "$yosys_version" "$nextpnr_version"

if [[ $yosys_version != *"$expected_yosys"* ]]; then
    printf 'ERROR: unexpected Yosys build; expected %s.\n' "$expected_yosys" >&2
    exit 1
fi
if [[ $nextpnr_version != *"$expected_nextpnr"* ]]; then
    printf 'ERROR: unexpected nextpnr build; expected %s.\n' "$expected_nextpnr" >&2
    exit 1
fi
printf 'PASS: pinned Yosys and nextpnr versions match OSS CAD Suite %s.\n' "$expected_suite"
