#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Test fixture only; never use for real FPGA builds.
set -eu
mkdir -p "$(dirname "$2")"
cp "$1" "$2"
