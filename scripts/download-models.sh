#!/usr/bin/env bash
# Fetch the open weights this kit renders with. They are not committed.
#   bash scripts/download-models.sh           # depth model used by the procedure ad
#   bash scripts/download-models.sh --kokoro  # also Kokoro-82M q8 for local narration
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODELS="$ROOT/models"
mkdir -p "$MODELS" "$ROOT/examples/procedure-ad/models"
if ! command -v curl >/dev/null 2>&1; then
  echo "Missing curl. Install it, then run this script again." >&2
  exit 1
fi

fetch() {
  local url="$1" dest="$2"
  if [[ -s "$dest" ]]; then
    echo "present $dest"
    return 0
  fi
  echo "download $url"
  # A unique partial file per run, renamed atomically, so concurrent runs never
  # share or expose a half-written download.
  local part
  part="$(mktemp "$dest.XXXXXX.partial")"
  if ! curl -fL --retry 3 --retry-delay 2 -o "$part" "$url"; then
    rm -f -- "$part"
    echo "Download failed: $url" >&2
    return 1
  fi
  if [[ ! -s "$part" ]]; then
    rm -f -- "$part"
    echo "Empty download: $url" >&2
    return 1
  fi
  chmod 644 "$part"
  mv -f -- "$part" "$dest"
}

DEPTH_URL="https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"
fetch "$DEPTH_URL" "$MODELS/depth-anything-v2-small.onnx"
ln -sfn "../../../models/depth-anything-v2-small.onnx" "$ROOT/examples/procedure-ad/models/depth.onnx"

if [[ "${1:-}" == "--kokoro" || "${1:-}" == "--with-tts" ]]; then
  KOKORO="https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main"
  mkdir -p "$MODELS/kokoro/voices"
  fetch "$KOKORO/onnx/model_q8f16.onnx" "$MODELS/kokoro/model_q8f16.onnx"
  fetch "$KOKORO/voices/bm_george.bin" "$MODELS/kokoro/voices/bm_george.bin"
  fetch "$KOKORO/config.json" "$MODELS/kokoro/config.json"
  fetch "$KOKORO/tokenizer.json" "$MODELS/kokoro/tokenizer.json"
  echo "Kokoro files are in models/kokoro. Next: .venv/bin/pip install -r requirements-tts.txt"
fi

echo "Depth Anything V2 Small is linked at examples/procedure-ad/models/depth.onnx"
