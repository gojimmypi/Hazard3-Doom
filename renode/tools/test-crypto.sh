#!/usr/bin/env bash
# Verify host SHA-256 and Ed25519 operations, not guest wolfBoot authentication.
set -euo pipefail
umask 077
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
printf 'Hazard3-Doom OpenSSL test\n' > message.txt
expected=75e09258f9d66a679a80725378bfbfcfc507a574ebeb0f4420f738b46cbe3c65
actual=$(openssl dgst -sha256 -r message.txt)
if [[ ${actual%% *} != "$expected" ]]; then
    echo "FAIL: SHA-256 known-answer test: $actual" >&2
    exit 1
fi
echo 'PASS: SHA-256 known-answer test'
# Ephemeral key, never a real firmware signing key. Nothing is retained.
openssl genpkey -algorithm ED25519 -out private.pem
openssl pkey -in private.pem -pubout -out public.pem
openssl pkeyutl -sign -rawin -inkey private.pem -in message.txt -out signature.bin
verify() {
    openssl pkeyutl -verify -rawin -pubin -inkey public.pem -in "$1" -sigfile "$2"
}
verify message.txt signature.bin
echo 'PASS: Ed25519 signature verification'
printf 'Hazard3-Doom OpenSSL tesT\n' > modified.txt
python3 - <<'PY'
from pathlib import Path
signature = bytearray(Path('signature.bin').read_bytes())
assert len(signature) == 64
signature[0] ^= 1
Path('modified.sig').write_bytes(signature)
PY
reject() {
    local result
    if verify "$1" "$2"; then
        echo "FAIL: Ed25519 accepted modified input: $1 $2" >&2
        return 1
    else
        result=$?
    fi
    if [[ $result != 1 ]]; then
        echo "FAIL: Unexpected OpenSSL exit status $result" >&2
        return 1
    fi
    echo "PASS: Ed25519 rejected modified input: $1 $2"
}
reject modified.txt signature.bin
reject message.txt modified.sig
# Check the original again to distinguish rejection from a broken verifier.
verify message.txt signature.bin
