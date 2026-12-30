#!/usr/bin/env bash
# Runs code the model wrote. No network, read-only disk, limited memory. Needs Docker.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR=results/raw; [ "${1:-}" = "--pilot" ] && DIR=results/pilot
docker run --rm -i --network none --read-only --tmpfs /tmp:size=256m,mode=1777 --memory 4g --pids-limit 512 \
  --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 -e HOME=/tmp \
  -v "$PWD/eval/run_code.py:/run_code.py:ro" python:3.12-slim python -I /run_code.py \
  < "$DIR/mbpp_jobs.json" > "$DIR/mbpp_new.json"
python - "$DIR" <<'PY'
import json, pathlib, sys
d = pathlib.Path(sys.argv[1]); old = d / "mbpp_ran.json"
merged = {**(json.loads(old.read_text()) if old.exists() else {}), **json.loads((d / "mbpp_new.json").read_text())}
old.write_text(json.dumps(merged)); print(len(merged), "MBPP answers run,", sum(merged.values()), "passed")
PY
