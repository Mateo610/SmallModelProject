#!/usr/bin/env bash
# Pablo: the fair fight with Sakura. Same weights as Sakura, no bigger than its file, same drift test.
# Our entry is c3 (our layout + learned rounding), chosen before seeing any result. c1 and c4 are reported too.
set -euo pipefail
cd "$(dirname "$0")/.."
export SOURCE=${SAKURA_SOURCE:-models/ifm/K2-Horizon-4B-BF16.gguf} DRIFT_DIR=results/drift_sakura
SAKURA=${SAKURA:-models/sakura/Sakura-K2-Horizon-3.7B-2.77GiB.gguf}
source config.env
export OUT=$MODELS/vs_sakura HF=$MODELS/k2-ifm TAG=vs_sakura IM_NAME=ifm.imatrix.gguf
ROOT=${LLAMA_CPP_ROOT:-llama.cpp}
for f in "$SOURCE" "$SAKURA" calib/calib.txt; do [ -f "$f" ] || { echo "Not found: $f"; exit 1; }; done
if [ ! -f "$HF/.checked" ]; then
  echo "Rebuilding the Hugging Face version of Sakura's source weights"
  ${CONVERT_PY:-.venv-convert/bin/python} scripts/gguf_to_hf.py --gguf "$SOURCE" --like "$MODELS/k2-main" --out "$HF"
  ${CONVERT_PY:-.venv-convert/bin/python} "$ROOT/convert_hf_to_gguf.py" "$HF" --outtype bf16 --outfile "$HF/check.gguf" > /dev/null 2>&1
  r=$(python scripts/same_weights.py "$SOURCE" "$HF/check.gguf"); echo "Round trip: $r"; rm -f "$HF/check.gguf"
  [ "$r" = "SAME WEIGHTS" ] || { echo "The rebuilt copy isn't identical. Stop."; exit 1; }
  touch "$HF/.checked"
fi
CAP=$(stat -Lc %s "$SAKURA"); export CAP
scripts/build_candidates.sh
for c in c1 c3 c4; do [ "$(stat -c %s "$OUT/$c.gguf")" -le "$CAP" ] || { echo "$c is bigger than Sakura, so it isn't a fair match. Stop."; exit 1; }; done
scripts/drift.sh "$SAKURA" "$OUT"/c1.gguf "$OUT"/c3.gguf "$OUT"/c4.gguf
