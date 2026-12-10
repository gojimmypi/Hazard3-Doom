#!/usr/bin/env bash
# Verify the known OSS CAD Suite 2026-12-05 tool builds for ULX5M-GS sweeps.
set -euo pipefail

# DO NOT EDITT ONLY VERSION! also update following two lines.
expected_suite=2026-12-05
expected_yosys='Yosys 0.71+207 (git sha1 1813f7b2b'
expected_nextpnr='nextpnr-0.11.1-146-gff473630'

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
