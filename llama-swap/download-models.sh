#!/usr/bin/env bash
# Downloads the model files that config/config.yaml expects (about 62 GB).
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

# Qwen-Image 2.1 Turbo: the diffusion model, the Qwen3-VL-8B text encoder with its
# vision part (for photo edits), and the VAE
$HF download DogukanUrker/Qwen-Image-2.1-Turbo-GGUF qwen-image-2.1-turbo-Q5_0.gguf \
  --local-dir "$MODELS/qwen-image-2.1-turbo"
$HF download unsloth/Qwen3-VL-8B-Instruct-GGUF \
  Qwen3-VL-8B-Instruct-UD-Q4_K_XL.gguf mmproj-F16.gguf \
  --local-dir "$MODELS/qwen-image-2.1-turbo"
$HF download Comfy-Org/Qwen-Image-2.1 vae/qwen_image_2.1_vae_bf16.safetensors \
  --local-dir "$MODELS/qwen-image-2.1-turbo"

$HF download Qwen/Qwen3-Embedding-0.6B-GGUF Qwen3-Embedding-0.6B-Q8_0.gguf \
  --local-dir "$MODELS/qwen3-embedding-0.6b"
