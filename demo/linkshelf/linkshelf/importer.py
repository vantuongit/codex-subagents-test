"""Import CSV bookmarks in one SQLite transaction."""

import csv


def import_csv(store, path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if not {"url", "title", "tags"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain url, title, and tags columns")
        return len(store.add_many(_rows(reader)))


def _rows(reader):
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Wrong number of CSV fields on line {reader.line_num}")
        yield row["url"], row["title"], row["tags"].split(",")
