# SPDX-License-Identifier: Apache-2.0
"""Validate the presentation assets and the generated HTML of every language."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

from test_whats_new import check_navigation

DOCS = Path(__file__).resolve().parents[1]
ASSETS = {"presentation.css": "link", "presentation.js": "script"}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.assets = {name: [] for name in ASSETS}
        self.in_head = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        attrs = dict(attrs)
        for name, expected_tag in ASSETS.items():
            if tag != expected_tag:
                continue
            value = attrs.get("href" if tag == "link" else "src", "")
            path = unquote(urlsplit(value).path)
            if Path(path).name == name:
                self.assets[name].append((value, self.in_head, attrs))

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


def check_page(path, output):
    page = Page(path.read_text(encoding="utf-8"))
    for name, entries in page.assets.items():
        if len(entries) != 1:
            raise AssertionError(f"{path}: expected one {name}, got {len(entries)}")
        url, in_head, attrs = entries[0]
        parts = urlsplit(url)
        target = (path.parent / unquote(parts.path)).resolve()
        if parts.netloc or parts.scheme or target != (output / "_static" / name).resolve() or not target.is_file():
            raise AssertionError(f"{path}: invalid local asset URL {url}")
        if not in_head or (name.endswith(".js") and ("defer" in attrs or "async" in attrs)):
            raise AssertionError(f"{path}: {name} must load in the head before rendering")


def check_output(output):
    output = output.resolve()
    for required in ("index.html", "walkthroughs/renode.html", "glossary.html", "search.html"):
        if not (output / required).is_file():
            raise AssertionError(f"Missing generated page: {output / required}")
    # Sphinx may copy HTML into asset directories; those are not themed pages.
    pages = sorted(p for p in output.rglob("*.html")
                   if not any(part.startswith("_") for part in p.relative_to(output).parts))
    for path in pages:
        check_page(path, output)
    print(f"[PASS] Presentation assets in {len(pages)} generated pages: {output}")
    check_navigation(output)


class PresentationTests(unittest.TestCase):
    def test_configuration(self):
        # conf.py intentionally modifies sys.path; restore it after the check.
        old_path = sys.path[:]
        try:
            config = runpy.run_path(str(DOCS / "conf.py"))
        finally:
            sys.path[:] = old_path
        self.assertIn("_templates", config["templates_path"])
        self.assertIn("_static", config["html_static_path"])
        self.assertIn("presentation.css", config["html_css_files"])
        self.assertNotIn("presentation.js", config.get("html_js_files", []))
        for name in ASSETS:
            self.assertTrue((DOCS / "_static" / name).is_file())
        template = (DOCS / "_templates/layout.html").read_text(encoding="utf-8")
        self.assertIn('{% extends "!layout.html" %}', template)
        self.assertIn("{{ super() }}", template)
        self.assertIn("{% block extrahead %}", template)
        self.assertIn("pathto('_static/presentation.js', 1)", template)

    def test_output_checker_detects_missing_duplicate_and_wrong_relative_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            (output / "_static").mkdir()
            for name in ASSETS:
                (output / "_static" / name).touch()
            page = output / "nested/page.html"
            page.parent.mkdir()
            good = ('<head><link rel="stylesheet" href="../_static/presentation.css">'
                    '<script src="../_static/presentation.js"></script></head>')
            page.write_text(good, encoding="utf-8")
            check_page(page, output)
            for bad in (good.replace("../_static/presentation.js", "_static/presentation.js"),
                        good.replace("<script", "<script defer"),
                        good.replace("</head>", '<script src="../_static/presentation.js"></script></head>'),
                        good.split("<script")[0] + "</head>"):
                page.write_text(bad, encoding="utf-8")
                with self.assertRaises(AssertionError):
                    check_page(page, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html-dir", type=Path)
    args = parser.parse_args()
    if args.html_dir:
        check_output(args.html_dir)
    else:
        unittest.main(argv=[sys.argv[0]])
