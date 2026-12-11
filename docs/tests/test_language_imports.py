# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Regression for Docutils importing translated source trees as modules."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

DOCS = Path(__file__).resolve().parents[1]


class LanguageImportTests(unittest.TestCase):
    def run_from_docs(self, code):
        # A fresh interpreter matters: a prior import can cache the wrong
        # namespace package in sys.modules or in Docutils' language cache.
        result = subprocess.run(
            [sys.executable, "-c", code], cwd=DOCS,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_source_trees_are_not_python_language_modules(self):
        self.run_from_docs("""
import importlib.machinery
import pathlib
import runpy
import sys

docs = pathlib.Path.cwd().resolve()
# Model python -m sphinx from docs/, including a dynamic cwd entry.
sys.path[:0] = [str(docs), ""]
runpy.run_path(str(docs / "conf.py"))
assert all(entry and pathlib.Path(entry).resolve() != docs for entry in sys.path), sys.path
assert str(docs / "_ext") in sys.path, sys.path
for code in ("hr", "fr"):
    spec = importlib.machinery.PathFinder.find_spec(code)
    if spec is not None:
        locations = spec.submodule_search_locations or ()
        assert docs / code not in [pathlib.Path(p).resolve() for p in locations], spec
""")

    @unittest.skipUnless(importlib.util.find_spec("docutils"), "Docutils is not installed")
    def test_croatian_contents_directive(self):
        self.run_from_docs("""
import runpy
from pathlib import Path

runpy.run_path(str(Path.cwd() / "conf.py"))
from docutils import core, nodes

# This is the directive that raised AttributeError in RTD build #36341439.
# Docutils may use English labels when Croatian is not available.
document = core.publish_doctree(
    "Document\\n========\\n\\n.. contents::\\n\\n"
    "First\\n-----\\n\\nText.\\n\\nSecond\\n------\\n\\nText.\\n",
    settings_overrides={"language_code": "hr"},
)
assert any(document.findall(nodes.topic)), document.pformat()
""")


if __name__ == "__main__":
    unittest.main()
