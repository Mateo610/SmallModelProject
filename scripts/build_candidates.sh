#!/usr/bin/env bash
# Pablo: the plain baseline and candidates c0-c4. Finished files are kept, so it's safe to rerun.
#             standard rounding   learned rounding
# IFM layout  c0                  c2
# our layout  c1                  c3
# c4: like c1, but free to use every llama.cpp format
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; OUT=${OUT:-$MODELS/ours}; HF=${HF:-$MODELS/k2-main}; IM=$OUT/${IM_NAME:-k2.imatrix.gguf}
AR_PY=${AR_PY:-.venv-autoround/bin/python}; LOG=results/build${TAG:+/$TAG}
# AutoRound can't write these, so c1 avoids them too. That keeps c1 and c3 the same size and layout.
NOT_K=q1_0,iq1_s,iq1_m,iq2_xxs,iq2_xs,iq2_s,iq3_xxs,iq3_s,iq4_nl,iq4_xs,tq1_0,tq2_0,ptq1_0,f16,bf16
mkdir -p "$OUT" "$LOG"
[ -f "$SOURCE" ] || { echo "SOURCE not found: $SOURCE (see config.env)"; exit 1; }
[ -f calib/calib.txt ] || { echo "Run calib/make_text.py first"; exit 1; }
run() { local name=$1; shift; echo "== $name  $(date +%H:%M)"; "$@" > "$LOG/$name.log" 2>&1 || { tail -5 "$LOG/$name.log"; echo "FAILED: $name. Full log: $LOG/$name.log"; exit 1; }; }
q() { local name=$1; shift; [ -f "$OUT/$name.gguf" ] && return; run "$name" "$BIN/llama-quantize" "$@" "$SOURCE" "$OUT/$name.tmp.gguf" Q4_K_M; mv "$OUT/$name.tmp.gguf" "$OUT/$name.gguf"; }
round() { local name=$1 layout=$2; [ -f "$OUT/$name.gguf" ] && return
  LLAMA_CPP_ROOT=${LLAMA_CPP_ROOT:-$PWD/llama.cpp}; export LLAMA_CPP_ROOT PYTHONPATH=$LLAMA_CPP_ROOT/gguf-py
  run "$name" "$AR_PY" scripts/autoround_k2.py --hf "$HF" --layout "$OUT/$layout.gguf" --out "$OUT/$name.gguf" ${AR_ARGS:-}; }

[ -f "$IM" ] || { run imatrix "$BIN/llama-imatrix" -m "$SOURCE" -f calib/calib.txt -o "$IM.tmp.gguf" -c 512 \
  --parse-special --dkl-probe --probe-chunks "${PROBE_CHUNKS:-8}" -ngl 99; mv "$IM.tmp.gguf" "$IM"; }

if [ -n "${CAP:-}" ]; then WANT=${ONLY:-"c1 c3 c4"}; else
  q plain-q4; CAP=$(stat -c %s "$OUT/plain-q4.gguf"); WANT=${ONLY:-"c0 c1 c2 c3 c4"}; fi
echo "Size limit: $CAP bytes"; T=$((CAP - 65536))         # 64 KB of room for labels, and for a longer chat template than the file we're matching
for c in $WANT; do case $c in
  c0) q c0 --imatrix "$IM" ;;
  c1) q c1 --imatrix "$IM" --target-size $T --target-scoring measured --target-exclude $NOT_K ;;
  c2) round c2 plain-q4 ;;
  c3) round c3 c1 ;;
  c4) q c4 --imatrix "$IM" --target-size $T --target-scoring measured ;;
esac; done
python scripts/manifest.py | grep "$(basename "$OUT")/"
