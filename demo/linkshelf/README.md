# linkshelf

A small bookmark service with a SQLite database, a command-line interface, and a JSON API. Run it from this directory with Python 3.8 or later. There are no packages to install.

## Command line

```sh
python3 -m linkshelf import bookmarks.csv
python3 -m linkshelf add https://example.org "Example" --tags "web,reference"
python3 -m linkshelf list
python3 -m linkshelf list --tag python
python3 -m linkshelf serve
```

All commands use `linkshelf.db` in the current directory by default. Put `--db PATH` before the subcommand to select another database, for example `python3 -m linkshelf --db personal.db list`.

The importer reads UTF-8 CSV with `url`, `title`, and `tags` columns. Use absolute HTTP or HTTPS URLs, nonempty titles, and comma-separated tags within a field. Quote the tags field when it contains multiple tags, as in `https://example.org,Example,"web,reference"`. Leave the field empty for an untagged bookmark. An invalid row rolls back the entire import. Adding or importing the same URL again creates a separate bookmark.

## JSON API

The server listens on `127.0.0.1:8000` by default. Use `serve --host HOST --port PORT` to change the address. The API has no authentication.

| Method and path | Result |
| --- | --- |
| `GET /links` | `200` and an array of bookmarks in insertion order |
| `GET /links?tag=python` | `200` and an array filtered by an exact, case-insensitive tag |
| `POST /links` | `201` and the created bookmark. Send JSON with `url`, `title`, and an optional `tags` array of strings. |
| `DELETE /links/<id>` | `204` with an empty body or `404` if the bookmark is missing |

Each bookmark has `id`, `url`, `title`, and `tags` fields. Tags are trimmed and stored case-insensitively with duplicates removed. API errors on these routes return a JSON object with an `error` field.

```sh
curl -H 'Content-Type: application/json' \
  -d '{"url":"https://example.org","title":"Example","tags":["web"]}' \
  http://127.0.0.1:8000/links
curl 'http://127.0.0.1:8000/links?tag=web'
curl -X DELETE http://127.0.0.1:8000/links/1
```

Use the ID returned by the API in the delete request.

## Tests

```sh
python3 -m unittest
```
