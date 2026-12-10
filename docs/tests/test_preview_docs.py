# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Verify the preview serves original build bytes without local-only UI."""
import importlib.util
from http.client import HTTPConnection
from pathlib import Path
import tempfile
import threading
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/preview-docs-server.py'
SPEC = importlib.util.spec_from_file_location('preview_docs_server', SCRIPT)
preview = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preview)

PAGE = ('<!doctype html><html><head><title>Docs</title></head><body>\r\n'
        '<div class="wy-side-nav-search"><a>Hazard3-Doom</a>'
        '<div role="search">Fran\u00e7ais</div></div></body></html>\r\n').encode('utf-8')


class PreviewDocsTests(unittest.TestCase):
    def test_original_bytes_and_language_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {'en/index.html': PAGE, 'fr/index.html': PAGE,
                     'en/user-guide/a.html': PAGE, 'fr/user-guide/a.html': PAGE,
                     'en/_static/custom.css': b'body {color: red;}\r\n',
                     'en/_static/presentation.js': b'/* original JS */\r\n',
                     'en/_images/example.png': b'\x89PNG\r\n\x1a\n\x00\xff'}
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            self.assertEqual(preview.available_languages(root), ('en', 'fr'))
            with preview.make_server(root, 0, 'fr') as server:
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                try:
                    def request(path, method='GET', headers=None):
                        with_headers = headers or {}
                        conn = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                        try:
                            conn.request(method, path, headers=with_headers)
                            response = conn.getresponse()
                            return response.status, dict(response.getheaders()), response.read()
                        finally:
                            conn.close()

                    status, headers, body = request('/')
                    self.assertEqual((status, headers['Location'], body), (302, '/fr/', b''))
                    # CRLF, non-ASCII text and binary data must survive exactly.
                    # Old validators must not cause a stale response after editing.
                    for name, content in files.items():
                        status, headers, body = request('/' + name + '?v=old', headers={
                            'If-Modified-Since': 'Wed, 31 Dec 2099 00:00:00 GMT',
                            'If-None-Match': '"old"',
                        })
                        self.assertEqual(status, 200, name)
                        self.assertEqual(body, content, name)
                        self.assertEqual(int(headers['Content-Length']), len(content))
                        self.assertEqual(headers['Cache-Control'], 'no-store')
                        self.assertEqual((root / name).read_bytes(), content)
                    self.assertEqual(request('/en/')[2], PAGE)
                    self.assertEqual(request('/fr/index.html', 'HEAD')[2], b'')
                    self.assertEqual(request('/hr/')[0], 404)
                    self.assertEqual(request('/en/_static/')[0], 404)
                finally:
                    server.shutdown()
                    worker.join(timeout=5)

    def test_missing_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, 'No built documentation'):
                preview.make_server(root, 0, 'en')
            (root / 'en').mkdir()
            (root / 'en/index.html').touch()
            with self.assertRaisesRegex(ValueError, 'fr has not been built'):
                preview.make_server(root, 0, 'fr')
