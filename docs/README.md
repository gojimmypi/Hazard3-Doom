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
