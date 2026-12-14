"""SQLite storage for bookmarks and their tags."""

import sqlite3
from contextlib import contextmanager
from urllib.parse import urlsplit


def _tag(value):
    return value.strip().casefold()


def _bookmark(url, title, tags):
    if not isinstance(url, str) or not isinstance(title, str):
        raise ValueError("url and title must be strings")
    url, title = url.strip(), title.strip()
    parts = urlsplit(url)
    if (
        parts.scheme not in ("http", "https")
        or not parts.hostname
        or any(char.isspace() for char in url)
    ):
        raise ValueError("url must be an absolute HTTP or HTTPS URL")
    if not title:
        raise ValueError("title must not be empty")
    if not isinstance(tags, (list, tuple)) or any(
        not isinstance(tag, str) for tag in tags
    ):
        raise ValueError("tags must be an array of strings")
    tags = sorted({normalized for tag in tags if (normalized := _tag(tag))})
    return {"url": url, "title": title, "tags": tags}


class Store:
    def __init__(self, path):
        self.path = path
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    title TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tags (
                    link_id INTEGER NOT NULL REFERENCES links(id) ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    PRIMARY KEY (link_id, name)
                );
                CREATE INDEX IF NOT EXISTS tags_name ON tags(name);
            """)

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path)
        try:
            db.execute("PRAGMA foreign_keys = ON")
            with db:
                yield db
        finally:
            db.close()

    def add(self, url, title, tags=()):
        return self.add_many([(url, title, tags)])[0]

    def add_many(self, rows):
        bookmarks = []
        with self._connect() as db:
            for url, title, tags in rows:
                bookmark = _bookmark(url, title, tags)
                cursor = db.execute(
                    "INSERT INTO links (url, title) VALUES (?, ?)",
                    (bookmark["url"], bookmark["title"]),
                )
                bookmark["id"] = cursor.lastrowid
                db.executemany(
                    "INSERT INTO tags (link_id, name) VALUES (?, ?)",
                    ((bookmark["id"], tag) for tag in bookmark["tags"]),
                )
                bookmarks.append(bookmark)
        return bookmarks

    def list(self):
        return self._list(None)

    def search(self, tag):
        return self._list(_tag(tag))

    def _list(self, tag):
        query = """
            SELECT links.id, links.url, links.title, tags.name
            FROM links LEFT JOIN tags ON tags.link_id = links.id
        """
        params = ()
        if tag is not None:
            query += " WHERE links.id IN (SELECT link_id FROM tags WHERE name = ?)"
            params = (tag,)
        query += " ORDER BY links.id, tags.name"

        bookmarks = {}
        with self._connect() as db:
            for link_id, url, title, name in db.execute(query, params):
                if link_id not in bookmarks:
                    bookmarks[link_id] = {
                        "id": link_id, "url": url, "title": title, "tags": [],
                    }
                if name is not None:
                    bookmarks[link_id]["tags"].append(name)
        return list(bookmarks.values())

    def delete(self, link_id):
        with self._connect() as db:
            cursor = db.execute("DELETE FROM links WHERE id = ?", (link_id,))
            return cursor.rowcount == 1
