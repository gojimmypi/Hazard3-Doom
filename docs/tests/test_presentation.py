# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Validate the presentation assets and the generated HTML of every language."""

import argparse
from datetime import datetime
import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import quote, unquote, urlsplit

from test_whats_new import Navigation, check_navigation, navigation_title

DOCS = Path(__file__).resolve().parents[1]
ASSETS = {"presentation.css": "link", "presentation.js": "script"}
VIDEO_HOSTS = {"youtu.be", "youtube.com", "www.youtube.com", "m.youtube.com"}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.assets = {name: [] for name in ASSETS}
        self.links = []
        self.in_head = False
        self.in_footer = False
        self.build_info = []
        self.test_site_banners = []
        self.test_site_links = []
        self.in_test_site = False
        self.build_times = []
        self.build_revisions = []
        self.language = None
        self.language_navs = 0
        self.in_language_nav = False
        self.language_links = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if tag == "footer":
            self.in_footer = True
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "html":
            self.language = attrs.get("lang")
        if tag == "nav" and "h3-language-buttons" in attrs.get("class", "").split():
            self.language_navs += 1
            self.in_language_nav = True
        if self.in_language_nav and tag == "a":
            self.language_links.append(attrs)
        if "h3-test-site" in attrs.get("class", "").split():
            self.test_site_banners.append(attrs)
            self.in_test_site = True
        if self.in_test_site and tag == "a":
            self.test_site_links.append(attrs.get("href"))
        if attrs.get("id") == "h3-build-info":
            self.build_info.append((self.in_footer, attrs))
        if self.in_footer and tag == "time" and attrs.get("datetime"):
            self.build_times.append(attrs["datetime"])
        if self.in_footer and attrs.get("class") == "h3-build-revision":
            self.build_revisions.append(attrs.get("title"))
        for name, expected_tag in ASSETS.items():
            if tag != expected_tag:
                continue
            value = attrs.get("href" if tag == "link" else "src", "")
            path = unquote(urlsplit(value).path)
            if Path(path).name == name:
                self.assets[name].append((value, self.in_head, attrs))

    def handle_endtag(self, tag):
        if tag == "div" and self.in_test_site:
            self.in_test_site = False
        if tag == "nav" and self.in_language_nav:
            self.in_language_nav = False
        if tag == "head":
            self.in_head = False
        if tag == "footer":
            self.in_footer = False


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


def check_test_site_banner(path, output):
    page = Page(path.read_text(encoding="utf-8"))
    assert len(page.test_site_banners) == 1, f"{path}: expected one test-site banner"
    lang = (page.language or "").lower().replace("_", "-").split("-")[0]
    suffix = quote(path.relative_to(output).as_posix())
    expected = f"https://hazard3-doom.readthedocs.io/{lang}/latest/{suffix}"
    assert page.test_site_links == [expected], f"{path}: incorrect production link"


def check_language_links(path, output, version=""):
    page = Page(path.read_text(encoding="utf-8"))
    assert page.language_navs == 1, f"{path}: expected exactly one language navigation"
    lang = (page.language or "").lower().replace("_", "-").split("-")[0]
    assert lang in ("en", "fr", "hr"), f"{path}: invalid HTML language"
    links = page.language_links
    assert [link.get("hreflang") for link in links] == ["en", "fr", "hr"], f"{path}: missing or duplicate languages"
    suffix = quote(path.relative_to(output).as_posix())
    # Compare actual targets, not just labels: a nested page must remain the
    # same page, and hosted URLs must retain the selected version segment.
    for link in links:
        code = link["hreflang"]
        expected = f"/{code}/" + (quote(version) + "/" if version else "") + suffix
        assert link.get("href") == expected, f"{path}: invalid language link {link.get('href')} (expected {expected})"
        assert link.get("lang") == code, f"{path}: missing link language"
        assert link.get("aria-current") == ("page" if code == lang else None), f"{path}: incorrect current language"


def check_build_info(path):
    page = Page(path.read_text(encoding="utf-8"))
    assert len(page.build_info) == 1, f"{path}: expected one build footer"
    in_footer, attrs = page.build_info[0]
    assert in_footer, f"{path}: build metadata outside footer"
    assert len(page.build_times) == 1, f"{path}: missing or duplicate build time"
    stamp = page.build_times[0]
    # Parse the timestamp rather than merely checking that a label exists.
    datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    revision, state = attrs.get("data-revision"), attrs.get("data-state")
    assert state in ("clean", "modified", "unknown"), f"{path}: invalid checkout state"
    assert revision is not None, f"{path}: missing revision field"
    if revision:
        assert re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision), f"{path}: invalid Git hash"
        assert page.build_revisions == [revision], f"{path}: full revision not displayed"
    else:
        assert state == "unknown" and not page.build_revisions, f"{path}: invalid unknown revision"
    return stamp, revision, state


def check_hardware_navigation(output):
    """Require board guides directly under Hardware Guides, not an intro section."""
    path = output / "hardware/index.html"
    nav = Navigation(path.read_text(encoding="utf-8"))
    # Use the language-specific landing-page title and legacy anchor. The
    # board paths are shared across translations, so compare destinations
    # and hierarchy rather than translated board titles.
    title, anchor = {
        "en": ("Hardware Guides", "why-a-hardware-guide"),
        "fr": ("Guides mat\u00e9riels", "pourquoi-un-guide-materiel"),
        "hr": ("Hardverski vodi\u010di", "zasto-hardverski-vodic"),
    }[nav.language]
    assert anchor in nav.ids, f"{path}: missing legacy anchor {anchor}"
    for board in ("ulx3s", "ulx4m", "ulx5m"):
        target = path.parent / board / "index.html"
        assert target.is_file(), f"{path}: missing board page {target}"
        # The local body toctree starts at level 1; the sidebar's direct
        # board links must be level 2 under the hardware landing page.
        assert any(
            level == 2 and parent is not None
            and navigation_title(parent) == navigation_title(title)
            and not urlsplit(href).scheme and not urlsplit(href).netloc
            and not urlsplit(href).fragment
            and (path.parent / unquote(urlsplit(href).path)).resolve() == target.resolve()
            for level, _, href, parent in nav.items
        ), f"{path}: {board} is not a direct child of {title}"
    print(f"[PASS] Direct hardware board navigation and legacy anchor: {path}")


def video_demo_urls(directory):
    """Read the demo list from the documentation, not a second hard-coded list."""
    path = directory / "video-demos.rst"
    urls = re.findall(r"<([^>]+)>`_", path.read_text(encoding="utf-8"))
    assert urls, f"{path}: no demo links"
    assert len(urls) == len(set(urls)), f"{path}: duplicate demo links"
    for url in urls:
        parts = urlsplit(url)
        assert parts.scheme == "https" and parts.netloc in VIDEO_HOSTS and parts.path.strip("/"), (
            f"{path}: invalid YouTube URL {url}"
        )
    return urls


def check_video_demos(output):
    """Check the rendered links and direct project navigation in each language."""
    path = output / "video-demos.html"
    page = Page(path.read_text(encoding="utf-8"))
    # Check all YouTube links, including unexpected ones, against the English source.
    expected = video_demo_urls(DOCS)
    assert [link for link in page.links if urlsplit(link).hostname in VIDEO_HOSTS] == expected, (
        f"{path}: missing, duplicate, unexpected or reordered demo links"
    )
    home = output / "index.html"
    nav = Navigation(home.read_text(encoding="utf-8"))
    assert any(level == 1 and href == "video-demos.html" for level, _, href, _ in nav.items), (
        f"{home}: missing direct video demos navigation"
    )
    print(f"[PASS] Video demos and navigation: {path}")


def check_output(output):
    output = output.resolve()
    for required in ("index.html", "walkthroughs/renode.html", "glossary.html", "search.html"):
        if not (output / required).is_file():
            raise AssertionError(f"Missing generated page: {output / required}")
    # Sphinx may copy HTML into asset directories; those are not themed pages.
    pages = sorted(p for p in output.rglob("*.html")
                   if not any(part.startswith("_") for part in p.relative_to(output).parts))
    identities = set()
    for path in pages:
        check_page(path, output)
        check_language_links(path, output)
        check_test_site_banner(path, output)
        identities.add(check_build_info(path))
    assert len(identities) == 1, f"{output}: inconsistent build metadata across pages"
    print(f"[PASS] Shared language links in {len(pages)} generated pages: {output}")
    print(f"[PASS] Build identification in {len(pages)} generated pages: {output}")
    print(f"[PASS] Presentation assets in {len(pages)} generated pages: {output}")
    check_navigation(output)
    check_hardware_navigation(output)
    check_video_demos(output)


class PresentationTests(unittest.TestCase):
    def test_video_demos_sources(self):
        expected = video_demo_urls(DOCS)
        for lang in ("en", "fr", "hr"):
            with self.subTest(language=lang):
                directory = DOCS if lang == "en" else DOCS / lang
                self.assertEqual(video_demo_urls(directory), expected)
                home = (directory / "index.rst").read_text(encoding="utf-8")
                self.assertIn("* :doc:`video-demos`", home)
                self.assertIn("   about/index\n   video-demos\n", home)

    def test_video_demo_url_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / "video-demos.rst"
            good = "* `Demo <https://youtu.be/abcdefghijk?t=71>`_\n"
            path.write_text(good, encoding="utf-8")
            self.assertEqual(video_demo_urls(directory), ["https://youtu.be/abcdefghijk?t=71"])
            for bad in ("", good + good, good.replace("https:", "http:"),
                        good.replace("youtu.be", "example.com")):
                with self.subTest(source=bad):
                    path.write_text(bad, encoding="utf-8")
                    with self.assertRaises(AssertionError):
                        video_demo_urls(directory)

    def test_video_demos_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            home = output / "index.html"
            home.write_text('<ul><li class="toctree-l1"><a href="video-demos.html">Video Demos</a></li></ul>',
                            encoding="utf-8")
            page = output / "video-demos.html"
            # Use an independent temporary source to prove that the HTML checker
            # follows additions and reordering without changing the test code.
            source = output / "video-demos.rst"
            urls = ["https://youtu.be/abcdefghijk?t=71", "https://youtu.be/lmnopqrstuv"]
            with patch(__name__ + ".DOCS", output):
                for expected in (urls, list(reversed(urls)) + ["https://youtu.be/12345678901"]):
                    source.write_text("".join(f"* `Demo <{url}>`_\n" for url in expected), encoding="utf-8")
                    links = [f'<a href="{url}">Demo</a>' for url in expected]
                    good = "".join(links)
                    page.write_text(good, encoding="utf-8")
                    check_video_demos(output)
                    for bad in (links[1:], links + links[:1], list(reversed(links)),
                                links + ['<a href="https://youtu.be/ABCDEFGHIJK">Unexpected</a>']):
                        with self.subTest(expected=expected, links=bad):
                            page.write_text("".join(bad), encoding="utf-8")
                            with self.assertRaises(AssertionError):
                                check_video_demos(output)
            page.write_text(good, encoding="utf-8")
            home.write_text("", encoding="utf-8")
            with patch(__name__ + ".DOCS", output), self.assertRaises(AssertionError):
                check_video_demos(output)

    def test_hardware_navigation(self):
        # Exercise the generated-HTML checker with the same RTD toctree levels
        # used by the site. The old extra heading must cause a failure.
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            path = output / "hardware/index.html"
            path.parent.mkdir()
            for board in ("ulx3s", "ulx4m", "ulx5m"):
                target = path.parent / board / "index.html"
                target.parent.mkdir()
                target.touch()
            for lang, title, anchor in (
                ("en", "Hardware Guides", "why-a-hardware-guide"),
                ("fr", "Guides mat\u00e9riels", "pourquoi-un-guide-materiel"),
                ("hr", "Hardverski vodi\u010di", "zasto-hardverski-vodic"),
            ):
                with self.subTest(language=lang):
                    links = "".join(
                        f'<li class="toctree-l2"><a href="{board}/index.html">{board}</a></li>'
                        for board in ("ulx3s", "ulx4m", "ulx5m")
                    )
                    start = (f'<html lang="{lang}"><body><ul><li class="toctree-l1">'
                             f'<a href="#">{title}</a><ul>')
                    end = f'</ul></li></ul><p id="{anchor}">Introduction</p></body></html>'
                    good = start + links + end
                    path.write_text(good, encoding="utf-8")
                    check_hardware_navigation(output)
                    nested = (f'<li class="toctree-l2"><a href="#{anchor}">Intro</a><ul>'
                              + links.replace("toctree-l2", "toctree-l3") + '</ul></li>')
                    for bad in (start + nested + end, good.replace(f'id="{anchor}"', ''),
                                good.replace('href="ulx4m/index.html"', 'href="missing.html"')):
                        path.write_text(bad, encoding="utf-8")
                        with self.assertRaises(AssertionError):
                            check_hardware_navigation(output)

    def test_build_identity(self):
        old_path = sys.path[:]
        try:
            identity = runpy.run_path(str(DOCS / "conf.py"))["_build_identity"]
        finally:
            sys.path[:] = old_path
        with tempfile.TemporaryDirectory() as tmp:
            # Create an isolated repository; do not depend on the developer's
            # checkout, configured Git identity, or CI's branch name.
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args], text=True,
                                               stderr=subprocess.DEVNULL).strip()

            with patch.dict(os.environ, {"READTHEDOCS_GIT_COMMIT_HASH": "a" * 40}):
                self.assertEqual(identity(tmp), ("a" * 40, "unknown"))
                git("init")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "initial")
                head = git("rev-parse", "HEAD")
                self.assertEqual(identity(tmp), (head, "clean"))
                (Path(tmp) / "draft.rst").write_text("draft", encoding="ascii")
                self.assertEqual(identity(tmp), (head, "modified"))
                git("add", "draft.rst")
                self.assertEqual(identity(tmp), (head, "modified"))
            with patch.dict(os.environ, {"READTHEDOCS_GIT_COMMIT_HASH": "develop"}):
                self.assertEqual(identity(str(Path(tmp) / "missing")), ("", "unknown"))

    def test_build_footer_checker(self):
        revision = "a" * 40
        good = (f'<footer><div id="h3-build-info" data-revision="{revision}" data-state="modified">'
                '<time datetime="2026-12-05T19:00:00Z">2026-12-05 19:00:00 UTC</time>'
                f'<span class="h3-build-revision" title="{revision}">{revision[:12]}</span>'
                '</div></footer>')
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            page.write_text(good, encoding="utf-8")
            self.assertEqual(check_build_info(page), ("2026-12-05T19:00:00Z", revision, "modified"))
            for bad in ("", good + good, good.replace('data-state="modified"', 'data-state="other"'),
                        good.replace('class="h3-build-revision"', ''), good.replace('<footer>', '<main>')):
                page.write_text(bad, encoding="utf-8")
                with self.assertRaises(AssertionError):
                    check_build_info(page)

    def test_footer_template_localization(self):
        # Exercise the real extension template against the RTD footer block
        # contract. The full Sphinx build separately checks every actual page.
        from jinja2 import DictLoader, Environment, StrictUndefined

        source = (DOCS / "_templates/footer.html").read_text(encoding="utf-8")
        env = Environment(loader=DictLoader({
            "footer.html": source,
            "!footer.html": '<footer>{% block extrafooter %}Stock footer{% endblock %}</footer>',
        }), autoescape=True, undefined=StrictUndefined)
        revision = "b" * 40
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            for lang, label in (("en", "Built"), ("fr", "Compilation"), ("hr", "Izgra&#273;eno")):
                for state in ("clean", "modified", "unknown"):
                    with self.subTest(language=lang, state=state):
                        rendered = env.get_template("footer.html").render(
                            language=lang, h3_build_time="2026-12-05T19:00:00Z",
                            h3_build_date="2026-12-05 19:00:00 UTC",
                            h3_build_revision=revision, h3_build_state=state,
                        )
                        self.assertIn("Stock footer", rendered)
                        self.assertIn(label + ":", rendered)
                        self.assertIn(revision[:12] + "</span>", rendered)
                        page.write_text(rendered, encoding="utf-8")
                        self.assertEqual(check_build_info(page), ("2026-12-05T19:00:00Z", revision, state))
            rendered = env.get_template("footer.html").render(
                language="en", h3_build_time="2026-12-05T19:00:00Z",
                h3_build_date="2026-12-05 19:00:00 UTC", h3_build_revision="", h3_build_state="unknown",
            )
            self.assertIn("Commit: unavailable", rendered)
            page.write_text(rendered, encoding="utf-8")
            self.assertEqual(check_build_info(page), ("2026-12-05T19:00:00Z", "", "unknown"))

    def test_shared_language_template(self):
        # Render the actual project template with the RTD header block contract.
        # The stock version selector must survive unchanged; the buttons are
        # usable without scripts or any preview-server HTML transformation.
        from jinja2 import DictLoader, Environment, StrictUndefined

        source = (DOCS / "_templates/layout.html").read_text(encoding="utf-8")
        parent = ('<html lang="{{ language }}"><head>{% block extrahead %}{% endblock %}</head>'
                  '<body><div class="wy-side-nav-search">{% block sidebartitle %}'
                  '<div class="switch-menus"><div class="version-switch"></div>'
                  '<div class="language-switch"></div></div><div role="search"></div>'
                  '{% endblock %}</div></body></html>')
        env = Environment(loader=DictLoader({"layout.html": source, "!layout.html": parent}),
                          autoescape=True, undefined=StrictUndefined)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            for lang in ("en", "fr", "hr"):
                for version in ("", "latest", "stable", "v0.2.1"):
                    for name in ("index", "walkthroughs/renode", "search", "genindex"):
                        with self.subTest(lang=lang, version=version, page=name):
                            rendered = env.get_template("layout.html").render(
                                language=lang, h3_language_version=version, pagename=name,
                                pathto=lambda *args: args[0],
                            )
                            self.assertIn('class="version-switch"', rendered)
                            self.assertIn('role="search"', rendered)
                            page = output / (name + ".html")
                            page.parent.mkdir(parents=True, exist_ok=True)
                            page.write_text(rendered, encoding="utf-8")
                            check_language_links(page, output, version)
            # Wrong page/version, duplicate or missing links, and wrong active
            # language are genuine failures, even if the visible labels match.
            for bad in (rendered.replace('/fr/v0.2.1/genindex.html', '/fr/latest/index.html'),
                        rendered.replace('hreflang="fr"', 'hreflang="en"'),
                        rendered.replace(' aria-current="page"', ''),
                        rendered.replace('h3-language-buttons', 'other-nav')):
                page.write_text(bad, encoding="utf-8")
                with self.assertRaises(AssertionError):
                    check_language_links(page, output, version)

    def test_test_site_template(self):
        from jinja2 import DictLoader, Environment, StrictUndefined

        source = (DOCS / "_templates/layout.html").read_text(encoding="utf-8")
        parent = ('<head>{% block extrahead %}{% endblock %}</head>'
                  '<body>{% block content %}Stock content{% endblock %}</body>')
        env = Environment(loader=DictLoader({"layout.html": source, "!layout.html": parent}),
                          autoescape=True, undefined=StrictUndefined)
        origin = "https://hazard3-doom.readthedocs.io"
        for lang, label in (("en", "TEST SITE"), ("fr", "SITE DE TEST"), ("hr", "TESTNA STRANICA")):
            for name in ("index", "walkthroughs/renode", "search", "genindex"):
                for canonical in (None, origin + "/en/latest/index.html",
                                  origin + ".example/en/latest/index.html"):
                    with self.subTest(lang=lang, page=name, canonical=canonical):
                        rendered = env.get_template("layout.html").render(
                            language=lang, pagename=name, pageurl=canonical,
                            pathto=lambda *args: args[0],
                        )
                        self.assertEqual(rendered.count('class="h3-test-site"'), 1)
                        self.assertIn(f"<strong>{label}</strong>", rendered)
                        self.assertIn(f'href="{origin}/{lang}/latest/{name}.html"', rendered)
                        fallback = "true" if canonical and canonical.startswith(origin + "/") else "false"
                        self.assertIn(f'data-h3-canonical-production="{fallback}"', rendered)
                        self.assertIn("Stock content", rendered)

    def test_language_url_configuration(self):
        old_path = sys.path[:]
        try:
            for local, expected in (("1", ""), ("0", "stable")):
                with patch.dict(os.environ, {"H3_DOCS_LOCAL_LAYOUT": local, "READTHEDOCS_VERSION": "stable"}):
                    config = runpy.run_path(str(DOCS / "conf.py"))
                self.assertEqual(config["html_context"]["h3_language_version"], expected)
                self.assertIs(config["html_theme_options"]["version_selector"], True)
                self.assertIs(config["html_theme_options"]["language_selector"], False)
        finally:
            sys.path[:] = old_path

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
        footer = (DOCS / "_templates/footer.html").read_text(encoding="utf-8")
        self.assertIn('{% extends "!footer.html" %}', footer)
        self.assertIn("{% block extrafooter %}", footer)
        self.assertIn("{{ super() }}", footer)
        for key in ("h3_build_time", "h3_build_date", "h3_build_revision", "h3_build_state"):
            self.assertIn(key, config["html_context"])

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
