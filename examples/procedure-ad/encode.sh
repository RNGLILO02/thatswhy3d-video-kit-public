#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
# shellcheck disable=SC1091
source ./env.sh
mkdir -p tmp qa "$OUT_DIR"
for f in $(seq 0 554); do
  if [[ ! -s "final/$(printf '%04d' "$f").jpg" ]]; then
    echo "final/$(printf '%04d' "$f").jpg is missing. encode.sh needs all 555 composite frames: npm run render:procedure-ad" >&2
    exit 1
  fi
done
if [[ ! -s mix.wav ]]; then
  echo "mix.wav is missing. Run python3 music.py (render.sh does this)." >&2
  exit 1
fi
ffmpeg -v error -y -framerate 30 -start_number 0 -i final/%04d.jpg -i mix.wav \
  -map 0:v -map 1:a \
  -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1' \
  -color_primaries bt709 -colorspace bt709 -color_trc bt709 \
  -c:v libx264 -preset fast -crf 18 -maxrate 18M -bufsize 24M -threads "${FFMPEG_THREADS:-4}" -r 30 \
  -c:a aac -b:a 256k -ar 48000 -t 18.5 -movflags +faststart tmp/master.mp4
python3 verify.py tmp/master.mp4 | tee qa/verification.log
mv tmp/master.mp4 "$OUT_DIR/E_procedure_ad.mp4"
echo "Wrote $OUT_DIR/E_procedure_ad.mp4"
