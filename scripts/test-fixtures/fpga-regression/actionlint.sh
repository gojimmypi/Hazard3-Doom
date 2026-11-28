#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Test fixture only; never use for real FPGA builds.
case "$1" in
-shellcheck=)
    echo 'Structural workflow validation'
    exit "${MOCK_ACTIONLINT_STATUS:-0}"
    ;;
-shellcheck=shellcheck)
    echo 'Embedded shell validation'
    exit "${MOCK_EMBEDDED_SHELL_STATUS:-0}"
    ;;
*) exit 99 ;;
esac
