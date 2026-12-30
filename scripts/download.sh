#!/usr/bin/env bash
# Pablo: download the models, convert IFM's current weights, and run the Gate 1 check.
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env
get() { hf download "$1" "$2" --local-dir "$MODELS/$3"; }

mkdir -p "$MODELS/source"
hf download IFM/K2-Horizon-3.7B --local-dir "$MODELS/k2-main"
[ -f "$MODELS/source/k2-main-bf16.gguf" ] || .venv-convert/bin/python llama.cpp/convert_hf_to_gguf.py \
  "$MODELS/k2-main" --outtype bf16 --outfile "$MODELS/source/k2-main-bf16.gguf"

get IFM/K2-Horizon-3.7B-GGUF K2-Horizon-4B-BF16.gguf   ifm
get IFM/K2-Horizon-3.7B-GGUF K2-Horizon-4B-Q4_K_M.gguf ifm
get bartowski/K2-Horizon-3.7B-GGUF K2-Horizon-3.7B-bf16.gguf   bartowski
get bartowski/K2-Horizon-3.7B-GGUF K2-Horizon-3.7B-IQ4_XS.gguf bartowski
get bartowski/K2-Horizon-3.7B-GGUF K2-Horizon-3.7B-Q4_K_S.gguf bartowski
get webmp3/Sakura-K2-Horizon-3.7B-GGUF Sakura-K2-Horizon-3.7B-2.77GiB.gguf sakura

python scripts/manifest.py
{
  echo "IFM GGUF vs IFM current weights:       $(python scripts/same_weights.py "$MODELS/ifm/K2-Horizon-4B-BF16.gguf" "$MODELS/source/k2-main-bf16.gguf")"
  echo "bartowski GGUF vs IFM current weights: $(python scripts/same_weights.py "$MODELS/bartowski/K2-Horizon-3.7B-bf16.gguf" "$MODELS/source/k2-main-bf16.gguf")"
} | tee results/gate1.txt
echo "Saved to results/gate1.txt. Commit it, then follow Gate 1 in PLAN.md."
