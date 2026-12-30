#!/usr/bin/env bash
# Linux + RTX 3090. Builds llama.cpp and the Python environment.
set -euo pipefail
cd "$(dirname "$0")/.."; source config.env

for t in git cmake python3 nvidia-smi; do command -v $t >/dev/null || { echo "Missing: $t"; exit 1; }; done
command -v nvcc >/dev/null || { echo "Missing: nvcc (install the CUDA toolkit)"; exit 1; }

docker info >/dev/null 2>&1 || echo "WARNING: Docker is not usable by this user. You need it to mark MBPP (eval/mark_mbpp.sh)."

free_gb=$(df -BG --output=avail . | tail -1 | tr -dc 0-9)
[ "$free_gb" -ge 150 ] || echo "WARNING: ${free_gb} GB free. Plan on 150 GB."
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
[ "$used" -lt 1500 ] || echo "WARNING: ${used} MiB of GPU memory is already in use. Stop other models before scoring."

[ -d llama.cpp ] || git clone --depth 1 --branch "$LLAMA_TAG" https://github.com/ggml-org/llama.cpp
cmake -S llama.cpp -B llama.cpp/build -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
cmake --build llama.cpp/build -j --target llama-server llama-quantize llama-imatrix llama-perplexity llama-bench

[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
# Converter needs CPU torch only. Separate env so its pins don't fight ours.
[ -d .venv-convert ] || python3 -m venv .venv-convert
.venv-convert/bin/pip install -q -r llama.cpp/requirements/requirements-convert_hf_to_gguf.txt
# Learned rounding. Pinned: scripts/autoround_k2.py relies on this version's internals.
[ -d .venv-autoround ] || python3 -m venv .venv-autoround
.venv-autoround/bin/pip install -q auto-round==0.17.0 transformers==5.27.1 torch==2.16.0 sentencepiece
.venv-autoround/bin/python -c "import torch; assert torch.cuda.is_available()" || { echo "PyTorch can't see the GPU. Check the NVIDIA driver."; exit 1; }
echo "Done. Next: source .venv/bin/activate && hf auth login && scripts/download.sh"
