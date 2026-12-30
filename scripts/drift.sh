#!/usr/bin/env bash
# Pablo: how far has each build moved from the original?   scripts/drift.sh BUILD.gguf [BUILD.gguf ...]
# Only compare builds made from the same weights as SOURCE.
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; mkdir -p "$DRIFT_DIR"
for text in reasoning code instructions; do
  base=$DRIFT_DIR/base_$text.kld
  if [ ! -f "$base" ]; then
    "$BIN/llama-perplexity" -m "$SOURCE" -f calib/heldout_$text.txt -c "$DRIFT_CTX" --chunks "$DRIFT_CHUNKS" \
      --kl-divergence-base "$base.tmp" -ngl 99 > "$DRIFT_DIR/base_$text.log" 2>&1 || { tail -3 "$DRIFT_DIR/base_$text.log"; exit 1; }
    mv "$base.tmp" "$base"
  fi
  for m in "$@"; do
    log=$DRIFT_DIR/$(basename "$m" .gguf)__$text.log
    # llama-perplexity sometimes exits before its last lines are written. The numbers don't change, so just rerun it.
    for try in 1 2 3 4 5; do
      "$BIN/llama-perplexity" -m "$m" --kl-divergence-base "$base" --kl-divergence -c "$DRIFT_CTX" -ngl 99 > "$log" 2>&1 || { tail -3 "$log"; exit 1; }
      grep -q "^Same top p" "$log" && break
      [ $try -lt 5 ] || { echo "No complete result after 5 tries. See $log"; exit 1; }
    done
  done
done
python scripts/drift_table.py
