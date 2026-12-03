#!/usr/bin/env bash
# test-gradle-native-access.sh
#
# Regression-test scoped Gradle native-access authorization.
#
# Copyright (C) 2026 gojimmypi
#
# This file is part of ghidra-wolfBoot.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#
# ghidra-wolfBoot is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# ghidra-wolfBoot is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=ghidra-environment.sh
source "$root/ghidra-environment.sh"
ghidra_read_defaults "$root/ghidra-defaults.conf"
flag=--enable-native-access=ALL-UNNAMED
# Stub the launcher, not Java. Check both its environment and argument list.
mock_gradle() {
    [[ ${GRADLE_OPTS-UNSET} == "$expected" && $* == 'clean check' ]]
}
check() {
    local major=$1 expected=$2
    ghidra_run_gradle "$major" mock_gradle clean check >/dev/null
}
unset GRADLE_OPTS
check 21 UNSET
check 23 UNSET
check 24 "$flag"
check 25 "$flag"
[[ ! ${GRADLE_OPTS+x} ]]
export GRADLE_OPTS='-Xmx512m -Dexample=value'
check 25 "$GRADLE_OPTS $flag"
[[ $GRADLE_OPTS == '-Xmx512m -Dexample=value' ]]
for options in "$flag" "--enable-native-access ALL-UNNAMED" "\"$flag\" -Xmx512m"; do
    export GRADLE_OPTS="$options"
    check 25 "$options"
done
export GRADLE_OPTS='-Xmx512m'
if ghidra_run_gradle 25 bash -c 'exit 7' >/dev/null; then
    echo 'FAIL: Gradle error was swallowed' >&2; exit 1
else
    [[ $? == 7 ]]
fi
[[ $GRADLE_OPTS == '-Xmx512m' ]]
ghidra_defaults[gradle.nativeaccess.modules]=none
check 25 "$GRADLE_OPTS"
ghidra_defaults[gradle.nativeaccess.modules]=ALL-UNNAMED
ghidra_defaults[gradle.nativeaccess.minimumjdk]=26
check 25 "$GRADLE_OPTS"
check 26 "$GRADLE_OPTS $flag"
ghidra_defaults[gradle.nativeaccess.minimumjdk]=bad
if ghidra_run_gradle 25 true >/dev/null 2>&1; then
    echo 'FAIL: invalid minimum accepted' >&2; exit 1
fi
ghidra_defaults[gradle.nativeaccess.minimumjdk]=24
ghidra_defaults[gradle.nativeaccess.modules]='invalid option'
if ghidra_run_gradle 25 true >/dev/null 2>&1; then
    echo 'FAIL: invalid modules accepted' >&2; exit 1
fi
printf '%s\n' 'PASS: Gradle native-access policy, existing options, scope and failure handling (mock launcher).'
