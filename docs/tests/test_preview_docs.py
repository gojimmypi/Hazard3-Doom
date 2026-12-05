# SPDX-License-Identifier: Apache-2.0
"""Check the local preview language routing without a Sphinx/browser dependency."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/preview-docs-server.py'
SPEC = importlib.util.spec_from_file_location('preview_docs_server', SCRIPT)
preview = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preview)

PAGE = ('<!doctype html><html><head><title>Docs</title></head><body>'
        '<div class="wy-side-nav-search" role="search">'
        '<a>Hazard3-Doom</a><div role="search">Search</div></div></body></html>')


class PreviewDocsTests(unittest.TestCase):
    def test_languages_and_matching_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('en/index.html', 'fr/index.html', 'en/user-guide/a.html', 'fr/user-guide/a.html'):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(PAGE, encoding='utf-8')
            self.assertEqual(preview.available_languages(root), ('en', 'fr'))
            rendered = preview.decorate_html(PAGE, root, Path('en/user-guide/a.html'))
            self.assertIn('href="/fr/user-guide/a.html"', rendered)
            self.assertIn('lang="en" aria-current="page"', rendered)
            self.assertIn('lang="hr" aria-disabled="true"', rendered)
            self.assertLess(rendered.index('Hazard3-Doom'), rendered.index('h3-local-languages" aria-label'))
            self.assertLess(rendered.index('h3-local-languages" aria-label'), rendered.index('<div role="search">'))
            self.assertEqual(preview.decorate_html(rendered, root, Path('en/user-guide/a.html')), rendered)
            self.assertEqual((root / 'en/user-guide/a.html').read_text(encoding='utf-8'), PAGE)
            (root / 'fr/user-guide/a.html').unlink()
            self.assertIn('href="/fr/index.html"', preview.decorate_html(PAGE, root, Path('en/user-guide/a.html')))

    def test_missing_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, 'No built documentation'):
                preview.make_server(root, 0, 'en')
            (root / 'en').mkdir()
            (root / 'en/index.html').touch()
            with self.assertRaisesRegex(ValueError, 'fr has not been built'):
                preview.make_server(root, 0, 'fr')
