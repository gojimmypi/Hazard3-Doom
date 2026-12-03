#!/usr/bin/env bash
# ghidra-environment.sh
#
# Shared native Ghidra and JDK discovery for Bash tools.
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

# Source this file from a Bash entry point. Configuration is data, never eval'd.
ghidra_fail() { printf 'FAIL: %s\n' "$*" >&2; return 1; }

# Read the same literal key=value file used by the PowerShell helper.
ghidra_read_defaults() {
    local config=$1 line key value
    declare -gA ghidra_defaults=()
    [[ -f "$config" ]] || { ghidra_fail "Missing shared defaults: $config"; return 1; }
    while IFS= read -r line || [[ -n "$line" ]]; do
        line=${line%$'\r'}
        [[ $line =~ ^[[:space:]]*(#|$) ]] && continue
        if [[ ! $line =~ ^([a-z][a-z0-9.]+)=(.+)$ ]]; then
            ghidra_fail "Invalid defaults line in $config: $line"; return 1
        fi
        key=${BASH_REMATCH[1]}; value=${BASH_REMATCH[2]}
        case "$key" in
            default.version|release|windows.root|linux.root|jdk.*|gradle.nativeaccess.minimumjdk|gradle.nativeaccess.modules) ;;
            *) ghidra_fail "Unknown defaults key: $key"; return 1 ;;
        esac
        [[ ! ${ghidra_defaults[$key]+present} ]] || { ghidra_fail "Duplicate defaults key: $key"; return 1; }
        ghidra_defaults[$key]=$value
    done < "$config"
    for key in default.version release windows.root linux.root; do
        [[ -n ${ghidra_defaults[$key]:-} ]] || { ghidra_fail "Missing defaults key: $key"; return 1; }
    done
}

ghidra_resolve_environment() {
    local explicit_install=${1:-} explicit_java=${2:-} config install_dir properties family selected candidate path_jdk major
    config="$(dirname -- "${BASH_SOURCE[0]}")/ghidra-defaults.conf"
    ghidra_read_defaults "$config" || return 1
    install_dir=${explicit_install:-${GHIDRA_INSTALL_DIR:-${ghidra_defaults[linux.root]}/ghidra_${ghidra_defaults[default.version]}_${ghidra_defaults[release]}}}
    [[ -d "$install_dir" ]] || { ghidra_fail "Ghidra directory not found: $install_dir (use --ghidra-install-dir or GHIDRA_INSTALL_DIR)"; return 1; }
    GHIDRA_INSTALL_DIR=$(cd -- "$install_dir" && pwd -P) || return 1
    [[ -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle" && -x "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" ]] ||
        { ghidra_fail 'Use an extracted native Linux Ghidra distribution, not a Windows installation.'; return 1; }
    properties="$GHIDRA_INSTALL_DIR/Ghidra/application.properties"
    [[ -f "$properties" ]] || { ghidra_fail "Missing $properties"; return 1; }
    ghidra_version=$(sed -nE 's/^application\.version[[:space:]]*=[[:space:]]*([^[:space:]]+)[[:space:]]*$/\1/p' "$properties")
    [[ $ghidra_version =~ ^([0-9]+\.[0-9]+)(\.[0-9]+)*$ ]] || { ghidra_fail "Invalid Ghidra version: $ghidra_version"; return 1; }
    family=${BASH_REMATCH[1]}
    major=${ghidra_defaults[jdk.$family]:-}
    [[ $major =~ ^[0-9]+$ ]] || { ghidra_fail "Unsupported Ghidra version: $ghidra_version (no JDK mapping in $config)"; return 1; }
    if [[ -n "$explicit_java" ]]; then
        ghidra_valid_jdk "$explicit_java" "$major" || { ghidra_fail "--java-home must point to a native JDK $major: $explicit_java"; return 1; }
        selected=$explicit_java
    else
        selected=''; path_jdk=''
        if command -v javac >/dev/null 2>&1; then
            path_jdk=$(dirname -- "$(dirname -- "$(readlink -f -- "$(command -v javac)")")")
        fi
        for candidate in "${JAVA_HOME:-}" "$path_jdk" /usr/lib/jvm/java-"$major"-openjdk-* /usr/lib/jvm/*; do
            if ghidra_valid_jdk "$candidate" "$major"; then selected=$candidate; break; fi
        done
        [[ -n "$selected" ]] || { ghidra_fail "No native JDK $major found. Set --java-home or install the matching Linux JDK."; return 1; }
        if [[ -n ${JAVA_HOME:-} && $selected != "$JAVA_HOME" ]]; then
            printf 'WARNING: Using matching JDK instead of JAVA_HOME=%s\n' "$JAVA_HOME" >&2
        fi
    fi
    ghidra_java_major=$major
    JAVA_HOME=$(cd -- "$selected" && pwd -P) || return 1
    export GHIDRA_INSTALL_DIR JAVA_HOME
    export PATH="$JAVA_HOME/bin:$PATH"
}

# Run a Gradle command in a subshell, so even a failed build cannot change
# the caller's GRADLE_OPTS or authorize native access for subsequent Java tools.
# The JDK major is supplied by the validated environment resolver.
ghidra_run_gradle() (
    local major=$1 minimum modules flag
    local enabled_pattern='[[:space:]]"?--enable-native-access(=|[[:space:]]+)"?ALL-UNNAMED"?[[:space:]]'
    shift
    minimum=${ghidra_defaults[gradle.nativeaccess.minimumjdk]:-}
    modules=${ghidra_defaults[gradle.nativeaccess.modules]:-}
    [[ $minimum =~ ^[1-9][0-9]{1,2}$ ]] && (( minimum >= 24 )) ||
        { ghidra_fail 'gradle.nativeaccess.minimumjdk must be an integer >= 24'; return 1; }
    [[ $modules == ALL-UNNAMED || $modules == none ]] ||
        { ghidra_fail 'gradle.nativeaccess.modules must be ALL-UNNAMED or none'; return 1; }
    [[ $major =~ ^[1-9][0-9]{1,2}$ ]] || { ghidra_fail 'Invalid Gradle JDK major'; return 1; }
    if (( major >= minimum )) && [[ $modules != none ]]; then
        flag="--enable-native-access=$modules"
        # Do not duplicate the usual equals or separate-argument spelling.
        if [[ ! " ${GRADLE_OPTS:-} " =~ $enabled_pattern ]]; then
            export GRADLE_OPTS="${GRADLE_OPTS:+$GRADLE_OPTS }$flag"
        fi
        printf 'Gradle native access: %s (JDK %s; build launcher only)\n' "$modules" "$major"
    fi
    "$@"
)

ghidra_valid_jdk() {
    local home=$1 major=$2 jv cv
    [[ -n "$home" && -x "$home/bin/java" && -x "$home/bin/javac" ]] || return 1
    jv=$("$home/bin/java" -version 2>&1) || return 1
    cv=$("$home/bin/javac" -version 2>&1) || return 1
    [[ $jv =~ version\ \"${major}([.\+\-]|\") && $cv =~ ^javac\ ${major}([.\+\-]|$) ]]
}
