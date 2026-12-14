import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from linkshelf.cli import main
from linkshelf.importer import import_csv
from linkshelf.server import BookmarkHandler
from linkshelf.store import Store


class BookmarkTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.db = self.directory / "links.db"
        self.store = Store(self.db)

    def test_store_persists_and_filters_tags(self):
        first = self.store.add("https://python.org", "Python", ["Docs", "python", " docs "])
        second = self.store.add("https://example.org", "Example")
        store = Store(self.db)
        self.assertEqual(first["tags"], ["docs", "python"])
        self.assertEqual(store.list(), [first, second])
        self.assertEqual(store.search(" DOCS "), [first])
        self.assertEqual(store.search("doc"), [])
        self.assertTrue(store.delete(first["id"]))
        self.assertFalse(store.delete(first["id"]))
        self.assertEqual(store.list(), [second])
        self.assertEqual(store.search("docs"), [])

    def test_csv_import_and_rollback_on_invalid_row(self):
        path = self.directory / "bookmarks.csv"
        header = "url,title,tags\n"
        valid = 'https://python.org,"Python, official site","python,docs"\n'
        path.write_text(header + valid, encoding="utf-8")
        self.assertEqual(import_csv(self.store, path), 1)
        [bookmark] = self.store.list()
        self.assertEqual(bookmark["title"], "Python, official site")
        self.assertEqual(bookmark["tags"], ["docs", "python"])
        path.write_text(header + valid + "invalid,Invalid,docs\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            import_csv(self.store, path)
        self.assertEqual(self.store.list(), [bookmark])

    def test_cli_add_and_list(self):
        def run(*args):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["--db", str(self.db), *args]), 0)
            return json.loads(output.getvalue())

        bookmark = run("add", "https://python.org", "Python", "--tags", "python,docs")
        self.assertEqual(run("list", "--tag", "docs"), [bookmark])
        self.assertEqual(run("list", "--tag", "other"), [])

    def test_http_routes(self):
        status, bookmark = self.request(
            "POST", "/links", b'{"url":"https://python.org","title":"Python","tags":["two words"]}',
        )
        self.assertEqual(status, 201)
        self.assertEqual(self.request("GET", "/links"), (200, [bookmark]))
        self.assertEqual(self.request("GET", "/links?tag=two+words"), (200, [bookmark]))
        self.assertEqual(self.request("GET", "/links?tag=other"), (200, []))
        path = f"/links/{bookmark['id']}"
        self.assertEqual(self.request("DELETE", path), (204, None))
        self.assertEqual(self.request("GET", "/links"), (200, []))
        self.assertEqual(self.request("DELETE", path)[0], 404)

    def test_http_invalid_input(self):
        self.assertEqual(self.request("POST", "/links", b"{")[0], 400)
        self.assertEqual(self.request("POST", "/links", b"[]")[0], 400)
        self.assertEqual(self.request("GET", "/links?tag=")[0], 400)
        self.assertEqual(self.request("DELETE", "/links/9999999999999999999")[0], 404)
        self.assertEqual(self.request("GET", "/unknown")[0], 404)

    def request(self, method, path, body=b""):
        # Exercise HTTP parsing and serialization without binding a port.
        class StreamHandler(BookmarkHandler):
            def setup(self):
                self.rfile, self.wfile = self.request

            def finish(self):
                pass

            def log_message(self, *args):
                pass

        headers = f"{method} {path} HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n"
        response = io.BytesIO()
        StreamHandler(
            (io.BytesIO(headers.encode("ascii") + body), response),
            ("127.0.0.1", 0),
            SimpleNamespace(store=self.store),
        )
        headers, body = response.getvalue().split(b"\r\n\r\n", 1)
        status = int(headers.split()[1])
        if body:
            self.assertIn(b"Content-Type: application/json", headers)
        return status, json.loads(body) if body else None
