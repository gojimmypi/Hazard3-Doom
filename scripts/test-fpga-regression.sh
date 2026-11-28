#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# File:        test-fpga-regression.sh
# Project:     Hazard3-Doom
# Purpose:     Unified local FPGA sweep regression checks, without programming.
# SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------

set -uo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" || exit 2
REPO_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd -P)" || exit 2
MODE=fast
CHECK_DOCS=0
REQUIRE_TIMING_PASS=0
PASSED=0
FAILED=0
WARNED=0
SKIPPED=0
LAST_STATUS=0

usage()
{
    cat <<'USAGE'
Usage: ./scripts/test-fpga-regression.sh [--synthesis | --route | --full]
                                        [--docs] [--require-timing-pass]

  No options             Existing script tests and workflow lint (if installed).
                         Embedded workflow ShellCheck findings are advisory.
  --synthesis            Also prepare real netlists for all five targets.
  --route                Also route and qualify one seed per target.
  --full                 Also test alternate ECP5 parts, clock profiles,
                         VexRiscv LiteDRAM, and all three documentation languages.
  --docs                 Build documentation in any mode.
  --require-timing-pass  Treat a valid timing FAIL as a regression failure.
  -h, --help             Show this help.

Run in Ubuntu/WSL Bash with the desired toolchain already on PATH. The default
accepts timing FAIL as a warning only when routing and report validation
completed successfully. ECP5 packing is tested even for timing FAIL results.
The normal sweep directories are reused; do not run concurrent FPGA builds.
For cross-toolchain comparisons use separate clean build directories/checkouts.
Logs and summary.tsv are stored in build/fpga-regression/run.*.
No Git staging, submodule update, workflow dispatch, or hardware programming.
USAGE
}

while (( $# > 0 )); do
    case "$1" in
    --synthesis|--route|--full)
        if [[ "${MODE}" != fast ]]; then
            echo 'Choose only one of --synthesis, --route or --full.' >&2
            exit 2
        fi
        MODE="${1#--}"
        ;;
    --docs) CHECK_DOCS=1 ;;
    --require-timing-pass) REQUIRE_TIMING_PASS=1 ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; usage >&2; exit 2 ;;
    esac
    shift
done

if [[ "${MODE}" == full ]]; then
    CHECK_DOCS=1
fi
if (( REQUIRE_TIMING_PASS == 1 )) && [[ "${MODE}" != route && "${MODE}" != full ]]; then
    echo '--require-timing-pass requires --route or --full.' >&2
    exit 2
fi

cd -- "${REPO_ROOT}" || exit 2
if [[ "$(git rev-parse --show-toplevel 2>/dev/null)" != "${REPO_ROOT}" ]]; then
    echo 'Run this script inside the Hazard3-Doom Git checkout.' >&2
    exit 2
fi
mkdir -p build/fpga-regression || exit 2
LOG_DIR="$(mktemp -d "${REPO_ROOT}/build/fpga-regression/run.XXXXXXXX")" || exit 2
SUMMARY="${LOG_DIR}/summary.tsv"
printf 'status\tcheck\tlog\n' > "${SUMMARY}" || exit 2

record()
{
    local result="$1"
    local label="$2"
    local log="${3:--}"
    case "${result}" in
    PASS) PASSED=$((PASSED + 1)) ;;
    FAIL) FAILED=$((FAILED + 1)) ;;
    WARN) WARNED=$((WARNED + 1)) ;;
    SKIP) SKIPPED=$((SKIPPED + 1)) ;;
    esac
    printf '%-4s %s (%s)\n' "${result}" "${label}" "${log}"
    printf '%s\t%s\t%s\n' "${result}" "${label}" "${log}" >> "${SUMMARY}" || exit 2
}

# Report a completed check using its original exit status. This also allows
# Bash functions to be called directly, so static analysis can see them.
finish_logged_check()
{
    local failure_result="$1"
    local label="$2"
    local log="$3"
    LAST_STATUS="$4"
    if (( LAST_STATUS == 0 )); then
        record PASS "${label}" "${log}"
    else
        tail -n 20 "${LOG_DIR}/${log}" >&2
        record "${failure_result}" "${label}: exit ${LAST_STATUS}" "${log}"
    fi
    return 0
}

# Keep the complete output of each command; a failed test must not suppress
# independent tests. Do not pipe commands through a filter that hides status.
run_logged_check()
{
    local failure_result="$1"
    local label="$2"
    local log="$3"
    local status
    shift 3
    printf '\n== %s ==\n' "${label}"
    if "$@" > "${LOG_DIR}/${log}" 2>&1; then
        status=0
    else
        status=$?
    fi
    finish_logged_check "${failure_result}" "${label}" "${log}" "${status}"
}

# Required checks fail the regression; advisory checks retain the same logs
# and diagnostics but only increment the warning count.
run_check()
{
    run_logged_check FAIL "$@"
}

run_advisory_check()
{
    run_logged_check WARN "$@"
}

# Explicitly remove experimental sweep overrides in the child environment.
# Keep PATH and the selected compiler/toolchain environment intact.
run_sweep()
(
    local variable
    while IFS= read -r variable; do
        case "${variable}" in
        SWEEP_*|ECP5_PNR_*|HAZARD3_ULX3S_85F_*|HAZARD3_ULX4M_*|\
        HAZARD3_MEMORY_PROFILE|HAZARD3_HDMI_EXTENDED_MODES|HAZARD3_BUILD_DIR|\
        HAZARD3_SYS_CLK_HZ|ULX4M_LITEDRAM_CPU|\
        ULX5M_SYS_CLK_MHZ|DEFINES)
            unset "${variable}"
            ;;
        esac
    done < <(compgen -e)
    env SWEEP_JOBS=1 "$@"
)

record_build_environment()
{
    local tool path
    printf 'Mode: %s\nPATH: %s\n' "${MODE}" "${PATH}"
    git rev-parse HEAD || return 1
    git status --short --branch || return 1
    git submodule status --recursive || return 1
    git diff --cached --stat || return 1
    git diff --stat || return 1
    for tool in yosys nextpnr-ecp5 ecppack nextpnr-himbaechel gmpack; do
        if path="$(command -v "${tool}")"; then
            printf '\n%s: %s\n' "${tool}" "${path}"
            "${tool}" --version 2>&1 || true
        else
            printf '\n%s: not installed\n' "${tool}"
        fi
    done
}

# The sweep exits 1 for zero passing seeds as well as real failures. Accept
# only a fresh aggregate emitted by this invocation, with the requested seed,
# numeric clock data and a recognized final verdict. Never trust exit 1 alone.
validate_route_result()
{
    local target="$1"
    local seed="$2"
    local log="$3"
    local status="$4"
    python3 - "${target}" "${seed}" "${LOG_DIR}/${log}" "${status}" "${LOG_DIR}/${log%.log}.csv" <<'PY'
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import shutil
import sys

target, seed, log, status, copy_path = sys.argv[1:]
lines = Path(log).read_text(errors='replace').splitlines()
paths = [line.removeprefix('Results: ') for line in lines if line.startswith('Results: ')]
if len(paths) != 1:
    sys.exit('Expected exactly one aggregate Results path from this invocation')
result = Path(paths[0])
if not result.is_file():
    sys.exit(f'Missing aggregate: {result}')
shutil.copyfile(result, copy_path)
metadata = result.parent / 'metadata.txt'
if metadata.is_file():
    shutil.copyfile(metadata, Path(copy_path).with_suffix('.metadata.txt'))
with result.open(newline='') as stream:
    reader = csv.DictReader(stream)
    clocks = ['clk_sys_mhz']
    if target == 'ulx4m-ld-85f':
        clocks += ['litedram_user_mhz']
    if target != 'ulx5m-gs':
        clocks += ['clk_video_mhz', 'clk_tmds_mhz']
    if target == 'ulx4m-ld-85f':
        clocks += ['init_clk_mhz']
    expected_columns = ['seed', *clocks, 'route_seconds', 'timing_status']
    if reader.fieldnames != expected_columns:
        sys.exit(f'Unexpected CSV header: {reader.fieldnames}')
    rows = list(reader)
if len(rows) != 1 or rows[0]['seed'] != seed or None in rows[0]:
    sys.exit(f'Expected exactly one complete row for seed {seed}')
row = rows[0]
try:
    for clock in clocks:
        frequency = Decimal(row[clock])
        if not frequency.is_finite() or frequency <= 0:
            raise ValueError(clock)
    if int(row['route_seconds']) < 0:
        raise ValueError('route_seconds')
except (InvalidOperation, ValueError, TypeError):
    sys.exit(f'Invalid route measurements: {row}')
verdict = row['timing_status']
if verdict == 'PASS' and status == '0':
    print('PASS')
elif verdict == 'FAIL' and status == '1':
    print('FAIL')
else:
    sys.exit(f'Invalid route verdict/exit status: {verdict}/{status}')
PY
}

# The 85F sweep prepares its own monitor. ULX4M and GateMate require
# the same clock-matched preload that the main seed-sweep workflow builds.
# Keep this here so local and clean CI checkouts use the same procedure.
prepare_monitor()
(
    local label="$1"
    local target="$2"
    local clock_mhz="$3"
    local memory_profile monitor_dir hazard3_root
    case "${target}" in
    ulx4m-ld-85f)
        memory_profile=64m
        ;;
    ulx5m-gs)
        memory_profile=32m
        ;;
    *) return 0 ;;
    esac
    monitor_dir="${REPO_ROOT}/build/fpga-regression-monitor/${label}"
    hazard3_root="${HAZARD3_ROOT:-${REPO_ROOT}/third_party/Hazard3}"
    HAZARD3_BUILD_DIR="${monitor_dir}" \
    HAZARD3_MEMORY_PROFILE="${memory_profile}" \
    HAZARD3_SYS_CLK_HZ="$((clock_mhz * 1000000))" \
        "${SCRIPT_DIR}/build.sh" || return 1
    "${SCRIPT_DIR}/make-boot-hex.py" \
        "${monitor_dir}/hazard3-boot-monitor.bin" \
        "${hazard3_root}/example_soc/soc/hazard3-boot-monitor.hex" \
        --bytes 0x10000 --load-address 0x40 || return 1
    test -s "${hazard3_root}/example_soc/soc/hazard3-boot-monitor.hex"
)

run_board()
{
    local label="$1"
    local target="$2"
    local seed="$3"
    shift 3
    local log="${label}-route.log"
    local status verdict
    local -a settings=("$@")
    local setting clock_mhz

    if [[ "${target}" == ulx4m-ld-85f || "${target}" == ulx5m-gs ]]; then
        # Derive the monitor clock from this test case, not the caller's shell.
        if [[ "${target}" == ulx4m-ld-85f ]]; then
            clock_mhz=40
            for setting in "${settings[@]}"; do
                case "${setting}" in
                HAZARD3_ULX4M_SYS_CLK_MHZ=*) clock_mhz="${setting#*=}" ;;
                esac
            done
        else
            clock_mhz=12
            for setting in "${settings[@]}"; do
                case "${setting}" in
                ULX5M_SYS_CLK_MHZ=*) clock_mhz="${setting#*=}" ;;
                esac
            done
        fi
        printf '\n== %s: prepare monitor ==\n' "${label}"
        if prepare_monitor "${label}" "${target}" "${clock_mhz}" \
            > "${LOG_DIR}/${label}-monitor.log" 2>&1; then
            status=0
        else
            status=$?
        fi
        finish_logged_check FAIL "${label}: prepare monitor" "${label}-monitor.log" "${status}"
        if (( LAST_STATUS != 0 )); then
            record SKIP "${label}: netlist and routing (monitor failed)"
            return
        fi
    fi

    run_check "${label}: prepare netlist" "${label}-prepare.log" \
        run_sweep "${settings[@]}" SWEEP_SKIP_SYNTH=0 \
        "${SCRIPT_DIR}/sweep-ecp5.sh" --prepare "${target}"
    if (( LAST_STATUS != 0 )); then
        if [[ "${MODE}" != synthesis ]]; then
            record SKIP "${label}: routing (prepare failed)"
        fi
        return
    fi
    if [[ "${MODE}" == synthesis ]]; then
        return
    fi

    printf '\n== %s: seed %s ==\n' "${label}" "${seed}"
    # Packing mode 2 is the same diagnostic mode used by ECP5 CI preflight.
    # GateMate retains its own packing policy (only timing-passing routes).
    if run_sweep "${settings[@]}" SWEEP_SKIP_SYNTH=1 SWEEP_PACK_BITSTREAMS=2 \
        "${SCRIPT_DIR}/sweep-ecp5.sh" "${target}" "${seed}" > "${LOG_DIR}/${log}" 2>&1; then
        status=0
    else
        status=$?
    fi
    if ! verdict="$(validate_route_result "${target}" "${seed}" "${log}" "${status}" \
        2> "${LOG_DIR}/${label}-validation.log")"; then
        cat "${LOG_DIR}/${label}-validation.log" >&2
        tail -n 20 "${LOG_DIR}/${log}" >&2
        record FAIL "${label}: routing/report/packing error (exit ${status})" "${log}"
    elif [[ "${verdict}" == PASS ]]; then
        record PASS "${label}: seed ${seed} timing PASS" "${log}"
    elif (( REQUIRE_TIMING_PASS == 1 )); then
        record FAIL "${label}: seed ${seed} timing FAIL" "${log}"
    else
        record WARN "${label}: seed ${seed} completed, timing FAIL" "${log}"
    fi
}

printf 'Hazard3-Doom FPGA regression: %s\nLogs: %s\n' "${MODE}" "${LOG_DIR}"
printf '\n== Git revisions and toolchain versions ==\n'
if record_build_environment > "${LOG_DIR}/build-environment.log" 2>&1; then
    environment_status=0
else
    environment_status=$?
fi
finish_logged_check FAIL 'Git revisions and toolchain versions' build-environment.log "${environment_status}"
run_check 'Staged whitespace' staged-whitespace.log git diff --cached --check
run_check 'Unstaged whitespace' unstaged-whitespace.log git diff --check
run_check 'Existing script regression suite' script-tests.log bash "${SCRIPT_DIR}/test-scripts.sh"
run_check 'Regression runner self-tests' runner-tests.log python3 "${SCRIPT_DIR}/test-fpga-regression.py"
# The existing suite includes both Python sweep suites, ShellCheck (advisory),
# profile/device checks, and inventory verification. Repeat only independent
# checks here; do not invoke its broad --integration mode.
if command -v shellcheck >/dev/null 2>&1; then
    run_advisory_check 'Regression Bash fixture lint' fixture-shellcheck.log \
        shellcheck "${SCRIPT_DIR}"/test-fixtures/fpga-regression/*.sh
else
    record SKIP 'Regression Bash fixture lint (ShellCheck not installed)'
fi
if command -v actionlint >/dev/null 2>&1; then
    # Keep structural workflow validation mandatory, independently of ShellCheck.
    run_check 'GitHub Actions workflow lint' actionlint.log actionlint -shellcheck=
    if command -v shellcheck >/dev/null 2>&1; then
        # Run the same linter with embedded shell analysis enabled. Structural
        # errors are already fatal above; findings here are advisory only.
        run_advisory_check 'GitHub Actions embedded shell lint' \
            actionlint-shellcheck.log actionlint -shellcheck=shellcheck
    else
        record SKIP 'GitHub Actions embedded shell lint (ShellCheck not installed)'
    fi
else
    record WARN 'GitHub Actions workflow lint (actionlint not installed)'
    record SKIP 'GitHub Actions embedded shell lint (actionlint not installed)'
fi

if (( CHECK_DOCS == 1 )); then
    run_check 'Documentation (en, fr, hr)' documentation.log \
        bash "${SCRIPT_DIR}/test-readthedocs.sh" --language all
else
    record SKIP 'Documentation (enable with --docs or --full)'
fi

if [[ "${MODE}" == fast ]]; then
    record SKIP 'Real netlist preparation and routing (select an extended mode)'
else
    # Baseline configuration for every target. Seeds are samples, not promises
    # of timing closure. Prepare and route one configuration at a time.
    run_board ulx3s-12f ulx3s-12f 82 HAZARD3_MEMORY_PROFILE=32m
    run_board ulx3s-45f ulx3s-45f 82 HAZARD3_MEMORY_PROFILE=32m
    run_board ulx3s-85f ulx3s-85f 121 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=25
    run_board ulx4m-serv ulx4m-ld-85f 83 HAZARD3_ULX4M_SYS_CLK_MHZ=40 ULX4M_LITEDRAM_CPU=serv
    run_board ulx5m-gs ulx5m-gs 1 ULX5M_SYS_CLK_MHZ=12
fi

if [[ "${MODE}" == full ]]; then
    run_board ulx3s-85f-40mhz ulx3s-85f 11 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40
    run_board ulx3s-85f-50mhz ulx3s-85f 11 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=50
    run_board ulx3s-85f-um ulx3s-85f 11 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 ECP5_PNR_DEVICE=LFE5UM-85F-8
    run_board ulx3s-85f-um5g ulx3s-85f 11 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 ECP5_PNR_DEVICE=LFE5UM5G-85F-8
    run_board ulx4m-25mhz ulx4m-ld-85f 83 HAZARD3_ULX4M_SYS_CLK_MHZ=25 ULX4M_LITEDRAM_CPU=serv
    run_board ulx4m-50mhz ulx4m-ld-85f 83 HAZARD3_ULX4M_SYS_CLK_MHZ=50 ULX4M_LITEDRAM_CPU=serv
    run_board ulx4m-u ulx4m-ld-85f 83 HAZARD3_ULX4M_SYS_CLK_MHZ=40 ULX4M_LITEDRAM_CPU=serv ECP5_PNR_DEVICE=LFE5U-85F-6
    run_board ulx4m-vexrisc ulx4m-ld-85f 83 HAZARD3_ULX4M_SYS_CLK_MHZ=40 ULX4M_LITEDRAM_CPU=vexrisc
else
    record SKIP 'Alternate clock/device/CPU configurations (enable with --full)'
fi

printf '\nSummary: %d passed, %d failed, %d warned, %d skipped\n' \
    "${PASSED}" "${FAILED}" "${WARNED}" "${SKIPPED}" | tee "${LOG_DIR}/summary.txt"
printf 'Detailed report: %s\n' "${SUMMARY}"
if (( FAILED > 0 )); then
    exit 1
fi
exit 0
