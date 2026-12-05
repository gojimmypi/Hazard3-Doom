#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Hazard3-Doom: quick local documentation tests and HTTP preview (WSL/Linux).
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(git -C "${SCRIPT_DIR}" rev-parse --show-toplevel)"
LANGUAGE=en
PORT=8765
OPEN_BROWSER=1
SERVE=1
CLEAN=0
BUILD=1
FULL_OUTPUT=0

usage() {
    cat <<'HELP'
Usage: ./scripts/preview-docs.sh [options]

Run all documentation regression tests, build the selected language(s) once
in parallel, validate generated HTML, then serve a local preview. No Playwright.

  --language en|fr|hr|all   Language(s) to build/open (default: en)
  --serve-only             Serve existing HTML; no tests or builds
  --full-output            With --serve-only, use full regression output
  --port PORT              Loopback HTTP port (default: 8765; 0 = automatic)
  --no-open                Do not launch the default browser
  --build-only             Build and test without starting the HTTP server
  --clean                  Clear all previous preview output first
  -h, --help               Show this help

Output: build/readthedocs/preview/html/<language>/
Press Ctrl+C to stop the preview server. After editing, run the script again.
For full serial/parallel validation, use scripts/test-readthedocs.sh --clean.
HELP
}

die() { printf '[FAIL] %s\n' "$*" >&2; exit 1; }

while (($#)); do
    case "$1" in
        --language) (($# >= 2)) || die "--language requires a value"; LANGUAGE="$2"; shift 2 ;;
        --port) (($# >= 2)) || die "--port requires a value"; PORT="$2"; shift 2 ;;
        --no-open) OPEN_BROWSER=0; shift ;;
        --build-only) SERVE=0; shift ;;
        --clean) CLEAN=1; shift ;;
        --serve-only) BUILD=0; shift ;;
        --full-output) FULL_OUTPUT=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) die "Unknown option: $1" ;;
    esac
done

case "${LANGUAGE}" in en|fr|hr|all) ;; *) die "Invalid language: ${LANGUAGE}" ;; esac

# Validate the port as one to five decimal digits before arithmetic.
# The 10# prefix forces base 10, preventing leading zeros from
# being interpreted as octal. Port 0 requests automatic allocation.
# Keep the checks separate to avoid ShellCheck SC2015.
[[ "${PORT}" =~ ^[0-9]{1,5}$ ]] || die "Invalid port: ${PORT}"
((10#${PORT} <= 65535)) || die "Invalid port: ${PORT}"
PORT=$((10#${PORT}))

if ((!BUILD)) && ((CLEAN || !SERVE)); then
    die "--serve-only cannot be combined with --clean or --build-only"
fi

if ((BUILD && FULL_OUTPUT)); then die "--full-output requires --serve-only"; fi

cd -- "${REPO_ROOT}"

OUTPUT="${REPO_ROOT}/build/readthedocs/preview/html"

if ((BUILD)); then
    args=(--quick --language "${LANGUAGE}")
    if ((CLEAN)); then args+=(--clean); fi
    bash "${SCRIPT_DIR}/test-readthedocs.sh" "${args[@]}"
else
    if ((FULL_OUTPUT)) || [[ ! -f "${OUTPUT}/en/index.html" && ! -f "${OUTPUT}/fr/index.html" && ! -f "${OUTPUT}/hr/index.html" ]]; then
        OUTPUT="${REPO_ROOT}/build/readthedocs/html"
    fi
    printf '[INFO] Serving existing HTML without rebuilding: %s\n' "${OUTPUT}"
fi

if ((!SERVE)); then exit 0; fi

# Bind before opening the browser; keep the server in the foreground. The
# standard library suffices, even when the docs venv uses a different Python.
command -v python3 >/dev/null 2>&1 || die "Python 3 is required for the preview server."
exec python3 "${SCRIPT_DIR}/preview-docs-server.py" "${OUTPUT}" "${PORT}" "${LANGUAGE}" "${OPEN_BROWSER}"
