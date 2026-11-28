#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Test fixture only; never use for real FPGA builds.
set -eu
if [[ "$1" == --prepare ]]; then
    [[ "${MOCK_PREPARE_FAILURE:-}" != "$2" ]]
    case "$2" in
    ulx4m-ld-85f)
        expected="$((HAZARD3_ULX4M_SYS_CLK_MHZ * 1000000)) 64m" ;;
    ulx5m-gs)
        expected="$((ULX5M_SYS_CLK_MHZ * 1000000)) 32m" ;;
    *) exit 0 ;;
    esac
    [[ "$(cat third_party/Hazard3/example_soc/soc/hazard3-boot-monitor.hex)" == "$expected" ]]
    exit
fi
[[ "${SWEEP_SKIP_SYNTH}" == 1 && "${SWEEP_PACK_BITSTREAMS}" == 2 ]]
[[ -z "${SWEEP_TEST_INHERITED:-}" ]]
target="$1"
seed="$2"
result="build/mock-${target}.csv"
case "$target" in
ulx4m-ld-85f)
    header=seed,clk_sys_mhz,litedram_user_mhz,clk_video_mhz,clk_tmds_mhz,init_clk_mhz,route_seconds,timing_status
    values=40,61,50,250,25,1 ;;
ulx5m-gs)
    header=seed,clk_sys_mhz,route_seconds,timing_status
    values=12,1 ;;
*)
    header=seed,clk_sys_mhz,clk_video_mhz,clk_tmds_mhz,route_seconds,timing_status
    values=40,50,250,1 ;;
esac
verdict="${MOCK_VERDICT:-PASS}"
if [[ "${MOCK_NO_RESULT:-0}" == 1 ]]; then exit 1; fi
if [[ "${MOCK_WRONG_SEED:-0}" == 1 ]]; then seed=999; fi
if [[ "${MOCK_BAD_CLOCK:-0}" == 1 ]]; then values="NA,${values#*,}"; fi
printf '%s\n%s,%s,%s\n' "$header" "$seed" "$values" "$verdict" > "$result"
printf 'Results: %s\n' "$result"
if [[ "$verdict" == PASS ]]; then exit 0; else exit 1; fi
