#!/usr/bin/env bash
# Start the scoring server on Pablo. Same settings for every build.   scripts/serve.sh MODEL.gguf
# Every build gets the chat template from IFM's current release, because the copies inside the files differ.
set -euo pipefail
cd "$(dirname "$0")/.."
BIN=${LLAMA_BIN:-llama.cpp/build/bin}; TEMPLATE=${TEMPLATE:-models/k2-main/chat_template.jinja}
[ -f "$TEMPLATE" ] || { echo "Chat template not found: $TEMPLATE"; exit 1; }
exec "$BIN/llama-server" -m "$1" -ngl all -fit off -c "${CTX:-81920}" -np "${SLOTS:-8}" -kvu --jinja --chat-template-file "$TEMPLATE" \
  --host "${HOST:-127.0.0.1}" --port "${PORT:-8080}" "${@:2}"
