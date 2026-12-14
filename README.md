# Codex Subagents

Companion repo for Codex Subagents (video on [youtube.com/@shippedtonight](https://www.youtube.com/@shippedtonight)), a YouTube video by Shipped Tonight. Recorded and tested on 2026-12-13 on an Apple M2 Mac with Codex CLI 0.177.4, ChatGPT sign-in, and GPT-6.2-Sol at medium reasoning.

## What's in the repo

- `bench/` contains `compare.sh` and `count_tokens.py`. See the [benchmark README](bench/README.md).
- [`prompts.md`](prompts.md) contains the prompts used in the video.
- [`.codex/agents/test-gap-finder.toml`](.codex/agents/test-gap-finder.toml) is the custom agent Codex wrote in the video.
- [`demo/linkshelf`](demo/linkshelf) is the small bookmarks app used in the video. Codex wrote it.

## Quick start

With Git, Bash, Python 3, and a signed-in Codex CLI, run this command from the companion repo root. Replace `/path/to/your/repo` with the path to your Git repo.

```bash
./bench/compare.sh /path/to/your/repo \
  "Use subagents to review this repo for test gaps and maintainability. Report your findings." \
  "Review this repo for test gaps and maintainability without subagents. Report your findings."
```

The script defaults to the `read-only` sandbox and writes logs to `./bench-out`.

## Results from the video

| Job | Subagents | One agent | Logged tokens, subagents vs one |
| --- | --- | --- | --- |
| Review, linkshelf | 69 s | 55 s | 732,773 vs 109,340 (6.7x) |
| Two test files, linkshelf | 51 s | 46 s | 500,406 vs 115,240 (4.3x) |
| Explain code, Flask (~9.6K lines in src) | 55 s | 38 s | 733,865 vs 88,216 (8.3x) |
| Three features, linkshelf | 82 s | 90 s | 955,906 vs 129,509 (7.4x) |
| Review, linkshelf (rerun) | 81 s | 54 s | 622,499 vs 81,281 (7.7x) |
| Review, on camera | 74 s | 52 s | 622,134 vs 83,351 (7.5x) |
| Three features, on camera | 129 s | 99 s | 1,130,096 vs 132,752 (8.5x) |

- Each row is one run of the comparison. Both runs launched side by side on the same Mac in fresh clones.
- The table sums the logged `total_token_usage` of the main thread and every subagent thread. The totals consist mostly of cached input and do not represent a dollar cost. Counting only uncached input plus output, subagent runs used 1.9x to 7.4x more tokens.
- In the one pair where subagents finished first, the two runs produced different tests (14 vs 12), and only the single-agent run updated the README.

## Custom agents

Put custom agent TOML files in `~/.codex/agents/` or `.codex/agents/`. The required fields are `name`, `description`, and `developer_instructions`.

A custom agent inherits the parent session's sandbox and approval settings. An instruction such as “never edit files” leaves those permissions in place. In `config.toml`, `max_concurrent_threads_per_session` under `[agents]` caps how many subagent threads can be open at once.
