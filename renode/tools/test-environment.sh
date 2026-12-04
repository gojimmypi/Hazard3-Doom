#!/usr/bin/env bash
# Read-only host diagnostics plus an isolated cryptographic self-test.
# Never install packages, modify system libraries or use project signing keys.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
status=0
check() {
    local name=$1
    shift
    if "$@"; then
        printf 'PASS: %s\n' "$name"
    else
        printf 'FAIL: %s\n' "$name" >&2
        status=1
    fi
}
check 'Python' python3 --version
# Robot's CLI returns 251 for --version/--help, even when successful.
# Import the installed module instead; missing or broken imports still fail.
check 'Robot Framework' python3 -c 'import robot; print("Robot Framework", robot.__version__)'
check 'Python dependency consistency' python3 -m pip check
check 'Renode executable and runtime' "${RENODE:-renode}" --version
check 'Renode test runner available' command -v "${RENODE_TEST:-renode-test}"
# Portable Renode distributions include their own runtime; the SDK is optional.
if command -v dotnet >/dev/null 2>&1; then
    check '.NET host' dotnet --info
else
    echo 'INFO: Separate .NET installation not found (portable Renode may be used).'
fi
if cc=$(bash tools/build-probes.sh --print-compiler); then
    check 'RISC-V compiler' "$cc" --version
else
    status=1
fi
check 'OpenSSL' openssl version -a
check 'Host cryptographic smoke test' bash tools/test-crypto.sh
exit "$status"
