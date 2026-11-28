#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Test fixture only; never use for real FPGA builds.
set -eu
[[ "${MOCK_MONITOR_FAILURE:-0}" != 1 ]]
mkdir -p "$HAZARD3_BUILD_DIR"
printf '%s %s\n' "$HAZARD3_SYS_CLK_HZ" "$HAZARD3_MEMORY_PROFILE" > "$HAZARD3_BUILD_DIR/hazard3-boot-monitor.bin"
