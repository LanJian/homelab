#!/usr/bin/env bash
# Downloads the GGUF files that config/config.yaml expects (about 52 GB).
# Needs the Hugging Face CLI (`pip install -U huggingface_hub`), or run with HF="uvx hf".
set -euo pipefail

MODELS="${MODELS:-/home/jackhxs/llm/models}"
HF="${HF:-hf}"

# Qwen4 35B-A3B: the model file (with its MTP head) and the n-gram table
$HF download unsloth/Qwen4-35B-A3B-GGUF --include "UD-Q4_K_M/*" \
  --local-dir "$MODELS/qwen4-35b-a3b"

# Gemma 4 12B: the model, its MTP draft model and the vision projector
$HF download unsloth/gemma-4-12b-it-GGUF \
  gemma-4-12b-it-UD-Q4_K_XL.gguf MTP/mtp-gemma-4-12b-it-Q8_0.gguf mmproj-F16.gguf \
  --local-dir "$MODELS/gemma-4-12b"

$HF download unsloth/Qwen3.5-9B-GGUF Qwen3.5-9B-UD-Q4_K_XL.gguf \
  --local-dir "$MODELS/qwen3.5-9b"

$HF download ggml-org/Qwen2.5-Coder-1.5B-Q8_0-GGUF qwen2.5-coder-1.5b-q8_0.gguf \
  --local-dir "$MODELS/qwen2.5-coder-1.5b"

$HF download Qwen/Qwen3-Embedding-0.6B-GGUF Qwen3-Embedding-0.6B-Q8_0.gguf \
  --local-dir "$MODELS/qwen3-embedding-0.6b"
