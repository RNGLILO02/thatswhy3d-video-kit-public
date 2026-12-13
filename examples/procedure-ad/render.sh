#!/usr/bin/env bash
# Full 18.5 s procedure ad. Run from anywhere.
#   REUSE_PLATES=1 ./render.sh    composite again without re-rendering the 3D pass
#   SMOKE=1 ./render.sh           depth, music, bundle, lint, three 3D plates + three composite frames
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
# shellcheck disable=SC1091
source ./env.sh
mkdir -p tmp final frames qa models "$OUT_DIR"
ensure_node_modules
if [[ ! -s models/depth.onnx ]]; then
  if [[ -s "$KIT_ROOT/models/depth-anything-v2-small.onnx" ]]; then
    ln -sfn "../../../models/depth-anything-v2-small.onnx" models/depth.onnx
  else
    echo "Missing Depth Anything V2 Small weights. From the kit root: bash scripts/download-models.sh" >&2
    exit 1
  fi
fi
# 3D plates the composite reads from frames/: 60-224 and 285-554 (see src/show.js).
missing_plates() {
  local f n=0
  for f in $(seq 60 224) $(seq 285 554); do
    [[ -s "frames/$(printf '%04d' "$f").jpg" ]] || n=$((n + 1))
  done
  echo "$n"
}
if [[ "${REUSE_PLATES:-0}" == 1 && "${SMOKE:-0}" != 1 ]]; then
  missing="$(missing_plates)"
  if [[ "$missing" != 0 ]]; then
    echo "REUSE_PLATES=1, but $missing of 435 plates are missing from frames/. Run without REUSE_PLATES." >&2
    exit 1
  fi
fi
python3 "$KIT_ROOT/scripts/upscale-stills.py"
python3 depth.py
python3 music.py | tee qa/music.log
bash build.sh
npx hyperframes lint film
if [[ "${SMOKE:-0}" == 1 ]]; then
  mkdir -p frames final
  W=864 node capture.mjs 60-62
  DEST=final node capture.mjs 0-2
  echo "Smoke capture wrote frames/0060.jpg and final/0000.jpg. Full film: ./render.sh"
  exit 0
fi
if [[ "${REUSE_PLATES:-0}" != 1 ]]; then
  for batch in 60-164 165-224 285-374 375-464 465-554; do
    W=864 node capture.mjs "$batch" || { npx hyperframes doctor || true; exit 1; }
  done
fi
for batch in 0-134 135-284 285-464 465-554; do
  DEST=final node capture.mjs "$batch" || { npx hyperframes doctor || true; exit 1; }
done
bash encode.sh
