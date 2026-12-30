#!/usr/bin/env bash
# Start the scoring server on Pablo. Same settings for every build.   scripts/serve.sh MODEL.gguf
set -euo pipefail
cd "$(dirname "$0")/.."
BIN=${LLAMA_BIN:-llama.cpp/build/bin}
exec "$BIN/llama-server" -m "$1" -ngl all -fit off -c "${CTX:-81920}" -np "${SLOTS:-8}" -kvu \
  --host "${HOST:-127.0.0.1}" --port "${PORT:-8080}" "${@:2}"
