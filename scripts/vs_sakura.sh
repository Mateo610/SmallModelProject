#!/usr/bin/env bash
# Pablo: the fair fight with Sakura. Same weights as Sakura, same file size, same drift test.
# Our entry is sakura-size (automatic, measured), chosen before seeing any result.
# sakura-size-est is reported too, but it isn't our entry.
set -euo pipefail
cd "$(dirname "$0")/.."
export SOURCE=${SAKURA_SOURCE:-models/ifm/K2-Horizon-4B-BF16.gguf}      # what Sakura was made from
SAKURA=${SAKURA:-models/sakura/Sakura-K2-Horizon-3.7B-2.77GiB.gguf}
export DRIFT_DIR=results/drift_sakura
source config.env
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; OUT=$MODELS/ours; IM=$OUT/ifm.imatrix.gguf
mkdir -p "$OUT" results/build
for f in "$SOURCE" "$SAKURA" calib/calib.txt; do [ -f "$f" ] || { echo "Not found: $f"; exit 1; }; done

[ -f "$IM" ] || "$BIN/llama-imatrix" -m "$SOURCE" -f calib/calib.txt -o "$IM" -c 512 \
  --parse-special --dkl-probe --probe-chunks "${PROBE_CHUNKS:-8}" -ngl 99 2>&1 | tee results/build/imatrix_ifm.log | tail -3
CAP=$(stat -Lc %s "$SAKURA"); echo "Sakura's size: $CAP bytes"
# 4 KB of room: the importance matrix adds a few labels to the file
for pair in sakura-size=measured sakura-size-est=estimated; do
  n=${pair%%=*}
  "$BIN/llama-quantize" --imatrix "$IM" --target-size $((CAP - 4096)) --target-scoring "${pair#*=}" --state-file "results/build/$n.state" \
    "$SOURCE" "$OUT/$n.gguf" Q4_K_M > "results/build/$n.log" 2>&1 || { tail -5 "results/build/$n.log"; exit 1; }
  size=$(stat -c %s "$OUT/$n.gguf"); echo "$n: $size bytes"
  [ "$size" -le "$CAP" ] || { echo "$n is bigger than Sakura, so the matchup isn't fair. Stop."; exit 1; }
done
scripts/drift.sh "$SAKURA" "$OUT/sakura-size.gguf" "$OUT/sakura-size-est.gguf"
python scripts/manifest.py > /dev/null
