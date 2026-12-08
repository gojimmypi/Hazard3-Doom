#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# File: test-readthedocs.sh
# Path: scripts/test-readthedocs.sh
#
# Project: Hazard3-Doom
# Purpose: Test the Sphinx / Read the Docs documentation locally.
#
# SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------

set -Eeuo pipefail

# Verify this script against the recorded inventory without blocking normal execution.
"$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)/inventory.sh" \
    --check-file "${BASH_SOURCE[0]}" || true

SCRIPT_DIR="$(
    cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null 2>&1
    pwd -P
)"
readonly SCRIPT_DIR

REPO_ROOT="$(git -C "${SCRIPT_DIR}" rev-parse --show-toplevel)"
readonly REPO_ROOT
readonly DOCS_DIR="${REPO_ROOT}/docs"
readonly REQUIREMENTS_FILE="${DOCS_DIR}/requirements.txt"
readonly RTD_CONFIG="${REPO_ROOT}/.readthedocs.yaml"
readonly BUILD_ROOT="${REPO_ROOT}/build/readthedocs"

# Sphinx 9 requires Python 3.12+. Python 3.10 can still provide a very useful
# local preflight build with the newest Sphinx branch that supports it.
readonly PY310_SPHINX_VERSION="8.1.3"

LANGUAGE="all"
RUN_LINKCHECK=0
CLEAN_OUTPUT=0
RECREATE_VENV=0
REQUIRE_RTD_PYTHON=0
RUN_BROWSER=0
SETUP_ONLY=0
QUICK=0

usage() {
    cat <<'EOF'
Usage:
  ./scripts/test-readthedocs.sh [options]

Run documentation regression tests and build the Hazard3-Doom Sphinx
documentation locally. Fail on test errors or Sphinx warnings.

Options:
  --language LANG       Build en, fr, hr, or all (default: all)
  --quick               One fresh parallel build per language (separate preview output)
  --linkcheck           Also check external links after the HTML build
  --setup-only          Prepare the documentation virtual environment without building
  --browser             Also test presentation with Playwright Chromium (optional)
  --clean               Remove previous HTML, doctrees, and linkcheck output
  --recreate-venv       Recreate the local documentation virtual environment
  --require-rtd-python  Require the Python major/minor from .readthedocs.yaml
  -h, --help            Show this help

Examples:
  ./scripts/test-readthedocs.sh
  ./scripts/test-readthedocs.sh --language en
  ./scripts/test-readthedocs.sh --quick --language en
  ./scripts/test-readthedocs.sh --clean
  ./scripts/test-readthedocs.sh --language en --linkcheck
  ./scripts/test-readthedocs.sh --browser
  ./scripts/test-readthedocs.sh --require-rtd-python

Normal mode is intended as a fast local preflight check. If the local Python
is older than the Read the Docs Python version, the script uses a compatible
Sphinx release while preserving the rest of docs/requirements.txt.

Documentation regression tests run once before the HTML builds, including
when --language selects a single language. Glossary and translation parity
checks cover all languages. Each selected language is built from docs/ with
python -m sphinx, explicit language selection, and both serial and parallel
reading/writing, matching the hosted build invocation. Generated HTML is
checked for appearance and copy-code assets after every build. --browser
adds real browser checks (requires Playwright and Chromium in the docs venv;
see docs/README.md).

--quick retains all source and generated HTML checks but performs only a
parallel build. It writes to build/readthedocs/preview/ and shares the normal
virtual environment. All builds are fresh to avoid stale translations.

Use --require-rtd-python when Read the Docs Python major/minor and pinned
package parity are required. The Python patch version may differ.
The virtual environment path is printed during execution.


Output:
  build/readthedocs/html/<language>/
  build/readthedocs/linkcheck/<language>/
  build/readthedocs/preview/html/<language>/ (--quick)
EOF
}

die() {
    printf '[FAIL] %s\n' "$*" >&2
    exit 1
}

info() {
    printf '[INFO] %s\n' "$*"
}

warn() {
    printf '[WARN] %s\n' "$*" >&2
}

pass() {
    printf '[PASS] %s\n' "$*"
}

while (($# > 0)); do
    case "$1" in
        --language)
            (($# >= 2)) || die "--language requires an argument"
            LANGUAGE="$2"
            shift 2
            ;;
        --quick)
            QUICK=1
            shift
            ;;
        --linkcheck)
            RUN_LINKCHECK=1
            shift
            ;;
        --setup-only)
            SETUP_ONLY=1
            shift
            ;;
        --browser)
            RUN_BROWSER=1
            shift
            ;;
        --clean)
            CLEAN_OUTPUT=1
            shift
            ;;
        --recreate-venv)
            RECREATE_VENV=1
            shift
            ;;
        --require-rtd-python)
            REQUIRE_RTD_PYTHON=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            die "Unknown option: $1"
            ;;
    esac
done

case "${LANGUAGE}" in
    en|fr|hr|all)
        ;;
    *)
        die "Unsupported language '${LANGUAGE}'. Use en, fr, hr, or all."
        ;;
esac

if ((SETUP_ONLY && (QUICK || CLEAN_OUTPUT || RUN_LINKCHECK || RUN_BROWSER))); then
    die '--setup-only cannot be combined with build, clean, linkcheck or browser options.'
fi

if ((QUICK)); then
    OUTPUT_ROOT="${BUILD_ROOT}/preview"
    BUILD_JOBS=(auto)
else
    OUTPUT_ROOT="${BUILD_ROOT}"
    BUILD_JOBS=(1 auto)
fi
readonly OUTPUT_ROOT
readonly BUILD_JOBS

[[ -f "${RTD_CONFIG}" ]] ||
    die "Missing Read the Docs configuration: ${RTD_CONFIG}"
[[ -f "${DOCS_DIR}/conf.py" ]] ||
    die "Missing Sphinx configuration: ${DOCS_DIR}/conf.py"
[[ -f "${REQUIREMENTS_FILE}" ]] ||
    die "Missing documentation requirements: ${REQUIREMENTS_FILE}"

RTD_PYTHON="$(
    awk '
        /^[[:space:]]*tools:[[:space:]]*$/ {
            in_tools = 1
            next
        }
        in_tools && /^[^[:space:]]/ {
            in_tools = 0
        }
        in_tools && /^[[:space:]]*python:[[:space:]]*/ {
            line = $0
            sub(/^[[:space:]]*python:[[:space:]]*/, "", line)
            gsub(/["'\'']/, "", line)
            sub(/[[:space:]]*#.*/, "", line)
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", line)
            print line
            exit
        }
    ' "${RTD_CONFIG}"
)"

[[ -n "${RTD_PYTHON}" ]] ||
    die "Could not determine build.tools.python from ${RTD_CONFIG}"

readonly RTD_PYTHON

if command -v "python${RTD_PYTHON}" >/dev/null 2>&1; then
    PYTHON="$(command -v "python${RTD_PYTHON}")"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
    PYTHON="$(command -v python)"
else
    die "Python 3 is required."
fi
readonly PYTHON

LOCAL_PYTHON="$(
    "${PYTHON}" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'
)"
readonly LOCAL_PYTHON

if ((REQUIRE_RTD_PYTHON)) && [[ "${LOCAL_PYTHON}" != "${RTD_PYTHON}" ]]; then
    die "Read the Docs uses Python ${RTD_PYTHON}; local Python is ${LOCAL_PYTHON}."
fi

readonly VENV_DIR="${BUILD_ROOT}/.venv-python${LOCAL_PYTHON}"
readonly VENV_PYTHON="${VENV_DIR}/bin/python"
readonly COMPAT_REQUIREMENTS="${BUILD_ROOT}/requirements-python${LOCAL_PYTHON}.txt"
readonly REQUIREMENTS_STAMP="${BUILD_ROOT}/.requirements-python${LOCAL_PYTHON}.sha256"

mkdir -p "${BUILD_ROOT}"

if ((RECREATE_VENV)); then
    info "Removing local documentation virtual environment"
    rm -rf -- "${VENV_DIR}"
    rm -f -- "${REQUIREMENTS_STAMP}"
fi

if ((CLEAN_OUTPUT)); then
    info "Removing previous documentation build output"
    rm -rf -- \
        "${OUTPUT_ROOT}/html" \
        "${OUTPUT_ROOT}/doctrees" \
        "${OUTPUT_ROOT}/linkcheck"
fi

if [[ ! -x "${VENV_PYTHON}" ]]; then
    info "Creating Python ${LOCAL_PYTHON} virtual environment: ${VENV_DIR}"

    if ! "${PYTHON}" -m venv "${VENV_DIR}"; then
        die "Could not create the virtual environment. On Ubuntu, install python${LOCAL_PYTHON}-venv."
    fi
fi

EFFECTIVE_REQUIREMENTS="${REQUIREMENTS_FILE}"
BUILD_MODE="Read the Docs parity"

if [[ "${LOCAL_PYTHON}" != "${RTD_PYTHON}" ]]; then
    BUILD_MODE="local compatibility"
    warn "Local Python is ${LOCAL_PYTHON}; Read the Docs uses Python ${RTD_PYTHON}."
    warn "Using local compatibility mode for fast Sphinx/RST validation."

    case "${LOCAL_PYTHON}" in
        3.10|3.11)
            awk -v sphinx_version="${PY310_SPHINX_VERSION}" '
                BEGIN {
                    replaced = 0
                }
                /^[[:space:]]*[Ss]phinx([<>=!~].*)?[[:space:]]*$/ {
                    print "Sphinx==" sphinx_version
                    replaced = 1
                    next
                }
                {
                    print
                }
                END {
                    if (!replaced) {
                        print "Sphinx==" sphinx_version
                    }
                }
            ' "${REQUIREMENTS_FILE}" >"${COMPAT_REQUIREMENTS}"

            EFFECTIVE_REQUIREMENTS="${COMPAT_REQUIREMENTS}"
            ;;
        3.12|3.13|3.14)
            # Newer Python uses the pinned requirements, but is not RTD parity.
            ;;
        *)
            die "No compatibility Sphinx version is configured for Python ${LOCAL_PYTHON}."
            ;;
    esac
fi

readonly EFFECTIVE_REQUIREMENTS
readonly BUILD_MODE

requirements_hash="$(
    "${VENV_PYTHON}" - "${EFFECTIVE_REQUIREMENTS}" <<'PY'
import hashlib
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
print(hashlib.sha256(path.read_bytes()).hexdigest())
PY
)"

installed_hash=""
if [[ -f "${REQUIREMENTS_STAMP}" ]]; then
    installed_hash="$(<"${REQUIREMENTS_STAMP}")"
fi

if [[ "${requirements_hash}" != "${installed_hash}" ]] ||
    ! "${VENV_PYTHON}" -m sphinx --version >/dev/null 2>&1; then
    info "Installing documentation requirements"
    "${VENV_PYTHON}" -m pip install \
        --disable-pip-version-check \
        -r "${EFFECTIVE_REQUIREMENTS}"
    printf '%s\n' "${requirements_hash}" >"${REQUIREMENTS_STAMP}"
else
    pass "Documentation requirements are already installed"
fi

actual_python="$(
    "${VENV_PYTHON}" -c 'import platform; print(platform.python_version())'
)"
actual_sphinx="$("${VENV_PYTHON}" -m sphinx --version)"
actual_docutils="$("${VENV_PYTHON}" -c 'import docutils; print(docutils.__version__)')"

info "Build mode: ${BUILD_MODE}"
info "Read the Docs Python: ${RTD_PYTHON}"
info "Local Python: ${actual_python}"
info "Sphinx: ${actual_sphinx}"
info "Docutils: ${actual_docutils}"
info "Virtual environment Python: ${VENV_PYTHON}"

if [[ "${BUILD_MODE}" == "local compatibility" ]]; then
    warn "This catches normal RST, reference, directive, image, and Sphinx warning failures."
    warn "It is not a byte-for-byte reproduction of the hosted Sphinx 9 build."
fi

if ((SETUP_ONLY)); then
    pass 'Documentation virtual environment is ready; no HTML build requested.'
    exit 0
fi

git_identifier="$(
    git -C "${REPO_ROOT}" symbolic-ref --quiet --short HEAD 2>/dev/null ||
        git -C "${REPO_ROOT}" rev-parse --short HEAD
)"
readonly git_identifier

if [[ "${LANGUAGE}" == "all" ]]; then
    languages=(en fr hr)
else
    languages=("${LANGUAGE}")
fi
readonly languages

run_documentation_tests() {
    printf '\n=== Documentation regression tests ===\n'

    [[ -f "${DOCS_DIR}/tests/test_glossary.py" ]] ||
        die "Missing glossary regression tests: ${DOCS_DIR}/tests/test_glossary.py"

    # Use the same interpreter and Sphinx version as the documentation builds.
    # Discover all documentation tests, including future test modules.
    [[ -f "${DOCS_DIR}/tests/test_language_imports.py" ]] ||
        die "Missing language import regression tests: ${DOCS_DIR}/tests/test_language_imports.py"

    if ! (
        cd -- "${DOCS_DIR}"
        PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
            -s tests -p 'test_*.py' -v
    ); then
        die "Documentation regression tests failed."
    fi

    pass "Documentation regression tests"
    if ((RUN_BROWSER)); then
        "${VENV_PYTHON}" -c 'import playwright' >/dev/null 2>&1 ||
            die "Install Playwright and Chromium in the documentation venv; see docs/README.md."
        "${VENV_PYTHON}" "${DOCS_DIR}/tests/browser_presentation.py"
    fi
}

build_language() {
    local lang="$1"
    local output_dir="${OUTPUT_ROOT}/html/${lang}"
    local doctree_dir="${OUTPUT_ROOT}/doctrees/${lang}"

    local jobs
    for jobs in "${BUILD_JOBS[@]}"; do
        printf '\n=== Read the Docs HTML build: %s (-j %s) ===\n' "${lang}" "${jobs}"

        rm -rf -- "${output_dir}" "${doctree_dir}"
        mkdir -p "${output_dir}" "${doctree_dir}"

        # Match the hosted working directory, Python entry point, explicit
        # language override and parallel options. Never hide namespace imports
        # with Python's safe-path option or a different working directory.
        (
            cd -- "${DOCS_DIR}"
            # Local outputs are sibling language directories without version folders.
            H3_DOCS_LOCAL_LAYOUT=1 \
            READTHEDOCS=True \
            READTHEDOCS_LANGUAGE="${lang}" \
            READTHEDOCS_VERSION="${READTHEDOCS_VERSION:-latest}" \
            READTHEDOCS_GIT_IDENTIFIER="${READTHEDOCS_GIT_IDENTIFIER:-${git_identifier}}" \
            READTHEDOCS_CANONICAL_URL="${READTHEDOCS_CANONICAL_URL:-https://hazard3-doom.readthedocs.io/${lang}/latest/}" \
                "${VENV_PYTHON}" -m sphinx \
                -T -E -W --keep-going -j "${jobs}" -b html \
                -d "${doctree_dir}" -D "language=${lang}" . "${output_dir}"
        )
        pass "HTML build: ${lang} (-j ${jobs})"
        "${VENV_PYTHON}" "${DOCS_DIR}/tests/test_presentation.py" --html-dir "${output_dir}"
    done
    if ((RUN_BROWSER)); then
        "${VENV_PYTHON}" "${DOCS_DIR}/tests/browser_presentation.py" --html-dir "${output_dir}"
    fi
    info "Open: ${output_dir}/index.html"
}

linkcheck_language() {
    local lang="$1"
    local output_dir="${OUTPUT_ROOT}/linkcheck/${lang}"
    local doctree_dir="${OUTPUT_ROOT}/doctrees/linkcheck-${lang}"

    printf '\n=== External link check: %s ===\n' "${lang}"

    rm -rf -- "${output_dir}" "${doctree_dir}"
    mkdir -p "${output_dir}" "${doctree_dir}"

    (
        cd -- "${DOCS_DIR}"
        H3_DOCS_LOCAL_LAYOUT=1 \
        READTHEDOCS=True \
        READTHEDOCS_LANGUAGE="${lang}" \
        READTHEDOCS_VERSION="${READTHEDOCS_VERSION:-latest}" \
        READTHEDOCS_GIT_IDENTIFIER="${READTHEDOCS_GIT_IDENTIFIER:-${git_identifier}}" \
        READTHEDOCS_CANONICAL_URL="${READTHEDOCS_CANONICAL_URL:-https://hazard3-doom.readthedocs.io/${lang}/latest/}" \
            "${VENV_PYTHON}" -m sphinx \
            -T -E -W --keep-going -j auto -b linkcheck \
            -d "${doctree_dir}" -D "language=${lang}" . "${output_dir}"
    )

    pass "External link check: ${lang}"
}

printf '=== Local Read the Docs test ===\n'
printf 'Repository: %s\n' "${REPO_ROOT}"
printf 'Configuration: %s\n' "${RTD_CONFIG}"
printf 'Requirements: %s\n' "${EFFECTIVE_REQUIREMENTS}"
printf 'Git identifier: %s\n' "${git_identifier}"
printf 'Output root: %s\n' "${OUTPUT_ROOT}"

run_documentation_tests

for lang in "${languages[@]}"; do
    build_language "${lang}"
done

if ((RUN_LINKCHECK)); then
    for lang in "${languages[@]}"; do
        linkcheck_language "${lang}"
    done
fi

printf '\n'
pass "Local Read the Docs test completed successfully"
