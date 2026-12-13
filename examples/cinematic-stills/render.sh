#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
# shellcheck disable=SC1091
source ./env.sh
mkdir -p qa "$OUT_DIR" .tmp
unset STILLS_DIR
ensure_node_modules
python3 "$KIT_ROOT/scripts/upscale-stills.py"
python3 build.py | tee qa/sources.log
npx hyperframes check film --samples 24 --no-browser-gpu 2>&1 | tee qa/check.log
node qa_timing.mjs | tee qa/timing.json
work=$(mktemp -d "${TMPDIR:-/tmp}/cinematic.XXXXXX")
trap 'rm -rf -- "$work"' EXIT
if ! npx hyperframes render film --output "$work/capture.mp4" --fps 30 --quality high --workers 4 --no-browser-gpu --chroma-subsampling 420 --crf 15 2>&1 | tee qa/render.log; then
  npx hyperframes doctor 2>&1 | tee qa/doctor.log || true
  exit 1
fi
ffmpeg -v error -i "$work/capture.mp4" -map 0:v:0 -an -c:v copy -bsf:v h264_metadata=sample_aspect_ratio=1/1 -aspect 9:16 -movflags +faststart "$work/final.mp4"
python3 verify.py "$work/final.mp4"
python3 review.py
mv "$work/final.mp4" "$OUT_DIR/C_cinematic.mp4"
cp qa/credits.txt "$OUT_DIR/C_cinematic_credits.txt"
cat qa/sources.log
echo "Wrote $OUT_DIR/C_cinematic.mp4"
