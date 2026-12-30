#!/usr/bin/env bash
# Pablo: importance matrix, plain Q4 baseline and candidates C0-C3.
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; OUT=$MODELS/ours; IM=$OUT/k2.imatrix.gguf
mkdir -p "$OUT" results/build
[ -f "$SOURCE" ] || { echo "SOURCE not found: $SOURCE (see config.env)"; exit 1; }
[ -f calib/calib.txt ] || { echo "Run calib/make_text.py first"; exit 1; }
q() { local name=$1; shift; echo "== $name"; "$BIN/llama-quantize" "$@" > "results/build/$name.log" 2>&1 || { tail -5 "results/build/$name.log"; exit 1; }; }

[ -f "$IM" ] || "$BIN/llama-imatrix" -m "$SOURCE" -f calib/calib.txt -o "$IM" -c 512 \
  --parse-special --dkl-probe --probe-chunks "${PROBE_CHUNKS:-8}" -ngl 99 2>&1 | tee results/build/imatrix.log | tail -3

# Same recipe as IFM's official file, no importance matrix. Sets the size limit.
q plain-q4 "$SOURCE" "$OUT/plain-q4.gguf" Q4_K_M
CAP=$(stat -c %s "$OUT/plain-q4.gguf"); echo "Size limit: $CAP bytes"

q c0 --imatrix "$IM" "$SOURCE" "$OUT/c0.gguf" Q4_K_M
q c1 --imatrix "$IM" --target-size "$CAP" --target-scoring estimated --state-file results/build/c1.state "$SOURCE" "$OUT/c1.gguf" Q4_K_M
q c2 --imatrix "$IM" --target-size "$CAP" --target-scoring measured  --state-file results/build/c2.state "$SOURCE" "$OUT/c2.gguf" Q4_K_M
q c3 --imatrix "$IM" --token-embedding-type q3_k --tensor-type attn_v=q6_k --tensor-type attn_k=q6_k --tensor-type attn_q=q5_k "$SOURCE" "$OUT/c3.gguf" Q4_K_M
python scripts/manifest.py | grep ours/
