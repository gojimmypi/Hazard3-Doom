#!/usr/bin/env bash
# test-headless.sh
#
# Run synthetic and signed firmware import regressions in headless Ghidra.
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
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
# Preserve the optional positional signed-fixture directory; add path overrides.
show_output=false
install_dir=''
explicit_java=''
positional=()
usage() {
    printf '%s\n' "Usage: $0 [--show-output] [--ghidra-install-dir DIR] [--java-home DIR] [signed-fixture-directory]" \
        'Defaults: tools/ghidra-defaults.conf; GHIDRA_INSTALL_DIR and compatible JAVA_HOME override discovery.'
}
while (( $# )); do
    case "$1" in
        --show-output) show_output=true; shift ;;
        --ghidra-install-dir|--java-home)
            if (( $# < 2 )); then usage >&2; exit 1; fi
            if [[ $1 == --ghidra-install-dir ]]; then install_dir=$2; else explicit_java=$2; fi
            shift 2 ;;
        -h|--help) usage; exit 0 ;;
        --) shift; positional+=("$@"); break ;;
        -*) usage >&2; exit 1 ;;
        *) positional+=("$1"); shift ;;
    esac
done
set -- "${positional[@]}"
if (( $# > 1 )); then usage >&2; exit 1; fi
signed_dir=""
if (( $# == 1 )); then
    if [[ ! -d "$1" ]]; then
        printf 'FAIL: Signed fixture directory does not exist: %s\n' "$1" >&2
        exit 1
    fi
    if ! signed_dir=$(cd -- "$1" && pwd -P); then
        printf 'FAIL: Cannot resolve signed fixture directory: %s\n' "$1" >&2
        exit 1
    fi
    for name in arm-cortex x86-64 powerpc-be; do
        if [[ ! -f "$signed_dir/$name-payload_v1_signed.bin" ]]; then
            echo "Missing signed fixture: $signed_dir/$name-payload_v1_signed.bin" >&2
            exit 1
        fi
    done
fi

# Resolve paths before changing directory, exactly as the rebuild helper does.
# shellcheck source=ghidra-environment.sh
source "$root/tools/ghidra-environment.sh"
ghidra_resolve_environment "$install_dir" "$explicit_java"
cd "$root"
analyzer="$GHIDRA_INSTALL_DIR/support/analyzeHeadless"
printf 'Ghidra installation: %s (%s)\nJAVA_HOME: %s\n' "$GHIDRA_INSTALL_DIR" "$ghidra_version" "$JAVA_HOME"

# CI installs into the distribution. Custom per-user settings directories
# are supported by Ghidra itself, so do not assume a fixed Linux user path.
installed_dir="$GHIDRA_INSTALL_DIR/Ghidra/Extensions/ghidra-wolfboot"
if [[ -d "$installed_dir" ]]; then
    for file in Module.manifest extension.properties lib/ghidra-wolfboot.jar \
        ghidra_scripts/CheckWolfBootImport.java ghidra_scripts/CheckWolfBootArchitecture.java \
        ghidra_scripts/CheckWolfBootInspector.java; do
        if [[ ! -f "$installed_dir/$file" ]]; then
            echo "Incomplete or outdated extension: missing $installed_dir/$file" >&2
            exit 1
        fi
    done
    printf 'Distribution extension directory: %s\n' "$installed_dir"
else
    printf 'No distribution extension found at %s; testing Ghidra user extension discovery.\n' "$installed_dir"
fi

run_headless() {
    local name=$1 log=$2 pass_pattern=$3 status=0 reason=""
    shift 3
    printf 'Running: %s\nLog: %s\n' "$name" "$log"
    if [[ "$show_output" == true ]]; then
        "$analyzer" "$@" 2>&1 | tee "$log" || status=$?
    else
        "$analyzer" "$@" >"$log" 2>&1 || status=$?
    fi
    if grep -Fq 'Invalid loader name specified: WolfBootLoader' "$log"; then
        reason='Ghidra cannot discover WolfBootLoader. Install/enable the current ZIP, restart Ghidra, and check the actual Settings Directory.'
    elif (( status != 0 )); then
        reason="Headless launcher or log capture failed (exit $status)."
    elif grep -Fq 'REPORT SCRIPT ERROR:' "$log"; then
        reason='Ghidra reported a script error.'
    elif ! grep -Eq "$pass_pattern" "$log"; then
        reason='Expected regression PASS message missing.'
    fi
    if [[ -z "$reason" ]]; then
        local arg
        for arg in "$@"; do
            if [[ "$arg" == CheckWolfBootInspector.java ]]; then
                if ! grep -Eq 'CheckWolfBootInspector\.java> PASS: wolfBoot inspector snapshot, security metadata and address mappings([[:space:]]+\(GhidraScript\))?[[:space:]]*$' "$log"; then
                    reason='Expected inspector regression PASS message missing.'
                else
                    printf 'PASS: wolfBoot inspector snapshot (%s)\n' "$name"
                fi
                break
            fi
        done
    fi
    if [[ -n "$reason" ]]; then
        if [[ "$show_output" != true ]]; then tail -n 20 "$log" >&2; fi
        printf 'FAIL: %s. %s Log: %s\n' "$name" "$reason" "$log" >&2
        return 1
    fi
}

# Generate a fresh fixture and use a unique project and log for every run.
mkdir -p build/headless
run_dir=$(mktemp -d "$root/build/headless/run.XXXXXX")
printf 'Headless run directory: %s\n' "$run_dir"
bash tools/test-parser.sh "$run_dir"
log="$run_dir/headless.log"

# Exercise the installed loader and its packaged post-import script.
# Auto-analysis is disabled to isolate the loader regression.
run_headless 'synthetic RISC-V smoke test' "$log" \
    'CheckWolfBootImport\.java> PASS: wolfBoot synthetic fixture layout and payload([[:space:]]+\(GhidraScript\))?[[:space:]]*$' \
    "$run_dir" wolfboot-smoke \
    -import "$run_dir/synthetic-wolfboot.bin" \
    -loader WolfBootLoader -processor RISCV:LE:32:default -cspec gcc \
    -loader-headerSize 256 -loader-payloadAddress 0x10000 \
    -loader-entryAddress 0x10000 -loader-executable true \
    -noanalysis -deleteProject -postScript CheckWolfBootImport.java \
    -postScript CheckWolfBootInspector.java MISMATCH "NOT CHECKED" plaintext
printf 'PASS: headless wolfBoot import regression\n'

run_headless 'unsupported SHA-384' "$run_dir/unsupported-sha384.log" \
    'CheckWolfBootImport\.java> PASS: wolfBoot unsupported digest has no coverage colors([[:space:]]+\(GhidraScript\))?[[:space:]]*$' \
    "$run_dir" wolfboot-unsupported \
    -import "$run_dir/unsupported-sha384.bin" \
    -loader WolfBootLoader -processor RISCV:LE:32:default -cspec gcc \
    -loader-headerSize 256 -loader-payloadAddress 0x10000 \
    -loader-entryAddress 0x10000 -loader-executable true \
    -noanalysis -deleteProject -postScript CheckWolfBootImport.java unsupported \
    -postScript CheckWolfBootInspector.java UNSUPPORTED "NOT CHECKED" plaintext
printf 'PASS: wolfBoot unsupported digest has no coverage colors\n'

check_architecture() {
    local name=$1 fixture=$2 language=$3 compiler=$4 base=$5 payload=$6 first_length=$7
    shift 7
    local -a loader_options=() script_options=()
    local arch_log="$run_dir/$name.log"
    if [[ ! -f "$fixture" ]]; then
        echo "Missing fixture: $fixture" >&2
        return 1
    fi
    # The fixed language IDs contain no regex metacharacters.
    local pass_pattern="CheckWolfBootArchitecture\.java> PASS: wolfBoot architecture import $language([[:space:]]+\(GhidraScript\))?[[:space:]]*$"
    if (( $# == 3 )); then
        loader_options=(-loader-publicKey "$1")
        script_options=("$2" "$3")
        pass_pattern="CheckWolfBootArchitecture\\.java> PASS: wolfBoot signature import $2([[:space:]]+\\(GhidraScript\\))?[[:space:]]*$"
    elif (( $# != 0 )); then
        echo 'Invalid signature regression arguments' >&2
        return 1
    fi
    local integrity=MATCH authenticity='NOT CHECKED'
    if [[ "$fixture" == *-synthetic.bin ]]; then integrity=MISMATCH; fi
    if (( $# == 3 )); then
        authenticity=$2
        if [[ "$authenticity" == INTEGRITY_FAILED ]]; then integrity=MISMATCH; fi
    fi
    run_headless "$name" "$arch_log" "$pass_pattern" \
        "$run_dir" "wolfboot-$name" \
        -import "$fixture" -loader WolfBootLoader -processor "$language" -cspec "$compiler" \
        -loader-headerSize 256 -loader-payloadAddress "$base" \
        -loader-entryAddress "$base" -loader-executable true \
        "${loader_options[@]}" -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java \
        "$fixture" "$language" "$base" "$payload" "$first_length" "${script_options[@]}" \
        -postScript CheckWolfBootInspector.java "$integrity" "$authenticity" plaintext
    if (( $# == 3 )); then
        printf 'PASS: wolfBoot signature import %s\n' "$2"
    else
        printf 'PASS: wolfBoot architecture import %s\n' "$language"
    fi
}

architecture_fixture() {
    if [[ -n "$signed_dir" ]]; then
        printf '%s/%s-payload_v1_signed.bin\n' "$signed_dir" "$1"
    else
        printf '%s/%s-synthetic.bin\n' "$run_dir" "$1"
    fi
}

check_architecture riscv32-signed "$root/src/test/fixtures/riscv32-signed.bin" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4
check_architecture arm-cortex "$(architecture_fixture arm-cortex)" \
    ARM:LE:32:Cortex default 0x10000 00bffee7 2
check_architecture x86-64 "$(architecture_fixture x86-64)" \
    x86:LE:64:default gcc 0x100010000 90ebfe 1
check_architecture powerpc-be "$(architecture_fixture powerpc-be)" \
    PowerPC:BE:32:default default 0x10000 6000000048000000 4
printf 'PASS: all wolfBoot architecture import regressions\n'

signature_image="$root/src/test/fixtures/ed25519-openssl-signed.bin"
public_key="$root/src/test/fixtures/ed25519-test-public.bin"
key_hash=f090a40cb2fe1937d1d9e7d479d9520a39937c5a0098abef04f858dd7fe67d0e
wrong_hash=21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9
check_architecture ed25519-verified "$signature_image" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4 "$public_key" VERIFIED "$key_hash"
check_architecture ed25519-wrong-key "$signature_image" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4 "$run_dir/ed25519-wrong-public.bin" KEY_MISMATCH "$wrong_hash"
check_architecture ed25519-corrupt-signature "$run_dir/ed25519-corrupt-signature.bin" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4 "$public_key" INVALID_SIGNATURE "$key_hash"
check_architecture ed25519-tampered-payload "$run_dir/ed25519-tampered-payload.bin" \
    RISCV:LE:32:default gcc 0x10000 130010006f000000 4 "$public_key" INTEGRITY_FAILED none
check_architecture riscv32-upstream-verified "$root/src/test/fixtures/riscv32-signed.bin" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4 \
    "$root/src/test/fixtures/riscv32-signed-public.bin" VERIFIED \
    9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e
printf 'PASS: all wolfBoot signature import regressions\n'

# AES-256 vector exercises encrypted header, payload and final FF padding.
fixture_dir="$root/src/test/fixtures"
decrypted="$run_dir/riscv32-decrypted.bin"
bash tools/inspect-wolfboot.sh "$fixture_dir/riscv32-aes256-encrypted.bin" \
    --header-size 256 --decrypt aes256 --decrypt-key "$fixture_dir/aes256-test-key.bin" \
    --decrypted-image "$decrypted" --verify-signature "$fixture_dir/riscv32-signed-public.bin"
cmp -- "$decrypted" "$fixture_dir/riscv32-signed.bin"
check_architecture riscv32-decrypted "$decrypted" \
    RISCV:LE:32:default gcc 0x10000 130000006f000000 4 \
    "$fixture_dir/riscv32-signed-public.bin" VERIFIED \
    9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e
printf 'PASS: encrypted firmware decryption and Ghidra import\n'

# Manual and negative tests use an unconfigured copy to preserve their explicit-only semantics.
manual_aes="$run_dir/manual-aes256.bin"
cp -- "$fixture_dir/riscv32-aes256-encrypted.bin" "$manual_aes"
# Direct native encrypted import: no CLI-produced plaintext is used as input.
check_native_encrypted() {
    local name=$1 mode=$2 key_status=$3 export_path=$4
    local ciphertext="$fixture_dir/riscv32-$mode-encrypted.bin" fingerprint=none
    local options=()
    if [[ "$mode" == aes256 ]]; then ciphertext=$manual_aes; fi
    if [[ "$key_status" == VERIFIED ]]; then
        options+=(-loader-publicKey "$fixture_dir/riscv32-signed-public.bin")
        fingerprint=9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e
    fi
    if [[ -n "$export_path" ]]; then options+=(-loader-decryptedImage "$export_path"); fi
    run_headless "$name" "$run_dir/$name.log" \
        "CheckWolfBootArchitecture\\.java> PASS: wolfBoot native encrypted import $mode $key_status([[:space:]]+\\(GhidraScript\\))?[[:space:]]*$" \
        "$run_dir" "wolfboot-$name" -import "$ciphertext" \
        -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc \
        -loader-headerSize 256 -loader-payloadAddress 0x10000 \
        -loader-entryAddress 0x10000 -loader-executable true \
        -loader-decryptMode "$mode" -loader-decryptKey "$fixture_dir/$mode-test-key.bin" \
        "${options[@]}" -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java \
        "$fixture_dir/riscv32-signed.bin" RISCV:LE:32:default 0x10000 130000006f000000 4 \
        "$key_status" "$fingerprint" "$mode" "$ciphertext" \
        -postScript CheckWolfBootInspector.java MATCH "$key_status" encrypted
    if [[ -n "$export_path" ]]; then cmp -- "$export_path" "$fixture_dir/riscv32-signed.bin"; fi
    printf 'PASS: wolfBoot native encrypted import %s %s\n' "$mode" "$key_status"
}
check_native_encrypted native-chacha20 chacha20 VERIFIED ""
check_native_encrypted native-aes128 aes128 VERIFIED ""
check_native_encrypted native-aes256 aes256 VERIFIED "$run_dir/native-export.bin"
check_native_encrypted native-digest-only aes256 'NOT CHECKED' ""

# Only Ghidra 12.2 enables companion defaults, auto cipher and remembered profiles.
if [[ $ghidra_version == 12.2 || $ghidra_version == 12.2.* ]]; then
    check_profile_import() {
        local name=$1 mode=$2 ciphertext=$3
        shift 3
        local -a selection=(-loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc) expected_compiler=()
        local -a keys=(-loader-decryptKey "$fixture_dir/$mode-test-key.bin" -loader-publicKey "$fixture_dir/riscv32-signed-public.bin")
        if [[ $name == profile-paths ]]; then keys=(); fi
        if [[ $name == profile-save || $name == profile-recall || $name == profile-paths ]]; then
            selection=()
            expected_compiler=(gcc)
        fi
        run_headless "$name" "$run_dir/$name.log" \
            "CheckWolfBootArchitecture\\.java> PASS: wolfBoot native encrypted import $mode VERIFIED([[:space:]]+\\(GhidraScript\\))?[[:space:]]*$" \
            "$run_dir" "wolfboot-$name" -import "$ciphertext" \
            "${selection[@]}" \
            "${keys[@]}" \
            "$@" -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java \
            "$fixture_dir/riscv32-signed.bin" RISCV:LE:32:default 0x10000 130000006f000000 4 \
            VERIFIED 9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e "$mode" "$ciphertext" "${expected_compiler[@]}"
    }
    for mode in chacha20 aes128 aes256; do
        auto_image="$fixture_dir/riscv32-$mode-encrypted.bin"
        if [[ $mode == aes256 ]]; then auto_image=$manual_aes; fi
        check_profile_import "auto-$mode" "$mode" "$auto_image" \
            -loader-decryptMode auto -loader-payloadAddress 0x10000 -loader-entryAddress 0x10000 -loader-executable true
    done
    # Use a unique local copy so testing does not modify a user's saved profile.
    profile_image="$run_dir/profile-aes256.bin"
    cp -- "$fixture_dir/riscv32-aes256-encrypted.bin" "$profile_image"
    cp -- "$fixture_dir/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties" "$profile_image.ghidra-wolfboot.properties"
    # Exercise all three companion file paths, including export, on a disposable copy.
    cp -- "$fixture_dir/aes256-test-key.bin" "$fixture_dir/riscv32-signed-public.bin" "$run_dir/"
    printf '\nexportDecryptedImage=profile-export.bin\n' >> "$profile_image.ghidra-wolfboot.properties"
    check_profile_import profile-paths aes256 "$profile_image"
    cmp -- "$run_dir/profile-export.bin" "$fixture_dir/riscv32-signed.bin"
    # Retry with an existing export destination; the importer must not replace it.
    # A distinct sentinel detects even replacement with identical plaintext.
    printf 'existing export sentinel\n' > "$run_dir/profile-export.bin"
    cp -- "$run_dir/profile-export.bin" "$run_dir/profile-export-sentinel.bin"
    rejected_log="$run_dir/profile-existing-export.log"
    "$analyzer" "$run_dir" wolfboot-profile-existing-export -import "$profile_image" \
        -noanalysis -deleteProject >"$rejected_log" 2>&1 || true
    grep -Fq 'Plaintext export requires a new file in an existing directory' "$rejected_log"
    ! grep -Eq 'REPORT: (Import succeeded|Save succeeded)' "$rejected_log" || exit 1
    cmp -- "$run_dir/profile-export.bin" "$run_dir/profile-export-sentinel.bin"
    printf 'PASS: Ghidra 12.2 companion key and export paths (no approval; no overwrite)\n'
    # Retest remembered settings independently of file paths.
    sed -i '/^trustedPublicKeyFile=/d; /^symmetricKeyFile=/d; /^exportDecryptedImage=/d' "$profile_image.ghidra-wolfboot.properties"
    check_profile_import profile-save aes256 "$profile_image" -loader-remember true
    rm -- "$profile_image.ghidra-wolfboot.properties"
    check_profile_import profile-recall aes256 "$profile_image" -loader-remember false
    run_headless 'profile-plaintext' "$run_dir/profile-plaintext.log" \
        'CheckWolfBootArchitecture\.java> PASS: wolfBoot signature import VERIFIED([[:space:]]+\(GhidraScript\))?[[:space:]]*$' \
        "$run_dir" wolfboot-profile-plaintext -import "$fixture_dir/riscv32-signed.bin" \
        -loader-publicKey "$fixture_dir/riscv32-signed-public.bin" \
        -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java \
        "$fixture_dir/riscv32-signed.bin" RISCV:LE:32:default 0x10000 130000006f000000 4 \
        VERIFIED 9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e \
        -postScript CheckWolfBootArchitecture.java discovery \
        "$fixture_dir/riscv32-aes256-encrypted.bin" "$profile_image"
    grep -Fq 'PASS: wolfBoot configured loader discovery, fallback and manual override' "$run_dir/profile-plaintext.log" || {
        echo 'FAIL: configured loader discovery regression' >&2; exit 1;
    }
    printf 'PASS: Ghidra 12.2 auto cipher, companion and remembered import settings\n'
    grep -Fq 'PASS: wolfBoot companion key defaults survive Options editor' "$run_dir/profile-plaintext.log" || {
        echo 'FAIL: companion editor key regression' >&2; exit 1;
    }
    printf 'PASS: Ghidra 12.2 automatic format and language selection\n'
    compiled="$fixture_dir/compiled-riscv"
    compiled_cipher="$compiled/telemetry-aes256-encrypted.bin"
    run_headless 'compiled-riscv' "$run_dir/compiled-riscv.log" \
        'CheckWolfBootArchitecture\.java> PASS: wolfBoot compiled RISC-V encrypted firmware([[:space:]]+\(GhidraScript\))?[[:space:]]*$' \
        "$run_dir" wolfboot-compiled-riscv -import "$compiled_cipher" \
        -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java compiled \
        "$compiled/telemetry-signed.bin" "$compiled/telemetry-payload.bin" "$compiled_cipher" "$compiled/telemetry-public.bin" true false
    run_headless 'compiled-riscv-label-override' "$run_dir/compiled-riscv-label-override.log" \
        'CheckWolfBootArchitecture\.java> PASS: wolfBoot compiled RISC-V encrypted firmware([[:space:]]+\(GhidraScript\))?[[:space:]]*$' \
        "$run_dir" wolfboot-compiled-riscv-label-override -import "$compiled_cipher" \
        -loader-applyLabels false -loader-anchorLabels true \
        -noanalysis -deleteProject -postScript CheckWolfBootArchitecture.java compiled \
        "$compiled/telemetry-signed.bin" "$compiled/telemetry-payload.bin" "$compiled_cipher" "$compiled/telemetry-public.bin" false true
    printf 'PASS: wolfBoot compiled RISC-V encrypted firmware\n'
fi

# Ghidra can return exit zero after rejecting an input. Require the specific
# failure and import-failed marker, and no saved program or exported plaintext.
reject_native_encrypted() {
    local name=$1 ciphertext=$2 key=$3 public_key=$4 reason=$5
    local output="$run_dir/$name-export.bin" log="$run_dir/$name.log" status=0
    "$analyzer" "$run_dir" "wolfboot-$name" -import "$ciphertext" \
        -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc \
        -loader-headerSize 256 -loader-payloadAddress 0x10000 -loader-entryAddress 0x10000 \
        -loader-executable true -loader-decryptMode aes256 -loader-decryptKey "$key" \
        -loader-publicKey "$public_key" -loader-decryptedImage "$output" \
        -noanalysis -deleteProject >"$log" 2>&1 || status=$?
    if ! grep -Fq 'REPORT: Import failed for file:' "$log" || ! grep -Fq "$reason" "$log" ||
        grep -Eq 'REPORT: (Import succeeded|Save succeeded)' "$log" || [[ -e "$output" ]]; then
        tail -n 30 "$log" >&2
        printf 'FAIL: %s (exit %s). Log: %s\n' "$name" "$status" "$log" >&2
        return 1
    fi
    printf 'PASS: wolfBoot native encrypted rejection %s (log: %s)\n' "$name" "$log"
}
reject_native_encrypted native-wrong-key "$manual_aes" \
    "$run_dir/aes256-wrong-test-key.bin" "$fixture_dir/riscv32-signed-public.bin" 'Decrypted WOLF magic missing'
reject_native_encrypted native-wrong-public "$manual_aes" \
    "$fixture_dir/aes256-test-key.bin" "$fixture_dir/ed25519-test-public.bin" 'Authenticity: KEY_MISMATCH'
reject_native_encrypted native-corrupt-signature "$run_dir/aes256-corrupt-signature.bin" \
    "$fixture_dir/aes256-test-key.bin" "$fixture_dir/riscv32-signed-public.bin" 'Authenticity: INVALID_SIGNATURE'
reject_native_encrypted native-tampered-payload "$run_dir/aes256-tampered-payload.bin" \
    "$fixture_dir/aes256-test-key.bin" "$fixture_dir/riscv32-signed-public.bin" 'Integrity: MISMATCH'
printf 'PASS: all native wolfBoot encrypted import regressions\nLogs: %s\n' "$run_dir"
