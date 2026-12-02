# -----------------------------------------------------------------------------
# File:        conf.py
# Path:        docs/conf.py
#
# Project:     Hazard3-Doom
# Purpose:     Configure Sphinx and Read the Docs builds, including translated
#              documentation source selection and HTML presentation.
#
# Copyright (c) 2026 gojimmypi
#
# Licensed under the Apache License, Version 2.0.
#
# SPDX-License-Identifier: Apache-2.0
#
# This software is provided under the terms of the applicable license.
# See LICENSES/Apache-2.0.txt for the complete license terms.
# See LICENSING.md for project licensing policy and scope.
# -----------------------------------------------------------------------------

import os
import sys
from datetime import datetime

project = "Hazard3-Doom"
author = "Hazard3-Doom contributors"
copyright = f"{datetime.now().year}, {author}"
release = os.environ.get("READTHEDOCS_VERSION", "develop")
version = release

hazard3_repo = "https://github.com/ulx3s/Hazard3"
hazard3_commit = "3c0aca063517bb7fdbe869019c984954c7dd5c97"
hazard3_upstream_repo = "https://github.com/Wren6991/Hazard3"
hazard3_upstream_commit = "8af992930f71a69b0e06c38734c1094f41a05ca0"

# Read the Docs runs ``python -m sphinx`` from docs/. Docutils may import a
# bare language name when it has no built-in language module. In that case
# docs/hr/ becomes a namespace package without the expected language labels.
# Keep the source directory off the Python import path; only _ext is needed.
# Also remove empty entries, which follow Sphinx's changes to the working
# directory. Do not change the translation source paths or published URLs.
# See https://sourceforge.net/p/docutils/bugs/522/
_docs_dir = os.path.realpath(os.path.dirname(__file__))
sys.path[:] = [
    entry for entry in sys.path
    if entry and os.path.realpath(entry) != _docs_dir
]
sys.path.insert(0, os.path.join(_docs_dir, "_ext"))
extensions = ["sphinx.ext.extlinks", "glossary_autolink"]

# Explicit :term: markup can still link ambiguous words.
glossary_autolink_enabled = True
glossary_autolink_first_only = True
glossary_autolink_tooltips = True

rst_epilog = f"""
.. |hazard3_commit| replace:: ``{hazard3_commit}``
.. |hazard3_upstream_commit| replace:: ``{hazard3_upstream_commit}``
"""

extlinks = {
    "hazard3-src": (
        f"{hazard3_repo}/blob/{hazard3_commit}/%s",
        "%s",
    ),
    "hazard3-tree": (
        f"{hazard3_repo}/tree/{hazard3_commit}%s",
        "%s",
    ),
    "hazard3-upstream-src": (
        f"{hazard3_upstream_repo}/blob/{hazard3_upstream_commit}/%s",
        "%s",
    ),
    "hazard3-upstream-tree": (
        f"{hazard3_upstream_repo}/tree/{hazard3_upstream_commit}%s",
        "%s",
    ),
}

extlinks_detect_hardcoded_links = True
templates_path = []
language = os.environ.get("READTHEDOCS_LANGUAGE", "en").lower().replace("-", "_")

# The special case exists because Sphinx has Croatian support for the generated
# documentation/UI language, but its HTML search index does not have a
# Croatian search stemmer. French and English do, so they don't need a fallback.
html_search_language = "en" if language == "hr" else language

translation_languages = {
    "fr": "French",
    "hr": "Croatian",
}
translation_language = language.split("_", 1)[0]
translation_name = translation_languages.get(translation_language)
# Language-specific spelling aliases point to the original glossary term IDs.
glossary_autolink_aliases = {
    "fr": {
        "empreinte cryptographique": "Digest",
        "empreinte": "Digest",
        "chiffrement": "Encryption",
        "déchiffrement": "Decryption",
        "texte chiffré": "Ciphertext",
        "texte clair": "Plaintext",
        "clé publique": "Public key",
        "clé privée": "Private key",
        "intégrité": "Integrity",
        "authenticité": "Authenticity",
        "démarrage sécurisé": "Secure boot",
        "circuit logique programmable": "FPGA",
    },
    "hr": {
        "kriptografski sažetak": "Digest",
        "sažetak": "Digest",
        "šifriranje": "Encryption",
        "dešifriranje": "Decryption",
        "šifrirani podaci": "Ciphertext",
        "nešifrirani podaci": "Plaintext",
        "javni ključ": "Public key",
        "privatni ključ": "Private key",
        "integritet": "Integrity",
        "autentičnost": "Authenticity",
        "potpis": "Signature",
        "sigurno pokretanje": "Secure boot",
        "programirljivo logičko polje": "FPGA",
    },
}.get(translation_language, {})
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    *[f"{code}/**" for code in translation_languages],
]


def _use_translated_source(app, docname, source):
    if translation_name is None:
        return

    translated = os.path.join(
        os.path.dirname(__file__), translation_language, f"{docname}.rst"
    )
    if not os.path.isfile(translated):
        # These new pages share the English source until translated.
        # All other documentation still requires a translated source.
        if docname in {
            "walkthroughs/index",
            "walkthroughs/wolfboot-blinky",
        }:
            return
        raise RuntimeError(
            f"Missing {translation_name} documentation source: {translated}"
        )

    app.env.note_dependency(translated)
    with open(translated, encoding="utf-8") as stream:
        source[0] = stream.read()


def setup(app):
    app.connect("source-read", _use_translated_source)

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "/")

html_theme_options = {
    "collapse_navigation": False,
    "sticky_navigation": True,
    "navigation_depth": 4,
    "includehidden": True,
    "titles_only": False,
}

html_context = {
    "display_github": True,
    "github_user": "ulx3s",
    "github_repo": "Hazard3-Doom",
    "github_version": os.environ.get("READTHEDOCS_GIT_IDENTIFIER", "main"),
    "conf_py_path": (
        f"/docs/{translation_language}/" if translation_name is not None else "/docs/"
    ),
}
