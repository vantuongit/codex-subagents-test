# Compare Codex runs

Requires Git, Bash, Python 3, and a configured Codex CLI. From this repository's root, run the following command.

```bash
bench/compare.sh REPO "prompt that asks for subagents" "prompt that asks for no subagents" [sandbox]
```

The script runs both prompts concurrently in fresh clones using `read-only` by default. It prints each run's wall time in whole seconds and the token totals for the main thread and the spawned threads listed in its JSON log. `OUT` sets the log directory and defaults to `./bench-out`. Each comparison replaces `subagent.jsonl` and `single.jsonl` there.

To count tokens from existing logs, run `python3 bench/count_tokens.py LOG [LOG ...]`. The counter reads saved rollouts under `$CODEX_HOME/sessions`, which defaults to `~/.codex/sessions`. If a thread's token count is unavailable, the counter reports it and exits with a nonzero status.
