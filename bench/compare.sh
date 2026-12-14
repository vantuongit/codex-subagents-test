#!/usr/bin/env bash
set -euo pipefail

if (( $# < 3 || $# > 4 )); then
    echo 'Usage: compare.sh REPO "SUBAGENT PROMPT" "SINGLE PROMPT" [sandbox]' >&2
    exit 2
fi

repo=$1
sandbox=${4:-read-only}
out=${OUT:-./bench-out}
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
mkdir -p -- "$out"

work=$(mktemp -d "${TMPDIR:-/tmp}/codex-bench.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT

git clone --quiet -- "$repo" "$work/subagent"
git clone --quiet -- "$repo" "$work/single"

run_codex() {
    local name=$1 prompt=$2 status=0
    SECONDS=0
    codex exec --json --sandbox "$sandbox" -C "$work/$name" -- "$prompt" \
        < /dev/null > "$out/$name.jsonl" || status=$?
    printf '%s\n' "$SECONDS" > "$work/$name.seconds"
    return "$status"
}

run_codex subagent "$2" &
subagent_pid=$!
run_codex single "$3" &
single_pid=$!

status=0
if ! wait "$subagent_pid"; then
    echo 'Subagent run failed.' >&2
    status=1
fi
if ! wait "$single_pid"; then
    echo 'Single run failed.' >&2
    status=1
fi

printf 'Subagent run: %s seconds\n' "$(< "$work/subagent.seconds")"
printf 'Single run: %s seconds\n' "$(< "$work/single.seconds")"
python3 "$script_dir/count_tokens.py" -- "$out/subagent.jsonl" "$out/single.jsonl" || status=1
exit "$status"
