#!/usr/bin/env bash
# Pablo: how far has each build moved from the original?   scripts/drift.sh BUILD.gguf [BUILD.gguf ...]
# Only compare builds made from the same weights as SOURCE.
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; mkdir -p results/drift
for text in reasoning code instructions; do
  base=results/drift/base_$text.kld
  if [ ! -f "$base" ]; then
    "$BIN/llama-perplexity" -m "$SOURCE" -f calib/heldout_$text.txt -c 512 --chunks "$DRIFT_CHUNKS" \
      --kl-divergence-base "$base.tmp" -ngl 99 > results/drift/base_$text.log 2>&1 || { tail -3 results/drift/base_$text.log; exit 1; }
    mv "$base.tmp" "$base"
  fi
  for m in "$@"; do
    log=results/drift/$(basename "$m" .gguf)__$text.log
    "$BIN/llama-perplexity" -m "$m" --kl-divergence-base "$base" --kl-divergence -c 512 -ngl 99 > "$log" 2>&1 || { tail -3 "$log"; exit 1; }
  done
done
python scripts/drift_table.py
