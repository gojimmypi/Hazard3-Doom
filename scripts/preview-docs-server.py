#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Local-only HTTP preview, including language navigation on existing HTML."""
import html
import io
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, urlsplit

LANGUAGES = {"en": "English", "fr": "Fran\u00e7ais", "hr": "Hrvatski"}
HEADER = re.compile(r'<div\b[^>]*\bclass=["\'][^"\']*\bwy-side-nav-search\b[^"\']*["\'][^>]*>', re.I)
SEARCH = re.compile(r'<div\b[^>]*\brole=["\']search["\'][^>]*>', re.I)
STYLE = """<style id="h3-local-preview-style">
.h3-local-languages {display:flex;flex-wrap:wrap;justify-content:center;gap:5px;margin:8px 0;color:#fff;font-size:12px}
.wy-side-nav-search .h3-local-languages a,.h3-local-languages span {display:inline-block;margin:0;padding:3px 6px;border:1px solid #b9d0e4;border-radius:3px;color:#fff;background:#205a80}
.wy-side-nav-search .h3-local-languages a:hover,.wy-side-nav-search .h3-local-languages a:focus-visible {background:#485767;color:#fff}
.h3-local-languages [aria-current=page] {background:#123e59;font-weight:bold}
.h3-local-languages [aria-disabled=true] {background:transparent;color:#d0dbe4;border-color:transparent;text-decoration:line-through}
.h3-local-preview-note {width:100%;text-align:center;color:#e0e6ed}
@media print {.h3-local-languages {display:none!important}}
</style>"""


def available_languages(root):
    return tuple(lang for lang in LANGUAGES if (root / lang / "index.html").is_file())


def language_markup(root, relative):
    lang, *parts = relative.parts
    items = []
    for code, label in LANGUAGES.items():
        label = html.escape(label)
        if code == lang:
            items.append(f'<span lang="{code}" aria-current="page">{label}</span>')
        elif code in available_languages(root):
            target = Path(code, *parts)
            if not (root / target).is_file():
                target = Path(code, "index.html")
            items.append(f'<a lang="{code}" hreflang="{code}" href="/{quote(target.as_posix())}">{label}</a>')
        else:
            items.append(f'<span lang="{code}" aria-disabled="true" title="Not built locally">{label}</span>')
    return ('<nav class="h3-local-languages" aria-label="Local preview languages">' + ''.join(items)
            + '<small class="h3-local-preview-note">Local preview</small></nav>')


def decorate_html(source, root, relative):
    """Inject only local preview UI; never change the generated files on disk."""
    match = HEADER.search(source)
    if not match or 'id="h3-local-preview-style"' in source:
        return source
    search = SEARCH.search(source, match.end())
    # A stock RTD header contains the search form shortly after the project name.
    index = search.start() if search and search.start() - match.end() < 5000 else match.end()
    source = source[:index] + language_markup(root, relative) + source[index:]
    return re.sub(r'</head\s*>', lambda m: STYLE + m.group(), source, count=1, flags=re.I)


class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        # Ignore old cache validators, including files manually copied into output.
        for name in ("If-Modified-Since", "If-None-Match"):
            if name in self.headers:
                del self.headers[name]
        path = urlsplit(self.path).path
        if path == "/":
            self.send_response(302)
            self.send_header("Location", f"/{self.server.start_language}/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        root = Path(self.directory).resolve()
        file = Path(self.translate_path(self.path)).resolve()
        if file.is_dir() and path.endswith("/"):
            file = file / "index.html"
        if file.is_file() and file.suffix == ".html" and file.is_relative_to(root):
            relative = file.relative_to(root)
            if relative.parts[0] in LANGUAGES:
                data = decorate_html(file.read_text(encoding="utf-8"), root, relative).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                return io.BytesIO(data)
        return super().send_head()


def make_server(root, port, language):
    available = available_languages(root)
    if not available:
        raise ValueError(f"No built documentation in {root}; run preview-docs.sh first.")
    if language != "all" and language not in available:
        raise ValueError(f"{language} has not been built in {root}; run preview-docs.sh --language {language}.")
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(PreviewHandler, directory=str(root)))
    server.start_language = available[0] if language == "all" else language
    return server


def main():
    root, port, language, auto_open = sys.argv[1:]
    root = Path(root)
    try:
        server = make_server(root, int(port), language)
    except (OSError, ValueError) as exc:
        sys.exit(f"[FAIL] {exc}. For a busy port, stop the other server or use --port 0.")
    with server:
        base = f"http://localhost:{server.server_port}"
        print(f"[INFO] Serving: {root}", flush=True)
        available = available_languages(root)
        for lang in LANGUAGES:
            if lang in available:
                print(f"[INFO] {lang}: {base}/{lang}/", flush=True)
            else:
                print(f"[INFO] {lang}: not built in this output tree", flush=True)
        url = f"{base}/{server.start_language}/"
        print(f"[INFO] Open {url} (Ctrl+C stops the server)", flush=True)
        if auto_open == "1":
            command = None
            if shutil.which("wslview"):
                command = ["wslview", url]
            elif ("WSL_DISTRO_NAME" in os.environ or "microsoft" in os.uname().release.lower()) and shutil.which("explorer.exe"):
                command = ["explorer.exe", url]
            elif shutil.which("xdg-open") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
                command = ["xdg-open", url]
            if command:
                try:
                    subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except OSError as exc:
                    print(f"[WARN] Browser launch failed: {exc}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[INFO] Preview server stopped.", flush=True)


if __name__ == "__main__":
    main()
