# Hazard3-Doom Read the Docs source

This directory contains the Sphinx documentation for Hazard3-Doom.

See [app.readthedocs.org/dashboard](https://app.readthedocs.org/dashboard/) for publishing status.

## FPGA sweep configuration

See [Timing and Seed Sweeps](reference/timing-sweeps.rst) for the current
GitHub workflow inputs, board and FPGA part defaults, physical clocks,
preflight, monthly dispatch, and toolchain history. See the
[scripts README](../scripts/README.md) for local Bash commands and overrides.
The [SERV bootloader sweep](bootloader-sweep.md) is a separate workflow.

## Local build

On Windows, run the documentation build from WSL/Ubuntu. The commands below
are Bash/Linux commands, not PowerShell or `cmd.exe` commands.

From the repository root, use the same test script as GitHub Actions:

```bash
./scripts/test-readthedocs.sh --clean
```

The script creates its virtual environment under
`build/readthedocs/.venv-python<major.minor>/` and prints the actual Python
executable path and dependency versions. It runs the regression tests and
fresh serial and parallel HTML builds for English, French, and Croatian.
Open `build/readthedocs/html/en/index.html`.

For everyday editing and visual checks, use the quick preview script from
WSL/Ubuntu Bash:

```bash
./scripts/preview-docs.sh
./scripts/preview-docs.sh --language fr
./scripts/preview-docs.sh --language all --port 0
./scripts/preview-docs.sh --build-only
./scripts/preview-docs.sh --serve-only
./scripts/preview-docs.sh --serve-only --full-output --language all
```

The preview runs all source regression tests and generated HTML checks, but
only one fresh parallel build per selected language (English by default).
It shares the existing documentation virtual environment and writes to
`build/readthedocs/preview/html/`, separately from the full test output.
It serves HTTP on loopback port 8765 by default and attempts to open the
Windows default browser under WSL (or the desktop browser on native Linux).
Use `--port 0` for an available port, `--no-open` to open the printed URL
manually, or `--build-only` to skip serving. Use `--serve-only` to view existing
HTML immediately without tests, dependency installation or builds. This uses
the preview output if present, otherwise the full test output. Add
`--full-output` to explicitly serve the full test output. A missing requested
language is reported rather than silently rebuilt. The server does not combine
outputs from different build trees. To preview all three current translations,
build once with `--language all`, then use `--serve-only --language all`.
The root URL redirects to the requested language. The server prints the URLs
of all built languages and serves generated files byte-for-byte, without
injecting or rewriting HTML, CSS or JavaScript. Use the printed language URLs
for local navigation. Read the Docs can add its own language/version controls
on the hosted site; the preview server does not imitate these controls.

Local HTTP responses disable caching for visual checks. Stop with Ctrl+C,
edit the source, and rerun the build when source changes need to be rendered.
Serve-only mode does not rebuild or automatically reflect source edits.
No Playwright installation is required. The equivalent
build-only command is `./scripts/test-readthedocs.sh --quick --language en`.
Use the full test script before committing; quick mode does not exercise
serial reading/writing.

For hosted Python major/minor and pinned dependency parity, use:

```bash
./scripts/test-readthedocs.sh --require-rtd-python --clean
```

Read the Docs uses Python 3.12 as specified in `.readthedocs.yaml`. If that
interpreter is unavailable, the normal test command can use a supported
older Python with compatible Sphinx and Docutils versions. The strict
parity command fails instead of silently falling back.

The hosted build runs `python -m sphinx` from `docs/` with an explicit
`-D language=<code>` and `-j auto`. Run tests with that working directory and
entry point: otherwise Python may not expose the same namespace-package
collision as the hosted build. `conf.py` removes the documentation source
root from the Python import path while retaining the `_ext/` directory.
The existing `fr/` and `hr/` translation source paths are unchanged.


## Build identification

Every themed HTML page includes a small footer with its UTC build time and
12-character Git commit ID (the full ID is available on hover). This identifies
the Sphinx build, not the last edit or the time the page was published. The
same Sphinx template is used locally and on Read the Docs. A modified Git
working tree is labeled as such; if Git is unavailable, the hosted commit hash
is used when available and the working-tree status is reported as unknown.
An unavailable commit is not replaced with a branch name or an invented hash.
Serve-only mode preserves the metadata from the existing build unchanged.

## Appearance and code samples

The navigation header has three appearance buttons: Light, Dark, and System
(the default). System follows the browser/OS color preference, including live
changes. An explicit selection overrides it and is stored in local storage for
this browser and site origin, including language/version pages on the same
origin. Separate Read the Docs hostnames have separate preferences. If storage
is blocked, the controls still work for the current page. Local `file://`
behavior is browser-dependent. On narrow screens, open the navigation menu to
find the controls. Printed pages use the light theme and omit the controls.

Every rendered block-level code sample has a copy icon above its scrollable
area. Click it or focus it and press Enter/Space. A confirmation appears only
if copying succeeds. The copy preserves the rendered sample's whitespace,
indentation, blank lines, prompts and output, but excludes decorative line
numbers. Inline code is unchanged. Review copied commands before running them;
some examples intentionally include prompts, output, or multiple commands.
If the browser denies clipboard access and the local fallback also fails,
select the sample manually. JavaScript-disabled pages remain readable and
manually selectable with the original light theme. No external service or
additional documentation-build package is needed.

The shared implementation is in `_templates/layout.html`,
`_static/presentation.css`, and `_static/presentation.js`. The template loads
JavaScript in the head to resolve the preference before the body is rendered.
The language of the rendered HTML selects English, French, or Croatian labels.
The stock RTD theme and existing glossary integration are retained.

### Presentation regression tests

The normal local test command automatically checks the configuration and
verifies that every generated HTML page loads both local assets exactly once,
including nested pages and the search page, in each serial/parallel build.
This adds no browser dependency to the standard build or publishing workflow.

For interaction tests, install Playwright and its Chromium browser into the
existing documentation virtual environment. Run these commands from the
repository root in WSL/Ubuntu Bash. Substitute the Python executable printed
by `test-readthedocs.sh` (the example below uses local Python 3.10):

```bash
./scripts/test-readthedocs.sh --language en
VENV_PYTHON=build/readthedocs/.venv-python3.10/bin/python
"$VENV_PYTHON" -m pip install playwright
"$VENV_PYTHON" -m playwright install --with-deps chromium
./scripts/test-readthedocs.sh --browser --clean
```

`--browser` requires the optional browser installation and fails if a browser
check fails. It runs the fixture suite once and a generated-site smoke test
for each selected language after its parallel build. The fixture checks
appearance, keyboard controls, saved preference, language labels, print mode,
real clipboard contents, fallback/failure handling, blocked storage and
JavaScript-disabled readability. The site test checks the Renode walkthrough,
glossary, compatibility table, nested paths and mobile navigation. The tests
serve the files on a temporary loopback HTTP port (no external server).

To test the shared assets alone in an environment with HTTP or clipboard
restrictions, the optional `--in-memory` mode uses mocked storage and
clipboard APIs. It is not a replacement for the real-site/clipboard test.

```bash
"$VENV_PYTHON" docs/tests/browser_presentation.py --in-memory
```

A manual visual check is still recommended: compare light and dark views on
Read the Docs, open a glossary tooltip, inspect warnings, highlighted code,
tables, long scrollable samples and the mobile menu, and copy a sample into
a plain text editor. The RTD-hosted flyout is independently styled by the
hosting service; the project controls do not modify its internals.

## What's New history

Maintain the English, French and Croatian activity logs together. Each date
has a stable `whats-new-YYYY-MM-DD` anchor and each major topic has a stable
`whats-new-YYYY-MM-DD-NN` anchor. Do not renumber existing topics. Preserve
historical source commit comments and documentation links. The Project
Overview toctree uses depth 3 to display the topics beneath their dates.
On every documentation page the What's New navigation branch has expanded
date groups by default when the branch is opened. The sidebar provides
Expand all and Collapse all controls and independent date toggles. Selecting
or scrolling to a different topic within What's New does not collapse the
other dates. Closing the entire branch hides its controls and topics; other
navigation branches retain the stock behavior. Without JavaScript the standard
Sphinx hierarchy remains available.

When adding entries, update the history baseline after updating all three
languages. From the repository root in WSL/Ubuntu Bash:

```bash
python3 docs/tests/test_whats_new.py --update-baseline
```

The update command refuses to remove existing protected dates, topics,
entries, links or source commit comments, or to accept mismatched translations.
Review the baseline diff along with the activity logs. The standard test
script checks source history and translation parity and verifies the generated
What's New menu and anchor targets after each HTML build.

## Localization

Hazard3-Doom uses Read the Docs projects with [multiple languages](https://docs.readthedocs.com/platform/latest/localization.html):

> Each language must have its own project on Read the Docs. You will choose one to be the parent project, and add each of the other projects as "Translations" of the parent project.

Create each translation project from the same repository and branch, with a language suffix in the Read the Docs project name, for example `-hr` or `-fr`.

Add each new project as a [translation](./images/readthedocs-add-translation.png) of the English parent project. The [Croatian project setup](./images/readthedocs-localization-project.png) is an example.

Build the Croatian documentation with:

```bash
./scripts/test-readthedocs.sh --language hr --clean
```

Build the French documentation with:

```bash
./scripts/test-readthedocs.sh --language fr --clean
```

Open `build/readthedocs/html/hr/index.html` or `build/readthedocs/html/fr/index.html`.

The repository-root `.readthedocs.yaml` is the build configuration used by Read the Docs. Each translated Read the Docs project should use its matching language and be linked as a translation of the English project. All language projects can use the same repository and branch; `docs/conf.py` selects the translated source tree from `READTHEDOCS_LANGUAGE`.

There was no `.readthedocs.yaml` file for the [0.1.0 Release](https://github.com/ulx3s/Hazard3-Doom/releases/tag/0.1.0) so
the `readthedocs` build will fail for that version.

### Language-scoped search

Each generated Sphinx build is already language-scoped: `docs/conf.py` excludes the physical `fr/` and `hr/` source trees from normal discovery, then substitutes only the translated source selected by `READTHEDOCS_LANGUAGE`. The built-in Sphinx `searchindex.js` therefore contains only the current language.

Read the Docs Server Side Search is a separate service and overrides Sphinx search when its search UI is enabled. With separate Read the Docs projects linked as translations, that can expose results outside the language represented by the current Sphinx build. For Hazard3-Doom, search results should remain local to the current language.

For the English parent and every translation project:

1. Open the Read the Docs dashboard for that project.
2. Open **Settings** -> **Search**.
3. Disable **Enable search modal**.
4. Rebuild the active version.
5. Verify searches independently under `/en/latest/`, `/fr/latest/`, and `/hr/latest/`.

This intentionally keeps the Read the Docs translation/version flyout while using the per-build Sphinx search index for documentation search. The current `.readthedocs.yaml` schema exposes server-side search ranking and ignore rules, but does not provide a repository setting for the dashboard search-modal toggle, so apply this setting to each language project.

Translated human-language prose under `docs/<language>/` is UTF-8 and should use the native characters required by that language. Keep source code, scripts, CI, filenames, command literals, identifiers, paths, protocol strings, and other machine-facing text unchanged unless the underlying interface itself changes.

## Contributing

See the [Contributing Documentation](https://hazard3-doom.readthedocs.io/en/latest/contributing.html).

## ULX3S Chat and support

### Discord channel

- [https://discord.gg/qwMUk6W](https://discord.gg/qwMUk6W) (problems/question/general chat); [#hazard3-doom](https://discord.com/channels/690209441953480758/1546280673822642186)

### Gitter channel

- [https://gitter.im/ulx3s/Lobby](https://gitter.im/ulx3s/Lobby) (Focused on development)

### Email

- [ulx3s.fpga@gmail.com](mailto:ulx3s.fpga@gmail.com) (If you do not use chats)

## Glossary links and previews

`glossary.rst` is the authoritative English glossary. The `fr/glossary.rst`
and `hr/glossary.rst` sources retain the same term keys. Localized definitions
are preferred; untranslated definitions are explicitly marked in English.
Use native Sphinx `:term:` references for ambiguous terms or links inside
markup excluded by the automatic linker.

The local extension `_ext/glossary_autolink.py` adds links during HTML writing,
without editing any documentation source. It uses parsed glossary targets
and first-paragraph definitions rather than a second tooltip dictionary.
The first eligible occurrence of a term per page is linked; explicit glossary
references count as occurrences, existing unrelated links are preserved,
and code, headings and paths are excluded. Longest matching phrases win;
acronyms and mixed-case names require exact case. A match cannot span multiple
inline formatting nodes. Common ambiguous words and short tokens are excluded
from automatic matching, but remain available through explicit `:term:` roles.
The `no-glossary` class suppresses automatic linking within an element.

For example, exclude a paragraph using native reStructuredText:

```rst
.. rst-class:: no-glossary

This paragraph intentionally uses ordinary prose without automatic links.
```

Configuration in `conf.py` controls automatic linking and previews:
`glossary_autolink_enabled`, `glossary_autolink_first_only`,
`glossary_autolink_tooltips`, `glossary_autolink_exclude`, and
`glossary_autolink_aliases` (localized spelling aliases) and
`glossary_autolink_exclude_pages` (Sphinx document names without `.rst`).
The default exclusions are defined in the extension. If overriding the term
list, extend the default rather than replacing it inadvertently.

Hover or focus a glossary link to preview its definition. Escape dismisses
the preview. Clicking or pressing Enter follows the link; touch users can
follow the link directly. With JavaScript disabled, the link still works and
the native title contains the preview. No external API, network request, or
additional Python dependency is required. The automatic linker is intentionally
limited to the HTML and dirhtml builders.

After modifying glossary entries, keep the language files synchronized and
run the glossary tests (Ubuntu/WSL Bash, from the repository root, with the
local documentation environment activated):

```bash
python3 -m unittest discover -s docs/tests -p 'test_glossary*.py' -v
```

Run the complete regression suite and serial/parallel language builds:

```bash
./scripts/test-readthedocs.sh --clean
```

Check a nested page, an existing hyperlink, a repeated term, a code example,
keyboard focus, and the glossary in each generated language. The automated
fixture test exercises real Sphinx-generated HTML, including a second build
following a glossary edit. Browser interaction should also be checked manually.
