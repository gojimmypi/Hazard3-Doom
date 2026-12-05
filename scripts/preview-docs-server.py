#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Serve generated documentation unchanged over loopback HTTP."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

LANGUAGES = ("en", "fr", "hr")


def available_languages(root):
    return tuple(lang for lang in LANGUAGES if (root / lang / "index.html").is_file())


class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def list_directory(self, path):
        # A directory without a generated index is not a documentation page.
        self.send_error(404, "No generated index")
        return None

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
        # Delegate every file response to the standard library. In particular,
        # never inject HTML, CSS or JavaScript that is absent from the build.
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
