#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck disable=SC1091
source env.sh
mkdir -p qa "$OUT_DIR"
ensure_node_modules
python3 prepare.py
python3 build.py
npx hyperframes render film --output "$OUT_DIR/C_treatment_motion.mp4" --fps 30 --quality high --workers 4 --no-browser-gpu --chroma-subsampling 420 --crf 15
echo "Wrote $OUT_DIR/C_treatment_motion.mp4"
