#!/bin/zsh
# Headless ComfyUI for H3 on MPS (Track A). Flags per research: PyTorch SDPA (AppleSilicon-FP8 reroutes to
# Metal flash attention), no smart-memory caching, never fp16 flags.
cd ~/ComfyUI-H3
export PYTORCH_ENABLE_MPS_FALLBACK=1
export PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.2
export PYTORCH_MPS_LOW_WATERMARK_RATIO=1.0   # must be <= high (PyTorch default low is 1.4)
export APPLESILICON_FP8_MPS_WATERMARK=off   # let our ratio apply (node would re-cap at 1.0)
exec .venv/bin/python main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch \
  --use-pytorch-cross-attention --cache-none --disable-smart-memory --reserve-vram 4 "$@"
