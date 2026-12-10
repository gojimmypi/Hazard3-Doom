# SPDX-License-Identifier: Apache-2.0
"""Optional Chromium regression tests for appearance and copying code.

Run with Playwright installed; use --html-dir for real Sphinx output or omit
it to test the shared assets against a small, deterministic HTML fixture.
"""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from urllib.parse import urlencode

from playwright.sync_api import Error, expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1]
FIXTURE = """<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
/* Representative stock RTD spacing and search-highlight rules. */
p {{ margin: 0 0 24px; line-height: 24px; }}
.rst-content pre {{ margin: 0; padding: 12px; }}
h2 {{ margin: 0 0 24px; }}
.rst-content li p {{ margin-bottom: 12px; }}
.rst-content .admonition {{ margin-bottom: 24px; }}
.rst-content .highlighted {{ background: #f1c40f; color: #404040; box-shadow: 0 0 0 2px #f1c40f; }}
.wy-menu-vertical p.caption {{ height: 32px; line-height: 32px; margin: 12px 0 0; }}
.wy-menu-vertical a {{ display: block; padding: 6px 12px; }}
.matrix-fixture {{ max-width: 670px; }}
.wy-menu-vertical li.current {{ background: #e3e3e3; }}
.wy-menu-vertical li.toctree-l1.current li.toctree-l2 > a {{ background: #c9c9c9; color: #404040; }}
.wy-menu-vertical li.toctree-l2.current li.toctree-l3 > a {{ background: #b8b8b8; color: #404040; }}
.wy-menu-vertical li.toctree-l3.current li.toctree-l4 > a {{ background: #b8b8b8; color: #404040; }}
.wy-menu-vertical li.toctree-l4.current li.toctree-l5 > a {{ background: #b8b8b8; color: #404040; }}
.wy-menu-vertical li.toctree-l5.current li.toctree-l6 > a {{ background: #b8b8b8; color: #404040; }}
</style>
<link rel="stylesheet" href="/_static/custom.css">
<link rel="stylesheet" href="/_static/presentation.css">
<script src="/_static/presentation.js"></script></head>
<body><div class="wy-side-nav-search">Search</div>
<nav class="wy-menu-vertical"><p class="caption">User Guide</p><ul><li class="toctree-l1 current"><a href="#one">User Guide</a>
<ul><li class="toctree-l2 current"><a href="#two">Web Flasher</a>
<ul><li class="toctree-l3 current"><a href="#three">Requirements</a>
<ul><li class="toctree-l4 current"><a href="#four">Setup</a>
<ul><li class="toctree-l5 current"><a href="#five">Drivers</a>
<ul><li class="toctree-l6"><a id="nav-deep" href="#six">Details</a></li></ul>
</li></ul></li></ul></li><li class="toctree-l3"><a href="#other">Other section</a></li></ul>
</li><li class="toctree-l2"><a href="#sibling">Sibling page</a></li></ul></li></ul></nav>
<main class="wy-nav-content rst-content">
<h1>Example</h1>
<p id="spacing-body">A paragraph with <span class="highlighted">USB</span> search results.</p>
<h2 id="spacing-heading">A heading</h2>
<ul><li><p id="spacing-list">A list paragraph</p></li></ul>
<div class="matrix-fixture"><table class="compat-table"><thead><tr><th>Tool / path</th><th>WinUSB</th><th>FTDI VCP/D2XX</th><th>libusbK</th></tr></thead>
<tbody><tr><td>OpenOCD (ULX3S FT231X JTAG)</td><td><span class="compat-dot compat-yes"> </span>Works</td><td><span class="compat-dot compat-no"> </span>No OpenOCD transport</td><td><span class="compat-dot compat-yes"> </span>Fonctionne</td></tr>
<tr><td>Hazard3-Doom Web Serial UART (external CH340/CH341, CP210x, FTDI UART, etc.)</td><td><span class="compat-dot compat-na"> </span>N/A</td><td>No</td><td>N/A</td></tr></tbody></table></div>
<a class="glossary-auto" href="#">Glossary</a>
<div class="glossary-tooltip">Definition</div>
<div class="admonition warning"><p class="admonition-title">Warning</p>Text</div>
<table class="docutils"><tbody><tr><td>Cell</td></tr></tbody></table>
<div class="highlight-python"><div class="highlight"><pre><span class="linenos">1 </span><span class="k">if</span> a &lt; b:\n<span class="linenos">2 </span>    print(&quot;x &amp; y&quot;)\n\n</pre></div></div>
<div class="highlight"><table class="highlighttable"><tbody><tr><td class="linenos"><div class="linenodiv"><pre>1\n2</pre></div></td><td class="code"><div><pre>  first\n  second\n</pre></div></td></tr></tbody></table></div>
<pre class="literal-block">plain &lt;tag&gt;\n</pre><p>Inline <code>not a sample</code>.</p>
</main></body></html>"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        # A deliberately pending image for the navigation-readiness regression.
        # Bound the wait even if a test fails before releasing the image.
        if self.path == "/__presentation_slow_image.svg":
            self.server.release_image.wait(timeout=15)
            data = b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>'
            try:
                self.send_response(200)
                self.send_header("Content-Type", "image/svg+xml")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass  # The test may close its tab before the image arrives.
            return
        super().do_GET()


def serve(root):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(root)))
    server.release_image = threading.Event()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_port}"


def theme(page, resolved, preference):
    expect(page.locator("html")).to_have_attribute("data-h3-theme", resolved)
    expect(page.locator("html")).to_have_attribute("data-h3-appearance", preference)
    expect(page.locator(".h3-appearance button[aria-pressed=true]")).to_have_count(1)
    expect(page.locator(".h3-appearance button").nth(["light", "dark", "system"].index(preference))).to_have_attribute("aria-pressed", "true")


def expected_count(page):
    return page.locator(".rst-content pre").evaluate_all(
        "nodes => nodes.filter(n => !n.closest('.linenos, .linenodiv')).length")


def open_document(context, base, path, errors, previous=None):
    """Open a fresh tab on the same origin, preserving real browser storage.

    Some Chromium installations abort repeat navigations in a single Page.
    Each document is independently loaded instead; failures are not retried
    or ignored. Keep the context alive so persistence and clipboard tests
    still use actual browser APIs.
    """
    url = base + path
    print(f"[INFO] Browser opening: {url}", flush=True)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(f"{url}: {error}"))
    failed_requests = []
    pending = {}

    def started(request):
        pending[request] = f"{request.resource_type}: {request.method} {request.url}"

    def finished(request):
        pending.pop(request, None)

    def failed(request):
        finished(request)
        failed_requests.append(f"{request.method} {request.url}: {request.failure}")

    page.on("request", started)
    page.on("requestfinished", finished)
    page.on("requestfailed", failed)
    try:
        # Presentation initializes at DOMContentLoaded. Do not wait for every
        # image, frame or other nonessential resource to finish loading.
        # The caller still checks the theme, code controls and other UI.
        response = page.goto(url, wait_until="domcontentloaded")
        assert response is not None and response.ok, (
            f"Expected successful HTTP response for {url}, got "
            f"{response.status if response is not None else 'no response'}")
    except (Error, AssertionError):
        print(f"[FAIL] Browser navigation: {url}", flush=True)
        for failure in failed_requests:
            print(f"[INFO] Failed request: {failure}", flush=True)
        for request in pending.values():
            print(f"[INFO] Pending request: {request}", flush=True)
        raise
    if previous is not None:
        previous.close()
    page.bring_to_front()
    return page


def sidebar_contrast(page):
    """Check active-branch links and their effective background at every depth."""
    links = page.locator(".wy-menu-vertical li.current a")
    assert links.count() > 0, "Expected expanded navigation links"
    failures = links.evaluate_all("""links => {
        const rgb = value => value.match(/[\\d.]+/g).map(Number);
        const lum = color => rgb(color).slice(0, 3).map(v => {
            v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
        }).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
        return links.flatMap(link => {
            if (!link.getClientRects().length) return [];
            const fg = getComputedStyle(link).color;
            let el = link, bg;
            while (el) {
                bg = getComputedStyle(el).backgroundColor;
                const channels = rgb(bg);
                if (channels.length === 3 || channels[3] === 1) break;
                el = el.parentElement;
            }
            if (!el) return [link.textContent + ': no opaque background'];
            const l1 = lum(fg), l2 = lum(bg);
            const contrast = (Math.max(l1,l2) + 0.05) / (Math.min(l1,l2) + 0.05);
            return contrast < 4.5 || l2 > 0.2 ? [link.textContent + ': ' + fg + ' on ' + bg + ' (' + contrast.toFixed(2) + ')'] : [];
        });
    }""")
    assert not failures, f"Dark sidebar contrast: {failures}"


def fixture_sidebar(page):
    sidebar_contrast(page)
    deep = page.locator("#nav-deep")
    assert deep.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(43, 54, 66)"
    assert deep.evaluate("e => getComputedStyle(e).color") == "rgb(185, 208, 228)"
    selected = page.locator(".wy-menu-vertical li.current > a").first
    assert selected.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(72, 87, 103)"
    assert selected.evaluate("e => getComputedStyle(e).color") == "rgb(255, 255, 255)"
    deep.hover()
    assert deep.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(62, 82, 101)"
    page.locator(".h3-appearance button").nth(0).click()
    theme(page, "light", "light")
    assert deep.evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(184, 184, 184)"
    page.locator(".h3-appearance button").nth(1).click()
    theme(page, "dark", "dark")
    print("[PASS] Expanded navigation: six levels, contrast, hover and light-mode restoration")


def hosted_selector_tests(browser):
    """Reproduce RTD 3.1's native selectors, including late addon insertion."""
    css = (DOCS / "_static/presentation.css").read_text(encoding="utf-8")
    context = browser.new_context(color_scheme="light")
    try:
        page = context.new_page()
        # Match the stock theme's low-opacity labels and black option text.
        # The actual host populates the empty switch containers asynchronously.
        page.set_content("""<!doctype html><html><head><style>
        .wy-side-nav-search {background:#2980b9}
        .wy-side-nav-search > div.switch-menus {color:rgba(255,255,255,.3)}
        .wy-side-nav-search > div.switch-menus > div select {color:rgba(255,255,255,.3);background:none}
        .wy-side-nav-search > div.switch-menus > div select:hover {color:rgba(255,255,255,.5)}
        .wy-side-nav-search > div.switch-menus > div select option {color:black;background:white}
        </style></head><body><div class="wy-side-nav-search"><div class="switch-menus">
        <div class="version-switch"></div><div class="language-switch"></div>
        </div></div><select id="unrelated"><option>Other</option></select></body></html>""")
        page.add_style_tag(content=css)
        page.evaluate("""() => {
            document.documentElement.dataset.h3Theme = 'dark';
            document.querySelector('.version-switch').innerHTML = '<select aria-label="Version"><option>latest</option><option>stable</option></select>';
            document.querySelector('.language-switch').innerHTML = '<select aria-label="Language"><option>Croatian</option><option selected>English</option><option>French</option></select>';
        }""")
        for name in ("Version", "Language"):
            select = page.get_by_role("combobox", name=name)
            expect(select).to_have_css("color", "rgb(255, 255, 255)")
            expect(select).to_have_css("background-color", "rgb(32, 90, 128)")
            for option in select.locator("option").all():
                expect(option).to_have_css("color", "rgb(227, 231, 237)")
                expect(option).to_have_css("background-color", "rgb(43, 54, 66)")
            select.focus()
            expect(select).to_have_css("color", "rgb(255, 255, 255)")
            expect(select).to_have_css("background-color", "rgb(56, 108, 139)")
            # Keep native keyboard selection working; do not replace the menu.
            select.select_option(index=1)
            assert select.evaluate("e => e.selectedIndex") == 1
            select.blur()
        page.mouse.move(900, 600)
        for mode in ("light", "dark"):
            page.evaluate("mode => document.documentElement.dataset.h3Theme = mode", mode)
            if mode == "dark":
                page.emulate_media(media="print")
            for select in page.locator(".switch-menus select").all():
                expect(select.locator("option").first).to_have_css("color", "rgb(0, 0, 0)")
        page.emulate_media(media="screen")
        expect(page.locator("#unrelated option")).not_to_have_css("background-color", "rgb(43, 54, 66)")
        print("[PASS] Native RTD language/version colors, late insertion, selection, light and print")
    finally:
        context.close()


def fixture_spacing(page):
    """Check shared screen rhythm, status wrapping, and search colors."""
    def value(selector, prop):
        return page.locator(selector).first.evaluate(
            "(e, prop) => getComputedStyle(e)[prop]", prop)

    viewport = page.viewport_size
    appearance = page.locator(".h3-appearance button")
    page.set_viewport_size({"width": 1000, "height": 800})
    for index, mode in ((0, "light"), (1, "dark")):
        appearance.nth(index).click()
        theme(page, mode, mode)
        assert value("#spacing-body", "marginBottom") == "16px"
        assert value("#spacing-body", "lineHeight") == "24px"
        assert value("#spacing-heading", "marginBottom") == "16px"
        assert value("#spacing-list", "marginBottom") == "12px"
        assert value(".admonition", "marginBottom") == "16px"
        assert value(".wy-menu-vertical p.caption", "marginTop") == "8px"
        assert value(".wy-menu-vertical a", "paddingTop") == "4px"
        assert value(".h3-appearance", "marginTop") == "8px"
        for column in (2, 4):
            selector = f".compat-table tbody tr:first-child td:nth-child({column})"
            assert value(selector, "whiteSpace") == "nowrap"
            # Verify the dot and its label actually occupy one line.
            assert page.locator(selector).evaluate("""cell => {
                const range = document.createRange();
                range.selectNode(cell.lastChild);
                const dot = cell.querySelector('.compat-dot').getBoundingClientRect();
                const label = range.getBoundingClientRect();
                return dot.top < label.bottom && dot.bottom > label.top;
            }""")
        assert value("#spacing-body .highlighted", "backgroundColor") == (
            "rgb(241, 196, 15)" if mode == "light" else "rgb(230, 195, 107)")
        if mode == "dark":
            assert value("#spacing-body .highlighted", "color") == "rgb(29, 33, 39)"
            assert "rgb(230, 195, 107)" in value("#spacing-body .highlighted", "boxShadow")
    page.set_viewport_size({"width": 390, "height": 844})
    assert value(".wy-menu-vertical a", "paddingTop") == "6px"
    assert value(".compat-table", "overflowX") == "auto"
    assert page.locator(".compat-table").evaluate("""e =>
        e.getBoundingClientRect().width <= e.parentElement.getBoundingClientRect().width
        && e.scrollWidth > e.clientWidth""")
    page.emulate_media(media="print")
    assert value("#spacing-body", "marginBottom") == "24px"
    assert value("#spacing-body .highlighted", "backgroundColor") == "rgb(241, 196, 15)"
    page.emulate_media(media="screen")
    if viewport:
        page.set_viewport_size(viewport)
    print("[PASS] Shared spacing, status alignment, narrow table scrolling, search highlighting and print")


def shared_language_button_tests(browser):
    """Render the shared template with the native version selector intact."""
    from jinja2 import DictLoader, Environment

    css = (DOCS / "_static/presentation.css").read_text(encoding="utf-8")
    template = (DOCS / "_templates/layout.html").read_text(encoding="utf-8")
    # Simulate the populated RTD version selector; language links must also
    # render and remain usable with JavaScript disabled.
    parent = ('<html lang="{{ language }}" data-h3-theme="{{ mode }}"><head>'
              '<style>{{ css|safe }}</style>{% block extrahead %}{% endblock %}</head>'
              '<body><div class="wy-side-nav-search" style="width:300px;background:#2980b9">'
              '{% block sidebartitle %}<div class="switch-menus">'
              '<div class="version-switch"><select aria-label="Version">'
              '<option>latest</option><option>stable</option></select></div>'
              '<div class="language-switch"></div></div>{% endblock %}</div></body></html>')
    env = Environment(loader=DictLoader({"layout.html": template, "!layout.html": parent}),
                      autoescape=True)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        for lang in ("en", "fr", "hr"):
            for mode in ("light", "dark"):
                page.set_content(env.get_template("layout.html").render(
                    language=lang, mode=mode, css=css, pagename="walkthroughs/renode",
                    h3_language_version="stable", pathto=lambda *args: args[0],
                ))
                expect(page.get_by_role("combobox", name="Version")).to_be_visible()
                expect(page.locator(".language-switch")).to_be_hidden()
                links = page.locator(".h3-language-buttons a")
                expect(links).to_have_count(3)
                for code in ("en", "fr", "hr"):
                    link = page.locator(f'.h3-language-buttons a[hreflang="{code}"]')
                    expect(link).to_be_visible()
                    expect(link).to_have_attribute("href", f"/{code}/stable/walkthroughs/renode.html")
                    expect(link).to_have_css("color", "rgb(255, 255, 255)")
                current = page.locator('.h3-language-buttons a[aria-current="page"]')
                expect(current).to_have_count(1)
                expect(current).to_have_attribute("hreflang", lang)
                expect(current).to_have_css("background-color", "rgb(18, 62, 89)")
        page.emulate_media(media="print")
        expect(page.locator(".h3-language-buttons")).to_be_hidden()
        print("[PASS] Shared language buttons, both themes, no JavaScript, native version selector")
    finally:
        context.close()


def copy_spacing(page, printing=False):
    """Check compact top padding while preserving bottom padding and button size."""
    samples = page.locator(".rst-content pre")
    assert samples.count() == 4  # Includes the separate line-number column.
    for sample in samples.all():
        padding = sample.evaluate("e => [getComputedStyle(e).paddingTop, getComputedStyle(e).paddingBottom]")
        assert padding == (["12px", "12px"] if printing else ["3px", "12px"]), padding
    if not printing:
        for toolbar in page.locator(".h3-code-toolbar").all():
            assert toolbar.evaluate("e => getComputedStyle(e).marginBottom") == "0px"
            assert toolbar.locator("button").bounding_box()["height"] >= 30


def fixture_tests(browser, base, release_image):
    context = browser.new_context(color_scheme="light", permissions=["clipboard-read", "clipboard-write"])
    errors = []
    page = open_document(context, base, "/en.html", errors)
    theme(page, "light", "system")
    copy_spacing(page)
    appearance = page.locator(".h3-appearance button")
    appearance.nth(1).click()
    theme(page, "dark", "dark")
    assert page.locator(".wy-nav-content").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(29, 33, 39)"
    assert page.locator(".highlight .k").evaluate("e => getComputedStyle(e).color") == "rgb(255, 171, 155)"
    assert page.locator(".glossary-tooltip").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(39, 45, 53)"
    fixture_sidebar(page)
    fixture_spacing(page)
    copy_spacing(page)
    page.emulate_media(color_scheme="light")
    theme(page, "dark", "dark")
    # Each language is a fresh document in the same context and origin.
    # No storage mocks: a lost preference must fail these assertions.
    page = open_document(context, base, "/en.html", errors, previous=page)
    theme(page, "dark", "dark")
    page = open_document(context, base, "/fr.html", errors, previous=page)
    theme(page, "dark", "dark")
    expect(page.locator(".h3-appearance button").nth(1)).to_have_text("Sombre")
    expect(page.locator(".h3-copy-button").first).to_have_attribute("aria-label", "Copier le code")
    page = open_document(context, base, "/hr.html", errors, previous=page)
    theme(page, "dark", "dark")
    expect(page.locator(".h3-appearance button").nth(2)).to_have_text("Sustav")
    expect(page.locator(".h3-copy-button").first).to_have_attribute("aria-label", "Kopiraj kod")
    page = open_document(context, base, "/en.html", errors, previous=page)
    theme(page, "dark", "dark")
    appearance = page.locator(".h3-appearance button")
    appearance.nth(0).focus()
    page.keyboard.press("Enter")
    theme(page, "light", "light")
    page.emulate_media(color_scheme="dark")
    theme(page, "light", "light")
    appearance.nth(2).click()
    theme(page, "dark", "system")
    page.emulate_media(color_scheme="light")
    theme(page, "light", "system")
    page.emulate_media(color_scheme="dark")
    theme(page, "dark", "system")
    page.emulate_media(media="print")
    expect(page.locator(".h3-appearance")).to_be_hidden()
    expect(page.locator(".h3-code-toolbar").first).to_be_hidden()
    copy_spacing(page, printing=True)
    assert page.locator(".wy-nav-content").evaluate("e => getComputedStyle(e).backgroundColor") != "rgb(29, 33, 39)"
    page.emulate_media(media="screen")
    buttons = page.locator(".h3-copy-button")
    expect(buttons).to_have_count(3)
    assert expected_count(page) == 3
    for i, text in enumerate(('if a < b:\n    print("x & y")\n\n', '  first\n  second\n', 'plain <tag>\n')):
        buttons.nth(i).click()
        expect(page.locator(".h3-copy-status").nth(i)).to_have_text("Copied")
        assert page.evaluate("navigator.clipboard.readText()") == text
    # Clipboard permission failure: exercise both legacy success and failure.
    page.evaluate("""() => {
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: () => Promise.reject(Error('denied'))}});
        document.execCommand = cmd => { window.fallbackText = document.activeElement.value; return cmd === 'copy'; };
    }""")
    buttons.nth(0).click()
    expect(page.locator(".h3-copy-status").nth(0)).to_have_text("Copied")
    assert page.evaluate("window.fallbackText") == 'if a < b:\n    print("x & y")\n\n'
    expect(buttons.nth(0)).to_be_focused()
    expect(page.locator(".h3-copy-fallback")).to_have_count(0)
    page.evaluate("document.execCommand = () => false")
    buttons.nth(0).click()
    expect(page.locator(".h3-copy-status").nth(0)).to_have_text("Copy failed; select and copy manually.")
    assert not errors, errors
    context.close()
    # Unavailable storage must not prevent either feature from initializing.
    context = browser.new_context(color_scheme="dark")
    context.add_init_script("Object.defineProperty(window, 'localStorage', {get() {throw Error('blocked')}})")
    page = open_document(context, base, "/en.html", errors)
    theme(page, "dark", "system")
    page.locator(".h3-appearance button").nth(0).click()
    theme(page, "light", "light")
    expect(page.locator(".h3-copy-button")).to_have_count(3)
    context.close()
    context = browser.new_context(java_script_enabled=False)
    page = open_document(context, base, "/en.html", errors)
    expect(page.locator("pre.literal-block")).to_be_visible()
    expect(page.locator(".h3-copy-button")).to_have_count(0)
    assert not errors, errors
    context.close()
    print("[PASS] Browser fixture: appearance, persistence, localization, keyboard, print, exact clipboard, fallback, failure, blocked storage, no JavaScript")

    # DOM readiness must not depend on a pending image. The fixture's HTTP
    # handler holds the response until this test releases it (or times out).
    context = browser.new_context(color_scheme="light")
    try:
        page = open_document(context, base, "/slow-image.html", errors)
        theme(page, "light", "system")
        expect(page.locator(".h3-copy-button")).to_have_count(3)
        assert not page.locator("#slow-image").evaluate("img => img.complete"), (
            "Navigation waited for a nonessential image instead of DOM readiness")
        release_image.set()
        expect(page.locator("#slow-image")).to_have_js_property("complete", True)
        assert page.locator("#slow-image").evaluate("img => img.naturalWidth") == 1
        assert not errors, errors
    finally:
        release_image.set()
        context.close()
    print("[PASS] Browser navigation: presentation ready before delayed image")
    history_expansion_tests(browser)
    hosted_selector_tests(browser)
    shared_language_button_tests(browser)
    test_site_banner_tests(browser)


def generated_history_navigation(page):
    """Use the real RTD branch toggle on pages outside the history itself."""
    branch = page.locator(".wy-menu-vertical .h3-history-branch")
    expect(branch).to_have_count(1)
    groups = branch.locator(".h3-history-date")
    assert groups.count() > 0, "Expected history dates on this page"
    controls = branch.locator(".h3-history-controls")
    was_open = controls.is_visible()
    if not was_open:
        branch.locator(":scope > a .toctree-expand").click()
    expect(controls).to_be_visible()
    assert groups.evaluate_all("items => items.every(e => e.querySelector(':scope > ul').getClientRects().length > 0)"), "Expected all history dates expanded"
    if not was_open:
        branch.locator(":scope > a .toctree-expand").click()
        expect(controls).to_be_hidden()


def site_tests(browser, base):
    context = browser.new_context(color_scheme="light", permissions=["clipboard-read", "clipboard-write"])
    errors = []
    page = open_document(context, base, "/index.html", errors)
    theme(page, "light", "system")
    # The generated local build must show the banner without server injection.
    expect(page.locator(".h3-test-site")).to_be_visible()
    lang = page.locator("html").get_attribute("lang")
    expect(page.locator(".h3-test-site a")).to_have_attribute(
        "href", f"https://hazard3-doom.readthedocs.io/{lang}/latest/index.html")
    generated_history_navigation(page)
    # Exercise the real Sphinx search index, not a preview-only search override.
    queries = {
        "en": "install toolchain",
        "fr": "installer les cha\u00eenes d'outils",
        "hr": "instalacija alatnih lanaca",
    }
    query = queries[lang]
    params = urlencode({"q": query, "check_keywords": "yes", "area": "default"})
    search = open_document(context, base, "/search.html?" + params, errors)
    # Sphinx populates the initially empty summary when the search finishes.
    # The completion text itself is translated, so do not match English text.
    expect(search.locator("#search-results .search-summary")).not_to_have_text("", timeout=30000)
    links = search.locator("#search-results ul.search > li > a").evaluate_all("links => links.map(link => new URL(link.href).pathname)")
    assert any(link.endswith("/getting-started/prerequisites.html") for link in links[:3]), (lang, query, links)
    search.close()
    page.locator(".h3-appearance button").nth(1).click()
    theme(page, "dark", "dark")
    page = open_document(context, base, "/walkthroughs/renode.html", errors, previous=page)
    theme(page, "dark", "dark")
    generated_history_navigation(page)
    sidebar_contrast(page)
    count = expected_count(page)
    assert count > 0, "Renode walkthrough must contain code samples"
    expect(page.locator(".h3-copy-button")).to_have_count(count)
    sample = page.locator(".rst-content pre[data-h3-copy=true]").first
    expected = sample.evaluate("""pre => { const copy = pre.cloneNode(true); copy.querySelectorAll('.linenos,.linenodiv,a.headerlink').forEach(n => n.remove()); return copy.textContent; }""")
    page.locator(".h3-copy-button").first.click()
    # Wait for the asynchronous clipboard write before reading.
    expect(page.locator(".h3-copy-status").first).not_to_have_text("")
    assert page.evaluate("navigator.clipboard.readText()") == expected
    page = open_document(context, base, "/glossary.html", errors, previous=page)
    theme(page, "dark", "dark")
    page = open_document(context, base, "/user-guide/web-flasher.html", errors, previous=page)
    theme(page, "dark", "dark")
    expect(page.locator(".compat-table").first).to_be_visible()
    page.set_viewport_size({"width": 390, "height": 844})
    # RTD collapses the sidebar on mobile; its menu button restores access.
    page.locator(".wy-nav-top [data-toggle='wy-nav-top']").click()
    expect(page.locator(".h3-appearance button").first).to_be_visible()
    assert not errors, errors
    context.close()
    print(f"[PASS] Generated site browser smoke: {count} Renode code samples, nested pages, tables, mobile menu")


def history_expansion_tests(browser):
    """Simulate RTD active-section changes without relying on HTTP navigation."""
    context = browser.new_context()
    try:
        page = context.new_page()
        css = (DOCS / "_static/presentation.css").read_text(encoding="utf-8")
        js = (DOCS / "_static/presentation.js").read_text(encoding="utf-8")
        page.set_content("""<!doctype html><html lang="en"><head><style>
        .wy-menu-vertical li ul {display:none}
        .wy-menu-vertical li.current > ul {display:block}
        .wy-menu-vertical a {display:block;padding:6px 12px}
        </style></head><body><nav class="wy-menu-vertical"><ul>
        <li class="toctree-l1 current"><a href="#">What's New</a><ul>
        <li class="toctree-l2 current"><a href="#whats-new-2026-12-04"><span class="toctree-expand"></span>2026-12-04</a><ul><li class="toctree-l3"><a href="#topic1">Renode</a></li></ul></li>
        <li class="toctree-l2"><a href="#whats-new-2026-12-03">2026-12-03</a><ul><li class="toctree-l3"><a href="#topic2">Inspector</a></li></ul></li>
        </ul></li><li class="toctree-l1"><a href="#other">Other</a><ul><li class="toctree-l2"><a>Untouched</a></li></ul></li>
        </ul></nav><main class="rst-content"><span id="whats-new-2026-12-04"></span><span id="whats-new-2026-12-03"></span><div id="topic1"></div><div id="topic2"></div></main></body></html>""")
        page.add_style_tag(content=css)
        page.add_script_tag(content=js)
        groups = page.locator(".h3-history-date")
        expect(groups).to_have_count(2)
        for i in range(2):
            expect(groups.nth(i).locator(":scope > ul")).to_be_visible()
        # RTD changes its current class when an anchor is selected; this must
        # neither collapse an open group nor reopen a manually closed one.
        page.evaluate("""() => {
            const dates = document.querySelectorAll('.h3-history-date');
            dates[0].classList.remove('current'); dates[1].classList.add('current');
        }""")
        expect(groups.nth(0).locator(":scope > ul")).to_be_visible()
        expect(groups.nth(1).locator(":scope > ul")).to_be_visible()
        toggle = groups.nth(0).locator(".h3-history-toggle")
        toggle.focus()
        page.keyboard.press("Enter")
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(groups.nth(0).locator(":scope > ul")).to_be_hidden()
        page.evaluate("document.querySelector('.h3-history-date').classList.add('current')")
        expect(groups.nth(0).locator(":scope > ul")).to_be_hidden()
        page.get_by_role("button", name="Collapse all").click()
        for i in range(2):
            expect(groups.nth(i).locator(":scope > ul")).to_be_hidden()
        page.get_by_role("button", name="Expand all").click()
        for i in range(2):
            expect(groups.nth(i).locator(":scope > ul")).to_be_visible()
        expect(page.locator(".wy-menu-vertical > ul > li").nth(1).locator(":scope > ul")).to_be_hidden()
        print("[PASS] What's New date expansion, independent selection, keyboard and all-group controls")
        # Regression: on the home page and nested pages, the generated menu
        # contains links to What's New, but no corresponding body anchors.
        # Keep the entire history branch closed until the stock RTD toggle
        # opens it. Date expansion must then work independently of RTD.
        for lang, title, prefix, expand, collapse in (
            ("en", "What's New", "", "Expand all", "Collapse all"),
            ("fr", "Nouveaut\u00e9s", "../", "Tout d\u00e9velopper", "Tout r\u00e9duire"),
            ("hr", "Novosti", "../../", "Pro\u0161iri sve", "Sa\u017emi sve"),
        ):
            other = context.new_page()
            other.set_content(f"""<!doctype html><html lang="{lang}"><head><style>
            .wy-menu-vertical li ul {{display:none}}
            .wy-menu-vertical li.current > ul {{display:block}}
            .wy-menu-vertical a {{display:block;padding:6px 12px}}
            </style></head><body><nav class="wy-menu-vertical"><ul>
            <li class="toctree-l1"><a href="{prefix}whats-new.html">{title}</a><ul>
            <li class="toctree-l2"><a href="{prefix}whats-new.html#whats-new-2026-12-04">2026-12-04</a><ul><li class="toctree-l3"><a href="{prefix}whats-new.html#renode">Renode</a></li></ul></li>
            <li class="toctree-l2"><a href="{prefix}whats-new.html#whats-new-2026-12-03">2026-12-03</a><ul><li class="toctree-l3"><a href="{prefix}whats-new.html#inspector">Inspector</a></li></ul></li>
            </ul></li><li class="toctree-l1 current"><a href="other.html">Other</a><ul>
            <li class="toctree-l2"><a href="other.html#whats-new-2026-12-04">2026-12-04</a><ul><li><a>Untouched</a></li></ul></li>
            </ul></li></ul></nav><main class="rst-content">No history anchors here.</main></body></html>""")
            other.add_style_tag(content=css)
            other.add_script_tag(content=js)
            branch = other.locator(".h3-history-branch")
            expect(branch).to_have_count(1)
            expect(other.locator(".h3-history-date")).to_have_count(2)
            expect(branch.locator(".h3-history-controls")).to_be_hidden()
            expect(branch.locator(".toctree-l3").first).to_be_hidden()
            branch.evaluate("e => e.classList.add('current')")
            expect(branch.locator(".h3-history-controls")).to_be_visible()
            for topic in branch.locator(".toctree-l3").all():
                expect(topic).to_be_visible()
            other.get_by_role("button", name=collapse, exact=True).click()
            expect(branch.locator(".toctree-l3").first).to_be_hidden()
            other.get_by_role("button", name=expand, exact=True).click()
            expect(branch.locator(".toctree-l3").first).to_be_visible()
            branch.evaluate("e => e.classList.remove('current')")
            expect(branch.locator(".h3-history-controls")).to_be_hidden()
            expect(branch.locator(".toctree-l3").first).to_be_hidden()
            branch.evaluate("e => e.classList.add('current')")
            expect(branch.locator(".toctree-l3").first).to_be_visible()
            expect(other.locator(".wy-menu-vertical > ul > li").nth(1).locator(".h3-history-toggle")).to_have_count(0)
            other.close()
        print("[PASS] What's New on other pages: home, nested paths, all languages, branch open/close and unrelated navigation")
    finally:
        context.close()


def test_site_banner_tests(browser):
    """Exercise the shared banner with simulated hostnames, without navigation."""
    from jinja2 import DictLoader, Environment

    source = (DOCS / "_templates/layout.html").read_text(encoding="utf-8")
    css = (DOCS / "_static/presentation.css").read_text(encoding="utf-8")
    js = (DOCS / "_static/presentation.js").read_text(encoding="utf-8")
    parent = ('<!doctype html><html lang="{{ language }}"><head>'
              '{% block extrahead %}{% endblock %}</head><body>'
              '<main class="wy-nav-content">{% block content %}Stock content{% endblock %}'
              '</main></body></html>')
    env = Environment(loader=DictLoader({"layout.html": source, "!layout.html": parent}), autoescape=True)
    origin = "https://hazard3-doom.readthedocs.io"
    for enabled in (True, False):
        context = browser.new_context(java_script_enabled=enabled)
        try:
            # Simulate production, a lookalike host, the RTD test project and
            # the versionless local layout without contacting any real server.
            for hostname, production in (
                ("hazard3-doom.readthedocs.io", True),
                ("hazard3-doom.readthedocs.io.example", False),
                ("hazard3-doom-gojimmypi-test.readthedocs.io", False),
                ("localhost", False),
                ("", False),
            ):
                for lang in ("en", "fr", "hr"):
                    # With scripts, deliberately provide opposite canonical metadata
                    # to prove that the actual hostname wins over build metadata.
                    canonical = origin + "/en/latest/index.html" if production != enabled else None
                    # Shadow only the window interface used by this fixture;
                    # execute the unchanged presentation script in the browser.
                    simulated = (f"(function(window){{{js}\n}})({{location:{{hostname:'{hostname}'}},"
                                 "matchMedia:window.matchMedia.bind(window),"
                                 "addEventListener:window.addEventListener.bind(window)});")
                    html = env.get_template("layout.html").render(
                        language=lang, pageurl=canonical, pagename="walkthroughs/renode",
                        pathto=lambda *args: args[0],
                    ).replace('<script src="_static/presentation.js"></script>',
                              f"<style>{css}</style><script>{simulated}</script>")
                    page = context.new_page()
                    page.set_content(html, wait_until="domcontentloaded")
                    banner = page.locator(".h3-test-site")
                    expect(banner).to_have_count(1)
                    expect(banner.locator("a")).to_have_attribute(
                        "href", f"{origin}/{lang}/latest/walkthroughs/renode.html")
                    for scheme in ("light", "dark"):
                        page.emulate_media(color_scheme=scheme)
                        if production:
                            expect(banner).to_be_hidden()
                        else:
                            expect(banner).to_be_visible()
                            expect(banner).to_have_css("background-color", "rgb(255, 223, 134)")
                            expect(banner.locator("a")).to_have_css("color", "rgb(48, 32, 0)")
                    page.emulate_media(media="print")
                    expect(banner).to_be_hidden()
                    page.close()
        finally:
            context.close()
    print("[PASS] Test-site banner: exact hostname, all languages, local/hosted links, light/dark, print and no-script fallback")


def memory_tests(browser):
    """Exercise DOM and CSS without an HTTP server or OS clipboard access."""
    css = (DOCS / "_static/presentation.css").read_text(encoding="utf-8")
    custom_css = (DOCS / "_static/custom.css").read_text(encoding="utf-8")
    js = (DOCS / "_static/presentation.js").read_text(encoding="utf-8")
    context = browser.new_context(color_scheme="light")
    errors = []

    def load(lang="en", saved=None, blocked=False):
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.evaluate("""([saved, blocked]) => {
            let value = saved;
            Object.defineProperty(window, 'localStorage', { configurable: true,
                get() { if (blocked) throw Error('blocked'); return {
                    getItem: () => value, setItem: (_, next) => { value = next; }
                }; }
            });
            Object.defineProperty(navigator, 'clipboard', { configurable: true,
                value: {writeText: text => { window.copiedText = text; return Promise.resolve(); }} });
        }""", [saved, blocked])
        html = FIXTURE.format(lang=lang).replace(
            '<link rel="stylesheet" href="/_static/custom.css">', f"<style>{custom_css}</style>").replace(
            '<link rel="stylesheet" href="/_static/presentation.css">', f"<style>{css}</style>").replace(
            '<script src="/_static/presentation.js"></script>', f"<script>{js}</script>")
        page.set_content(html)
        return page

    page = load()
    theme(page, "light", "system")
    copy_spacing(page)
    appearance = page.locator(".h3-appearance button")
    appearance.nth(1).click()
    theme(page, "dark", "dark")
    assert page.locator(".wy-nav-content").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(29, 33, 39)"
    assert page.locator(".highlight .k").evaluate("e => getComputedStyle(e).color") == "rgb(255, 171, 155)"
    assert page.locator(".glossary-tooltip").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(39, 45, 53)"
    fixture_sidebar(page)
    fixture_spacing(page)
    copy_spacing(page)
    saved = page.evaluate("localStorage.getItem('hazard3-docs-appearance')")
    assert saved == "dark"
    for lang, label, copy_label in (("fr", "Sombre", "Copier le code"), ("hr", "Tamno", "Kopiraj kod")):
        translated = load(lang, saved)
        theme(translated, "dark", "dark")
        expect(translated.locator(".h3-appearance button").nth(1)).to_have_text(label)
        expect(translated.locator(".h3-copy-button").first).to_have_attribute("aria-label", copy_label)
        translated.close()
    appearance.nth(0).focus()
    page.keyboard.press("Enter")
    theme(page, "light", "light")
    page.emulate_media(color_scheme="dark")
    theme(page, "light", "light")
    appearance.nth(2).click()
    theme(page, "dark", "system")
    page.emulate_media(color_scheme="light")
    theme(page, "light", "system")
    page.emulate_media(color_scheme="dark")
    theme(page, "dark", "system")
    page.emulate_media(media="print")
    expect(page.locator(".h3-appearance")).to_be_hidden()
    expect(page.locator(".h3-code-toolbar").first).to_be_hidden()
    copy_spacing(page, printing=True)
    assert page.locator(".wy-nav-content").evaluate("e => getComputedStyle(e).backgroundColor") != "rgb(29, 33, 39)"
    page.emulate_media(media="screen")
    buttons = page.locator(".h3-copy-button")
    expect(buttons).to_have_count(3)
    for i, text in enumerate(('if a < b:\n    print("x & y")\n\n', '  first\n  second\n', 'plain <tag>\n')):
        buttons.nth(i).click()
        expect(page.locator(".h3-copy-status").nth(i)).to_have_text("Copied")
        assert page.evaluate("window.copiedText") == text
    page.evaluate("""() => {
        navigator.clipboard.writeText = () => Promise.reject(Error('denied'));
        document.execCommand = cmd => { window.fallbackText = document.activeElement.value; return cmd === 'copy'; };
    }""")
    buttons.nth(0).click()
    expect(page.locator(".h3-copy-status").nth(0)).to_have_text("Copied")
    assert page.evaluate("window.fallbackText") == 'if a < b:\n    print("x & y")\n\n'
    expect(buttons.nth(0)).to_be_focused()
    expect(page.locator(".h3-copy-fallback")).to_have_count(0)
    page.evaluate("document.execCommand = () => false")
    buttons.nth(0).click()
    expect(page.locator(".h3-copy-status").nth(0)).to_have_text("Copy failed; select and copy manually.")
    blocked = load(blocked=True)
    theme(blocked, "light", "system")
    blocked.locator(".h3-appearance button").nth(1).click()
    theme(blocked, "dark", "dark")
    expect(blocked.locator(".h3-copy-button")).to_have_count(3)
    assert not errors, errors
    context.close()
    print("[PASS] In-memory browser: DOM, theme CSS, keyboard, print, localization, mocked storage/clipboard, fallback and failure")
    history_expansion_tests(browser)
    hosted_selector_tests(browser)
    shared_language_button_tests(browser)
    test_site_banner_tests(browser)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html-dir", type=Path)
    parser.add_argument("--in-memory", action="store_true", help="Test DOM/CSS with mocked storage and clipboard; no HTTP")
    parser.add_argument("--chromium", help="Optional path to an installed Chromium executable")
    args = parser.parse_args()
    if args.in_memory:
        if args.html_dir:
            parser.error("--in-memory cannot be combined with --html-dir")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.chromium)
            try:
                memory_tests(browser)
            finally:
                browser.close()
        return
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as playwright:
        root = args.html_dir.resolve() if args.html_dir else Path(tmp)
        if not args.html_dir:
            (root / "_static").mkdir()
            for name in ("custom.css", "presentation.css", "presentation.js"):
                shutil.copyfile(DOCS / "_static" / name, root / "_static" / name)
            for lang in ("en", "fr", "hr"):
                (root / f"{lang}.html").write_text(FIXTURE.format(lang=lang), encoding="utf-8")
            slow_image = FIXTURE.format(lang="en").replace(
                "</main>", '<img id="slow-image" src="/__presentation_slow_image.svg" alt=""></main>')
            (root / "slow-image.html").write_text(slow_image, encoding="utf-8")
        server, thread, base = serve(root)
        try:
            browser = playwright.chromium.launch(executable_path=args.chromium)
            try:
                if args.html_dir:
                    site_tests(browser, base)
                else:
                    fixture_tests(browser, base, server.release_image)
            finally:
                browser.close()
        finally:
            server.release_image.set()
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    main()
