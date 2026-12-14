# Prompts used in the video (exactly as typed, Codex CLI 0.177.4, 2026-12-13)

## Start three subagents for a review (TUI)
```
Review this repo. Spawn three subagents in parallel: one for security risks, one for test gaps, one for maintainability. Do not edit any files. Wait for all three, then give me one consolidated list with the top 3 findings from each, with file and line.
```

## Same review, one agent (for the timed comparison)
```
Review this repo for security risks, test gaps, and maintainability. Do not edit any files. Give me one list with the top 3 findings for each area, with file and line.
```

## Ask Codex to write a custom agent
```
Create a custom agent file at .codex/agents/test-gap-finder.toml. Name it test_gap_finder. It finds code paths with no unit test and returns a short list with file and line. It never edits files.
```
Codex asked for approval before writing, because the project's `.codex` folder is sandbox-protected. The file it wrote is in [`.codex/agents/test-gap-finder.toml`](.codex/agents/test-gap-finder.toml).

## Use the custom agent (new session)
```
Use the test_gap_finder agent on linkshelf/server.py and linkshelf/importer.py. Wait for it, then show me its list.
```

## Three features in parallel (timed comparison, workspace-write)
```
TASKS="Task A: in linkshelf/importer.py, skip rows whose URL is already saved, and add tests in a new file tests/test_import_dedupe.py. Task B: in linkshelf/server.py, add GET /tags that returns each tag with its bookmark count, and add tests in a new file tests/test_tags_endpoint.py. Task C: in linkshelf/cli.py, add an export command that writes all bookmarks as JSON to a file, and add tests in a new file tests/test_export.py. Do not change linkshelf/store.py."
SUB="Spawn three worker subagents in parallel, one per task below. Each worker only edits the files named in its task. When all three finish, run python3 -m unittest and report the result. $TASKS"
ONE="Do the three tasks below. When done, run python3 -m unittest and report the result. $TASKS"
OUT=runs-features ./bench/compare.sh path/to/linkshelf "$SUB" "$ONE" workspace-write
```
