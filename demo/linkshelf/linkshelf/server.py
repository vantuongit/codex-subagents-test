"""HTTP JSON API for the bookmarks store."""

import json
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs


class BookmarkServer(ThreadingHTTPServer):
    def __init__(self, address, store):
        self.store = store
        super().__init__(address, BookmarkHandler)


class BookmarkHandler(BaseHTTPRequestHandler):
    def _json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status, message):
        self._json(status, {"error": message})

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path != "/links":
            return self._error(404, "route not found")
        tags = parse_qs(query, keep_blank_values=True).get("tag")
        if tags and (len(tags) != 1 or not tags[0].strip()):
            return self._error(400, "provide one nonempty tag")
        store = self.server.store
        try:
            links = store.search(tags[0]) if tags else store.list()
        except sqlite3.Error:
            return self._error(500, "database error")
        self._json(200, links)

    def do_POST(self):
        if self.path.partition("?")[0] != "/links":
            return self._error(404, "route not found")
        length = self.headers.get("Content-Length")
        if length is None:
            return self._error(411, "Content-Length required")
        try:
            length = int(length)
            if length < 0:
                raise ValueError
        except ValueError:
            return self._error(400, "invalid Content-Length")
        if length > 65536:
            return self._error(413, "request body exceeds 64 KiB")

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, RecursionError):
            return self._error(400, "invalid JSON body")
        if not isinstance(payload, dict) or not {"url", "title"} <= payload.keys():
            return self._error(400, "provide a JSON object with url and title")
        try:
            link = self.server.store.add(
                payload["url"], payload["title"], payload.get("tags", []),
            )
        except ValueError as error:
            return self._error(400, str(error))
        except sqlite3.Error:
            return self._error(500, "database error")
        self._json(201, link)

    def do_DELETE(self):
        match = re.fullmatch(r"/links/([0-9]{1,19})", self.path.partition("?")[0])
        if not match or not 0 < (link_id := int(match[1])) < 2**63:
            return self._error(404, "bookmark not found")
        try:
            deleted = self.server.store.delete(link_id)
        except sqlite3.Error:
            return self._error(500, "database error")
        if not deleted:
            return self._error(404, "bookmark not found")
        self.send_response(204)
        self.end_headers()


def serve(store, host, port):
    with BookmarkServer((host, port), store) as server:
        print(f"Listening on {host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
