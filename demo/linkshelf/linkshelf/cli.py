"""Command-line interface for linkshelf."""

import argparse
import csv
import json
import sqlite3

from .importer import import_csv
from .server import serve
from .store import Store


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m linkshelf")
    parser.add_argument("--db", default="linkshelf.db", help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)

    server = commands.add_parser("serve", help="start the JSON API")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", type=int, default=8000)

    add = commands.add_parser("add", help="add a bookmark")
    add.add_argument("url")
    add.add_argument("title")
    add.add_argument("--tags", default="", help="comma-separated tags")

    listing = commands.add_parser("list", help="list bookmarks")
    listing.add_argument("--tag", help="filter by an exact tag")

    importer = commands.add_parser("import", help="import bookmarks from CSV")
    importer.add_argument("path")

    args = parser.parse_args(argv)
    try:
        store = Store(args.db)
        if args.command == "serve":
            serve(store, args.host, args.port)
        elif args.command == "add":
            print(json.dumps(store.add(args.url, args.title, args.tags.split(",")), indent=2))
        elif args.command == "list":
            links = store.list() if args.tag is None else store.search(args.tag)
            print(json.dumps(links, indent=2))
        elif args.command == "import":
            print(f"Imported {import_csv(store, args.path)} bookmark(s).")
    except (OSError, OverflowError, ValueError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"linkshelf: {error}\n")
    return 0
