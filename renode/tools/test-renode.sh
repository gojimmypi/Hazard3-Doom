#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
runner=${RENODE_TEST:-renode-test}
if ! command -v "$runner" >/dev/null 2>&1; then
    echo 'ERROR: renode-test not found. Install Renode and its Robot dependencies; or set RENODE_TEST.' >&2
    exit 1
fi
bash tools/build-probes.sh
mkdir -p results
# Extra arguments are forwarded to renode-test, e.g. --help or --filter.
"$runner" --results-dir "$root/results" "$@" "$root/tests/smoke.robot"
