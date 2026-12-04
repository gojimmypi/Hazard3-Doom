#!/usr/bin/env bash
# Run independent checks even if another fails; never simulate stale firmware.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
runner=${RENODE_TEST:-renode-test}
mkdir -p results
status=0
run_check() {
    local label=$1
    shift
    printf '\n=== %s ===\n' "$label"
    if "$@"; then
        echo "PASS: $label"
    else
        echo "FAIL: $label (see output above)" >&2
        status=1
        return 1
    fi
}
run_check 'Host environment' bash tools/test-environment.sh || true
run_check 'ELF validator regression' python3 -m unittest discover -s tests -p 'test_*.py' -v || true
run_check 'Firmware reproducibility' bash tools/test-reproducibility.sh || true
# Rebuild independently so a reproducibility failure cannot hide a simulator
# regression. The build removes stale outputs, and a failed build blocks Robot.
if run_check 'Fresh probe build' bash tools/build-probes.sh; then
    if command -v "$runner" >/dev/null 2>&1 && python3 -c 'import robot'; then
        # The installed release may write aggregate reports to the current
        # directory even when --results-dir is specified.
        # Remove only the known generated aggregate reports to prevent stale
        # results from passing validation after a runner failure or no-op.
        rm -f -- robot_output.xml log.html report.html
        if run_check 'Renode Robot suite' "$runner" --results-dir "$root/results" "$@" "$root/tests/smoke.robot"; then
            if (( $# == 0 )); then
                run_check 'Full Robot report' python3 tools/check-robot-results.py robot_output.xml || true
                for report in report.html log.html; do
                    run_check "Non-empty $report" test -s "$report" || true
                done
            else
                echo 'INFO: Custom Robot arguments supplied; full-suite report verification not performed.'
            fi
        fi
    else
        echo 'FAIL: Robot suite blocked; install Renode test requirements in the active Python environment.' >&2
        status=1
    fi
else
    echo 'FAIL: Robot suite blocked by probe build failure.' >&2
fi
if (( status == 0 )); then
    echo 'PASS: Renode regression suite'
else
    echo 'FAIL: Renode regression suite; review each failed or blocked check above.' >&2
fi
exit "$status"
