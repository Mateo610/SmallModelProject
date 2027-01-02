#!/usr/bin/env bash
# Pablo: everything that doesn't need GPQA, one job after another, with nobody watching.
#   source .venv/bin/activate && scripts/overnight.sh
# Order: pilot on MBPP and IFEval (T07), calibration text (T10), builds (T11), drift (T12), Sakura matchup (T12b).
# Safe to stop and rerun: finished work is kept. If one step fails, the ones that don't need it still run.
set -uo pipefail
cd "$(dirname "$0")/.."; source config.env
PORT=${PORT:-8080}; URL=http://127.0.0.1:$PORT; mkdir -p results/logs; report=()
up() { curl -sf --noproxy '*' "$URL/health" >/dev/null; }
up && { echo "Something is already running on port $PORT. Stop it first."; exit 1; }
trap '[ -n "${pid:-}" ] && kill "$pid" 2>/dev/null' EXIT
step() { local name=$1 t=$SECONDS; shift; echo; echo "##### $name  $(date '+%b %d %H:%M')"
  if "$@"; then report+=("ok      $name, $(((SECONDS - t) / 60)) min"); else report+=("FAILED  $name"); return 1; fi; }

pilot() { PILOT=1 TESTS=mbpp,ifeval scripts/score_build.sh original="$SOURCE" official-q4=$MODELS/ifm/K2-Horizon-4B-Q4_K_M.gguf; }
text() {
  [ -f calib/calib.txt ] && { echo "Already made."; return 0; }
  scripts/serve.sh "$SOURCE" --special > results/logs/server_calib.log 2>&1 & pid=$!
  for _ in $(seq 300); do up && break; kill -0 $pid 2>/dev/null || break; sleep 1; done
  local ok=1
  if up; then python calib/make_text.py ${TEXT_ARGS:-} && ok=0; else echo "Server did not start:"; tail -5 results/logs/server_calib.log; fi
  kill $pid 2>/dev/null; wait $pid 2>/dev/null; pid=
  return $ok
}
standard() { ONLY="c0 c1 c4" scripts/build_candidates.sh; }      # separate from AutoRound, so a failure there can't block these
learned() { ONLY="c2 c3" scripts/build_candidates.sh; }
drift() { local b files=(); for b in plain-q4 c0 c1 c2 c3 c4; do [ -f "$MODELS/ours/$b.gguf" ] && files+=("$MODELS/ours/$b.gguf"); done
  scripts/drift.sh "${files[@]}" $MODELS/bartowski/K2-Horizon-3.7B-IQ4_XS.gguf $MODELS/bartowski/K2-Horizon-3.7B-Q4_K_S.gguf; }

step "T07 pilot, MBPP and IFEval" pilot
if step "T10 calibration text" text && step "T11 builds, standard rounding" standard; then
  step "T11 builds, learned rounding" learned; rounding=$?
  step "T12 drift" drift
  [ $rounding -eq 0 ] && step "T12b Sakura matchup" scripts/vs_sakura.sh
fi
echo; echo "##### Summary  $(date '+%b %d %H:%M')"; printf '%s\n' "${report[@]}" | tee results/logs/overnight.txt
! printf '%s\n' "${report[@]}" | grep -q FAILED
