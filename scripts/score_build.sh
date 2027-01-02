#!/usr/bin/env bash
# Pablo: score one or more builds unattended. Starts the server, asks every question, stops it, moves on.
#   scripts/score_build.sh original=models/source/k2-main-bf16.gguf plain-q4=models/ours/plain-q4.gguf
#   PILOT=1 scripts/score_build.sh original=models/source/k2-main-bf16.gguf
#   DEEP=1 scripts/score_build.sh ...      extra runs, only for the Sakura matchup
#   TESTS=mbpp,ifeval scripts/score_build.sh ...   only some tests. Run again without it later to add the rest.
# Safe to stop and rerun: finished answers are kept. A build called original-again gets its own random seeds.
set -uo pipefail
cd "$(dirname "$0")/.."
PORT=${PORT:-8080}; URL=http://127.0.0.1:$PORT; mkdir -p results/logs; failed=()
[ $# -gt 0 ] || { sed -n 2,7p "$0"; exit 1; }
for t in $(tr , ' ' <<< "${TESTS:-gpqa,mbpp,ifeval}"); do [ -s "eval/data/$t.jsonl" ] || { echo "No questions for $t yet. Run eval/get_data.py, or set TESTS to skip it."; exit 1; }; done
for pair in "$@"; do [ -f "${pair#*=}" ] || { echo "Not found: ${pair#*=}"; exit 1; }; done
curl -sf --noproxy '*' "$URL/health" >/dev/null && { echo "Something is already running on port $PORT. Stop it first."; exit 1; }
trap '[ -n "${pid:-}" ] && kill "$pid" 2>/dev/null' EXIT
for pair in "$@"; do
  name=${pair%%=*}; model=${pair#*=}; log=results/logs/server_$name.log
  echo "=== $name  $(date '+%b %d %H:%M')"
  scripts/serve.sh "$model" > "$log" 2>&1 & pid=$!
  for _ in $(seq 300); do
    curl -sf --noproxy '*' "$URL/health" >/dev/null && break
    kill -0 $pid 2>/dev/null || break
    sleep 1
  done
  args=(--build "$name" --url "$URL" --concurrency "${SLOTS:-8}" --tests "${TESTS:-gpqa,mbpp,ifeval}")
  [ -n "${PILOT:-}" ] && args+=(--pilot)
  [ -n "${DEEP:-}" ] && args+=(--deep)
  [ "$name" = original-again ] && args+=(--seed-set 2)
  if ! curl -sf --noproxy '*' "$URL/health" >/dev/null; then
    echo "Server did not start. Last lines of $log:"; tail -5 "$log"; failed+=("$name")
  elif ! python eval/smoke.py --url "$URL"; then failed+=("$name")
  elif ! python eval/run.py "${args[@]}"; then failed+=("$name"); fi
  kill $pid 2>/dev/null; wait $pid 2>/dev/null; pid=
done
[ ${#failed[@]} -eq 0 ] && echo "All done." || { echo "NOT FINISHED: ${failed[*]}. Fix and run the same command again."; exit 1; }
