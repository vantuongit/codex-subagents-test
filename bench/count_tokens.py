#!/usr/bin/env python3
"""Report the final token usage of threads referenced in Codex JSON logs."""

import argparse
import json
import os
from pathlib import Path


def read_events(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def thread_ids(log):
    threads = {}
    for event in read_events(log):
        if event.get("type") == "thread.started":
            threads[event["thread_id"]] = None
        elif event.get("type") == "item.completed":
            item = event["item"]
            if item.get("type") == "collab_tool_call" and item.get("tool") == "spawn_agent":
                for thread_id in item.get("receiver_thread_ids", []):
                    threads[thread_id] = None
    return threads


def final_token_count(rollout):
    total = None
    for event in read_events(rollout):
        if event.get("type") == "event_msg":
            event = event["payload"]
        if event.get("type") == "token_count":
            info = event.get("info") or {}
            usage = info.get("total_token_usage") or {}
            if "total_tokens" in usage:
                total = usage["total_tokens"]
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="+", help="logs from codex exec --json")
    args = parser.parse_args()

    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    rollouts = sorted((codex_home / "sessions").rglob("*.jsonl"), reverse=True)
    status = 0
    for log in args.logs:
        counts = {}
        for thread_id in thread_ids(log):
            rollout = next(
                (path for path in rollouts if thread_id in path.name and path.is_file()),
                None,
            )
            counts[thread_id] = final_token_count(rollout) if rollout else None

        if counts and all(count is not None for count in counts.values()):
            summary = f"{sum(counts.values()):,} tokens"
        else:
            summary = "token total unavailable"
            status = 1
        print(f"{log.name}: {len(counts)} thread(s), {summary}")
        for thread_id, count in counts.items():
            usage = f"{count:,} tokens" if count is not None else "token count unavailable"
            print(f"  {thread_id}: {usage}")

    return status


if __name__ == "__main__":
    raise SystemExit(main())
